import sqlite3
import random
import calendar
from datetime import date

random.seed(42)

conn = sqlite3.connect("sales.db")
cur = conn.cursor()

cur.executescript("""
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS orders;
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    name TEXT,
    city TEXT
);
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    order_date TEXT,
    customer_id INTEGER,
    category TEXT,
    quantity INTEGER,
    unit_price REAL,
    revenue REAL
);
""")

cities = ["Chennai", "Mumbai", "Delhi", "Bengaluru", "Hyderabad"]
for i in range(1, 61):
    cur.execute("INSERT INTO customers VALUES (?, ?, ?)",
                (i, f"Customer {i}", random.choice(cities)))

categories = {
    "Electronics": (8000, 40000),
    "Furniture": (3000, 15000),
    "Clothing": (500, 3000),
    "Groceries": (100, 1000),
}

order_id = 1
for month in range(1, 7):
    days = calendar.monthrange(2026, month)[1]
    is_march = (month == 3)

    num_orders = 650 if is_march else 800
    cat_weights = [15, 20, 25, 25] if is_march else [30, 20, 25, 25]
    cust_weights = [1] * 60
    if not is_march:
        cust_weights[0] = 12   # Customer 1 is a big buyer
        cust_weights[1] = 12   # Customer 2 is a big buyer

    for _ in range(num_orders):
        d = date(2026, month, random.randint(1, days))
        cust = random.choices(range(1, 61), weights=cust_weights)[0]
        cat = random.choices(list(categories), weights=cat_weights)[0]
        low, high = categories[cat]
        price = round(random.uniform(low, high), 2)
        if is_march:
            price = round(price * 0.9, 2)
        qty = random.randint(1, 3)
        cur.execute("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (order_id, d.isoformat(), cust, cat, qty, price, price * qty))
        order_id += 1

conn.commit()

for row in cur.execute("""
    SELECT substr(order_date, 1, 7) AS month, ROUND(SUM(revenue))
    FROM orders GROUP BY month
"""):
    print(row)

conn.close()