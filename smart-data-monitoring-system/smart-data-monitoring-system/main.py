import argparse
import json
import time
from monitor.runner import run_once


def main():
    p = argparse.ArgumentParser(description="Smart Data Monitoring System")
    p.add_argument("--config", default="config.json")
    p.add_argument("--loop", type=int, metavar="SECONDS",
                   help="repeat the run every N seconds")
    args = p.parse_args()

    with open(args.config, encoding="utf-8") as f:
        config = json.load(f)

    while True:
        report, path = run_once(config)
        print(f"\nRun {report['run_at']}: {report['passed']}/{report['total']} passed, "
              f"{report['failed']} failed. Report: {path}\n")
        if not args.loop:
            break
        time.sleep(args.loop)


if __name__ == "__main__":
    main()
