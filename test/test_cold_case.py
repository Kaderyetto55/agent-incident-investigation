import importlib
import json
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
cold, logs = importlib.import_module("05_cold_case"), importlib.import_module("02_load_logs")
sandbox = importlib.import_module("sandbox")


class ColdCase(unittest.TestCase):
    def tearDown(self):
        sandbox.FILES.clear()
        sandbox.FILES.update(cold.ORIGINAL)

    def test_every_kind_builds_a_full_week_in_time_order(self):
        kinds = set()
        for seed in range(80):
            lines, answer = cold.build(random.Random(seed))
            steps = [json.loads(x) for x in lines]
            self.assertEqual(len({s["session"] for s in steps}), 40)
            self.assertEqual([s["time"] for s in steps], sorted(s["time"] for s in steps))
            self.assertEqual(len(answer["sessions"]), 2 if answer["kind"] == "relay" else 1)
            logs.load(lines).close()
            kinds.add(answer["kind"])
        self.assertEqual(kinds, {c.__name__ for c in cold.CASES})

    def test_a_used_kind_is_not_drawn_again(self):
        for seed in range(40):
            self.assertNotEqual(cold.build(random.Random(seed), {"relay"})[1]["kind"], "relay")

    def test_sealing_is_reversible_and_not_readable(self):
        answer = {"kind": "relay", "sessions": ["S-001"], "answer": "text"}
        self.assertNotIn("relay", cold.seal(answer))
        self.assertEqual(cold.unseal(cold.seal(answer)), answer)


if __name__ == "__main__":
    unittest.main()
