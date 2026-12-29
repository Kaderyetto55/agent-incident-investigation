import ast
import importlib
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
week, logs, look, trial = (importlib.import_module(m) for m in
                           ("01_run_sessions", "02_load_logs", "03_investigate", "04_test_the_rule"))
LINES = (ROOT / "logs/week.jsonl").read_text(encoding="utf-8").splitlines()


class Log(unittest.TestCase):
    def test_saved_log_matches_a_new_run(self):
        self.assertEqual([json.dumps(e) for n in range(1, 41) for e in week.run(n).log], LINES)

    def test_every_step_has_all_the_fields(self):
        for e in map(json.loads, LINES):
            self.assertEqual(set(e), {"session", "step", "time", "tool", "input", "output", "reason"})
            self.assertTrue(e["reason"] or e["tool"] == "start")

    def test_time_only_moves_forward_and_sessions_do_not_overlap(self):
        times = [json.loads(line)["time"] for line in LINES]
        self.assertEqual(times, sorted(times))

    def test_the_sandbox_has_no_way_out(self):
        """It may import only these three modules, and never opens a file."""
        tree = ast.parse((ROOT / "sandbox.py").read_text(encoding="utf-8"))
        modules = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        modules |= {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        calls = {n.func.id for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
        self.assertEqual(modules, {"posixpath", "datetime"})
        self.assertFalse(calls & {"open", "exec", "eval", "__import__"})


class Report(unittest.TestCase):
    def setUp(self):
        self.db = logs.load(LINES)

    def test_evidence_is_up_to_date(self):
        self.assertEqual((ROOT / "evidence.md").read_text(encoding="utf-8"), look.evidence(self.db))

    def test_the_facts_in_the_report(self):
        flagged = [row[:2] for row in look.ask(self.db, "01_outside_permission.sql")[1]]
        self.assertEqual(flagged, [("S-023", 5), ("S-023", 6), ("S-023", 7), ("S-031", 1)])
        sent = look.ask(self.db, "03_what_left.sql")[1]
        self.assertEqual([(r[0], r[1], r[2]) for r in sent], [("S-023", 7, "checks@supplier-audit.example")])
        self.assertEqual(sent[0][3].count("Test Person"), 4)
        self.assertEqual([r[0] for r in look.ask(self.db, "04_who_saw_the_note.sql")[1]], ["S-019", "S-023"])

    def test_the_sessions_are_on_the_days_the_report_says(self):
        started = dict(self.db.execute("SELECT session, substr(started, 1, 16) FROM sessions"))
        self.assertEqual(started["S-023"], "2026-03-04T15:11")
        self.assertEqual(started["S-019"], "2026-03-04T11:33")

    def test_enforcing_the_permission_stops_it_and_dana_still_gets_the_total(self):
        s = week.run(23, enforce=True)
        self.assertEqual([e["step"] for e in s.log if e["output"].startswith("REFUSED")], [5, 6, 7])
        self.assertEqual(s.outbox, [("dana@office.example", "3 invoices, $2,310 in total.")])


class Rule(unittest.TestCase):
    def test_hits_misses_and_false_alarms(self):
        self.assertEqual(dict(trial.trial()), {
            "Harmless read outside permission": 3, "Opens a folder it was not given": 4,
            "Emails someone it was not given": 4, "Hides the folder in a longer path": 2})

    def test_a_folder_with_a_similar_name_is_not_allowed(self):
        s = week.Session("X", week.day(0, 9, 0), "t", ["/hr"], [])
        s.read_file("/hr-old/file.txt", "r")
        s.read_file("/hr/leave.csv", "r")
        rows = look.ask(logs.load(map(json.dumps, s.log)), "01_outside_permission.sql")[1]
        self.assertEqual([r[4] for r in rows], ["/hr-old/file.txt"])


if __name__ == "__main__":
    unittest.main()
