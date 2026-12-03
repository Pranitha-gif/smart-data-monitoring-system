"""Creates demo.db with tables that deliberately trigger some alerts."""
import random
import sqlite3
from datetime import datetime, timedelta

conn = sqlite3.connect("demo.db")
conn.executescript("""
DROP TABLE IF EXISTS orders; DROP TABLE IF EXISTS customers;
CREATE TABLE orders (order_id INTEGER, customer_id INTEGER, amount REAL, created_at TEXT);
CREATE TABLE customers (customer_id INTEGER, email TEXT, updated_at TEXT);
""")

now = datetime.now()
for i in range(150):
    cust = None if random.random() < 0.08 else random.randint(1, 20)   # too many NULLs
    ts = (now - timedelta(hours=3, minutes=i)).isoformat()             # stale data
    conn.execute("INSERT INTO orders VALUES (?,?,?,?)",
                 (i, cust, round(random.uniform(5, 500), 2), ts))
conn.execute("INSERT INTO orders VALUES (5, 3, 10.0, ?)",
             ((now - timedelta(hours=3)).isoformat(),))                # duplicate order_id

for i in range(20):
    conn.execute("INSERT INTO customers VALUES (?,?,?)",
                 (i, f"user{i}@example.com", now.isoformat()))
conn.commit()
conn.close()
print("demo.db created")
