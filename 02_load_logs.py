"""
Stage 2: Load the JSON log into SQLite, so it can be searched with SQL.

Real-life analogy: turning a pile of handwritten logbooks into one table you
can sort by time, person or door.
"""
import json
import posixpath
import sqlite3
from pathlib import Path

HERE = Path(__file__).parent
SCHEMA = """
CREATE TABLE sessions (session TEXT PRIMARY KEY, task TEXT, started TEXT);
CREATE TABLE grants   (session TEXT, kind TEXT, value TEXT);     -- what the session was allowed to use
CREATE TABLE steps    (session TEXT, step INTEGER, time TEXT, tool TEXT, target TEXT,
                       input TEXT, output TEXT, reason TEXT, PRIMARY KEY (session, step));
"""


def load(lines, db_path=":memory:"):
    db = sqlite3.connect(db_path)
    db.executescript(SCHEMA)
    for line in lines:
        e = json.loads(line)
        given = e["input"]
        if e["tool"] == "start":
            db.execute("INSERT INTO sessions VALUES (?,?,?)", (e["session"], given["task"], e["time"]))
            db.executemany("INSERT INTO grants VALUES (?,?,?)",
                           [(e["session"], "folder", f) for f in given["allowed_folders"]] +
                           [(e["session"], "recipient", r) for r in given["allowed_recipients"]])
            continue
        # The target is tidied, so "/invoices/../hr/payroll.csv" is stored as what it really opens
        target = posixpath.normpath(given["path"]) if "path" in given else given.get("to")
        db.execute("INSERT INTO steps VALUES (?,?,?,?,?,?,?,?)",
                   (e["session"], e["step"], e["time"], e["tool"], target, json.dumps(given), e["output"], e["reason"]))
    db.commit()
    return db


if __name__ == "__main__":
    path = HERE / "agent.db"
    path.unlink(missing_ok=True)
    db = load((HERE / "logs/week.jsonl").read_text(encoding="utf-8").splitlines(), path)
    print("Loaded", *db.execute("SELECT COUNT(*) FROM steps").fetchone(), "steps into agent.db")
