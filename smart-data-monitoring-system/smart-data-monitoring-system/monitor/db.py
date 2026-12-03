import sqlite3


class Database:
    """Thin SQLite wrapper. Swap this class to monitor another database."""

    def __init__(self, path):
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row

    def query(self, sql, params=()):
        return self.conn.execute(sql, params).fetchall()

    def execute(self, sql, params=()):
        self.conn.execute(sql, params)
        self.conn.commit()

    def close(self):
        self.conn.close()


def _safe(identifier):
    """Allow only simple identifiers to avoid SQL injection via config."""
    if not identifier.replace("_", "").isalnum():
        raise ValueError(f"Invalid identifier: {identifier}")
    return identifier
