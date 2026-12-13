import sqlite3
import pandas as pd


def explain_drop(month, prev_month, db="sales.db"):
    conn = sqlite3.connect(db)
    params = {"cur": month, "prev": prev_month}

    # 1. Revenue, orders and average order value for both months
    totals = pd.read_sql("""
        SELECT substr(order_date, 1, 7) AS month,
               SUM(revenue) AS revenue,
               COUNT(*) AS orders,
               AVG(revenue) AS aov
        FROM orders
        WHERE substr(order_date, 1, 7) IN (:cur, :prev)
        GROUP BY month
    """, conn, params=params).set_index("month")

    # 2. Revenue change by category
    cat = pd.read_sql("""
        SELECT category,
               SUM(CASE WHEN substr(order_date, 1, 7) = :prev
                        THEN revenue ELSE 0 END) AS prev,
               SUM(CASE WHEN substr(order_date, 1, 7) = :cur
                        THEN revenue ELSE 0 END) AS cur
        FROM orders
        GROUP BY category
    """, conn, params=params)

    # 3. The two customers whose revenue fell the most
    cust = pd.read_sql("""
        SELECT customer_id,
               SUM(CASE WHEN substr(order_date, 1, 7) = :cur
                        THEN revenue ELSE 0 END)
             - SUM(CASE WHEN substr(order_date, 1, 7) = :prev
                        THEN revenue ELSE 0 END) AS change
        FROM orders
        GROUP BY customer_id
        ORDER BY change
        LIMIT 2
    """, conn, params=params)

    conn.close()

    # Build the explanation from the SQL results
    rev_cur = totals.loc[month, "revenue"]
    rev_prev = totals.loc[prev_month, "revenue"]
    pct = (rev_cur - rev_prev) / rev_prev * 100
    lines = [f"Revenue changed by {pct:.1f}% from {prev_month} to {month}, because:"]

    cat["change"] = cat["cur"] - cat["prev"]
    worst = cat.sort_values("change").iloc[0]
    cat_pct = worst["change"] / worst["prev"] * 100
    lines.append(f"- {worst['category']} sales changed by {cat_pct:.0f}%")

    ids = [int(i) for i in cust["customer_id"]]
    lines.append(f"- Customers {ids} reduced their spending by {-cust['change'].sum():,.0f} combined")

    lines.append(f"- Number of orders went from {int(totals.loc[prev_month, 'orders'])} to {int(totals.loc[month, 'orders'])}")
    lines.append(f"- Average order value went from {totals.loc[prev_month, 'aov']:,.0f} to {totals.loc[month, 'aov']:,.0f}")

    return "\n".join(lines)


if __name__ == "__main__":
    print(explain_drop("2026-03", "2026-02"))