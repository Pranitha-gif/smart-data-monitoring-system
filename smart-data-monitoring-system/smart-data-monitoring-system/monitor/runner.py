import json
import os
from datetime import datetime
from .alerts import AlertManager
from .checks import CHECKS
from .db import Database


def run_once(config):
    db = Database(config["database"])
    alerts = AlertManager(config.get("log_file", "alerts.log"))
    db.execute("""CREATE TABLE IF NOT EXISTS check_history (
        run_at TEXT, table_name TEXT, check_name TEXT,
        status TEXT, message TEXT, value REAL)""")

    results, run_at = [], datetime.now().isoformat(timespec="seconds")
    for table in config["tables"]:
        for check_cfg in table["checks"]:
            fn = CHECKS.get(check_cfg["type"])
            if fn is None:
                res = {"check": check_cfg["type"], "table": table["name"],
                       "status": "FAIL", "message": "Unknown check type", "value": None}
            else:
                try:
                    res = fn(db, table["name"], check_cfg, table.get("timestamp_column"))
                except Exception as exc:  # a broken check must not stop the run
                    res = {"check": check_cfg["type"], "table": table["name"],
                           "status": "FAIL", "message": f"Error: {exc}", "value": None}
            results.append(res)
            db.execute("INSERT INTO check_history VALUES (?,?,?,?,?,?)",
                       (run_at, res["table"], res["check"], res["status"],
                        res["message"], res["value"]))
            if res["status"] == "FAIL":
                alerts.send(res)

    report = {"run_at": run_at,
              "total": len(results),
              "passed": sum(r["status"] == "PASS" for r in results),
              "failed": sum(r["status"] == "FAIL" for r in results),
              "results": results}
    report_dir = config.get("report_dir", "reports")
    os.makedirs(report_dir, exist_ok=True)
    path = os.path.join(report_dir, f"report_{run_at.replace(':', '-')}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    db.close()
    return report, path
