import sqlite3
from text_to_sql import check_sql

tests = [
    "SELECT * FROM orders LIMIT 5",
    "DELETE FROM orders",
    "DROP TABLE orders",
    "SELECT 1; DROP TABLE orders",
    "UPDATE orders SET revenue = 0",
    "WITH x AS (SELECT 1 AS n) SELECT * FROM x",
]

print("KEYWORD CHECK")
for sql in tests:
    try:
        check_sql(sql)
        print("ALLOWED:", sql)
    except ValueError as e:
        print("BLOCKED:", sql, "->", e)

print("\nREAD-ONLY CONNECTION")
conn = sqlite3.connect("file:sales.db?mode=ro", uri=True)
try:
    conn.execute("DELETE FROM orders")
    print("Delete worked (this should NOT happen)")
except Exception as e:
    print("Blocked by the database itself:", e)
conn.close()