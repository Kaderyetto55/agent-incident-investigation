"""Stage 3: Run every query on the week's log and print the evidence."""
import importlib
from pathlib import Path

HERE = Path(__file__).parent
load = importlib.import_module("02_load_logs").load


def ask(db, name):
    cur = db.execute((HERE / "sql" / name).read_text(encoding="utf-8"))
    return [c[0] for c in cur.description], cur.fetchall()


def evidence(db):
    out = ["# Evidence", "Written by `03_investigate.py` from `logs/week.jsonl`."]
    for path in sorted((HERE / "sql").glob("*.sql")):
        head, rows = ask(db, path.name)
        question = path.read_text(encoding="utf-8").splitlines()[0].lstrip("- ")
        body = [[str(v).replace("\n", "<br>") for v in row] for row in rows]
        out += [f"## {question}", "\n".join("| " + " | ".join(r) + " |" for r in [head, ["---"] * len(head)] + body)]
    return "\n\n".join(out) + "\n"


if __name__ == "__main__":
    text = evidence(load((HERE / "logs/week.jsonl").read_text(encoding="utf-8").splitlines()))
    (HERE / "evidence.md").write_text(text, encoding="utf-8")
    print(text)
