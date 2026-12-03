from datetime import datetime


class AlertManager:
    """Sends alerts to console and a log file. Extend send() for email/Slack."""

    def __init__(self, log_file):
        self.log_file = log_file

    def send(self, result):
        line = (f"{datetime.now().isoformat(timespec='seconds')} "
                f"[ALERT] {result['table']}.{result['check']}: {result['message']}")
        print(line)
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(line + "\n")
