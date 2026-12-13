import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

conn = sqlite3.connect("sales.db")
df = pd.read_sql("""
    SELECT substr(order_date, 1, 7) AS month,
           SUM(revenue) AS revenue
    FROM orders
    GROUP BY month
""", conn)
conn.close()

plt.figure(figsize=(8, 5))
plt.bar(df["month"], df["revenue"] / 1_000_000)
plt.title("Monthly Revenue")
plt.xlabel("Month")
plt.ylabel("Revenue (millions)")
plt.tight_layout()
plt.savefig("revenue_chart.png")
plt.show()