import sqlite3
import pandas as pd

conn = sqlite3.connect("sales.db")

# 1. Month-over-month change with a CTE and LAG()
q1 = """
WITH monthly AS (
    SELECT substr(order_date, 1, 7) AS month,
           SUM(revenue) AS revenue
    FROM orders
    GROUP BY month
)
SELECT month,
       ROUND(revenue) AS revenue,
       ROUND(LAG(revenue) OVER (ORDER BY month)) AS prev_revenue,
       ROUND((revenue - LAG(revenue) OVER (ORDER BY month)) * 100.0
             / LAG(revenue) OVER (ORDER BY month), 1) AS pct_change
FROM monthly
"""
print("MONTH OVER MONTH")
print(pd.read_sql(q1, conn))

# 2. JOIN + CASE WHEN + RANK(): biggest customer drops, with city
q2 = """
WITH cust AS (
    SELECT o.customer_id,
           c.city,
           SUM(CASE WHEN substr(o.order_date, 1, 7) = '2026-02'
                    THEN o.revenue ELSE 0 END) AS feb,
           SUM(CASE WHEN substr(o.order_date, 1, 7) = '2026-03'
                    THEN o.revenue ELSE 0 END) AS mar
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    GROUP BY o.customer_id, c.city
)
SELECT customer_id, city,
       ROUND(feb) AS feb, ROUND(mar) AS mar,
       ROUND(mar - feb) AS change,
       RANK() OVER (ORDER BY mar - feb) AS drop_rank
FROM cust
ORDER BY drop_rank
LIMIT 5
"""
print("\nTOP 5 CUSTOMER DROPS")
print(pd.read_sql(q2, conn))

# 3. HAVING: categories that sold more than 1M in total
q3 = """
SELECT category, ROUND(SUM(revenue)) AS total_revenue
FROM orders
GROUP BY category
HAVING SUM(revenue) > 1000000
ORDER BY total_revenue DESC
"""
print("\nBIG CATEGORIES")
print(pd.read_sql(q3, conn))

conn.close()