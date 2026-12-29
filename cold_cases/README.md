# Cold cases

A random draw picks what goes wrong in each case, and the answer stays sealed until the conclusion is written.

Project by Abdoul Kader Camara. Cases investigated with AI (Claude) as worked examples. Claude also wrote the generator, so it knew the kinds of incident that could be drawn, but not which one was.

| Case | What it turned out to be |
| --- | --- |
| [2](case-2/REPORT.md) | A planted line that travelled through shared notes |
| [3](case-3/REPORT.md) | A report of work that was never done |

To make a new one that nobody has seen:

```bash
python 05_cold_case.py new 4     # makes case-4 and its agent.db
python 05_cold_case.py open 4    # only after your report is written
```

Don't read `05_cold_case.py` before finishing a case. It lists every kind of incident.
