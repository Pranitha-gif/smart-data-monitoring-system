from datetime import datetime, timezone
from .db import _safe


def _result(check, table, ok, message, value=None):
    return {"check": check, "table": table, "status": "PASS" if ok else "FAIL",
            "message": message, "value": value}


def freshness(db, table, cfg, ts_col):
    t, c = _safe(table), _safe(ts_col)
    latest = db.query(f"SELECT MAX({c}) AS m FROM {t}")[0]["m"]
    if latest is None:
        return _result("freshness", table, False, "No timestamps found")
    ts = datetime.fromisoformat(latest)
    if ts.tzinfo is None:
        ts = ts.astimezone()  # treat naive timestamps as local time
    age = (datetime.now(timezone.utc) - ts).total_seconds() / 60
    ok = age <= cfg["max_age_minutes"]
    return _result("freshness", table, ok,
                   f"Latest data is {age:.0f} min old (limit {cfg['max_age_minutes']})",
                   round(age, 1))


def row_count(db, table, cfg, ts_col=None):
    n = db.query(f"SELECT COUNT(*) AS n FROM {_safe(table)}")[0]["n"]
    ok = n >= cfg["min_rows"]
    return _result("row_count", table, ok, f"{n} rows (minimum {cfg['min_rows']})", n)


def null_rate(db, table, cfg, ts_col=None):
    t, c = _safe(table), _safe(cfg["column"])
    row = db.query(f"SELECT COUNT(*) AS total, "
                   f"SUM(CASE WHEN {c} IS NULL THEN 1 ELSE 0 END) AS nulls FROM {t}")[0]
    total, nulls = row["total"], row["nulls"] or 0
    rate = nulls / total if total else 0.0
    ok = rate <= cfg["max_rate"]
    return _result("null_rate", table, ok,
                   f"{c}: {rate:.1%} NULL (limit {cfg['max_rate']:.1%})", round(rate, 4))


def duplicates(db, table, cfg, ts_col=None):
    t, c = _safe(table), _safe(cfg["column"])
    d = db.query(f"SELECT COUNT(*) AS d FROM (SELECT {c} FROM {t} "
                 f"GROUP BY {c} HAVING COUNT(*) > 1)")[0]["d"]
    return _result("duplicates", table, d == 0, f"{c}: {d} duplicated values", d)


CHECKS = {"freshness": freshness, "row_count": row_count,
          "null_rate": null_rate, "duplicates": duplicates}
