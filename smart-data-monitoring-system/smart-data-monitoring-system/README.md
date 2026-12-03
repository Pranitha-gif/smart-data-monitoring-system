# Smart Data Monitoring System

A simple, dependency-free (Python 3.9+ standard library only) base project that
monitors data tables for quality and freshness problems, raises alerts, and
writes a run report.

## What it checks
| Check | Meaning |
|-------|---------|
| `freshness`  | Newest timestamp in a table is not older than N minutes |
| `row_count`  | Table has at least N rows |
| `null_rate`  | Share of NULLs in a column is below a threshold |
| `duplicates` | No duplicate values in a key column |

## Project layout
```
main.py                  # CLI entry point
config.json              # database, tables and thresholds
monitor/db.py            # SQLite helper
monitor/checks.py        # the four checks
monitor/alerts.py        # console + log-file alerting
monitor/runner.py        # runs checks, stores history, builds report
scripts/seed_demo_data.py# creates a demo database with deliberate problems
tests/test_checks.py     # unit tests
```

## Quick start
```bash
python scripts/seed_demo_data.py     # creates demo.db
python main.py                       # one monitoring run
python main.py --loop 60             # repeat every 60 seconds
python -m unittest discover tests    # run tests
```

Outputs: console summary, `alerts.log`, `reports/report_<timestamp>.json`,
and a `check_history` table inside the database.

## Adapting it
Point `database` in `config.json` at your own SQLite file and list your tables
and checks. To monitor another database (Postgres, etc.), replace `monitor/db.py`
with a connector exposing the same `query(sql, params)` method.
