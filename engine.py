import sqlite3
import pandas as pd

def explain_drop(month, prev_month, db="sales.db"):
    conn = sqlite3.connect(db)
    df = pd.read_sql(
        "SELECT order_date, customer_id, category, revenue FROM orders", conn)
    conn.close()

    df["month"] = df["order_date"].str[:7]
    cur = df[df["month"] == month]
    prev = df[df["month"] == prev_month]

    rev_cur = cur["revenue"].sum()
    rev_prev = prev["revenue"].sum()
    pct = (rev_cur - rev_prev) / rev_prev * 100
    lines = [f"Revenue changed by {pct:.1f}% from {prev_month} to {month}, because:"]

    # category
    cat = pd.concat([
        prev.groupby("category")["revenue"].sum().rename("prev"),
        cur.groupby("category")["revenue"].sum().rename("cur"),
    ], axis=1).fillna(0)
    cat["change"] = cat["cur"] - cat["prev"]
    worst_cat = cat["change"].idxmin()
    cat_pct = cat.loc[worst_cat, "change"] / cat.loc[worst_cat, "prev"] * 100
    lines.append(f"- {worst_cat} sales changed by {cat_pct:.0f}%")

    # customers
    cust = pd.concat([
        prev.groupby("customer_id")["revenue"].sum().rename("prev"),
        cur.groupby("customer_id")["revenue"].sum().rename("cur"),
    ], axis=1).fillna(0)
    cust["change"] = cust["cur"] - cust["prev"]
    top2 = cust["change"].nsmallest(2)
    ids = [int(i) for i in top2.index]
    lines.append(f"- Customers {ids} reduced their spending by {-top2.sum():,.0f} combined")

    # orders and order value
    lines.append(f"- Number of orders went from {len(prev)} to {len(cur)}")
    lines.append(f"- Average order value went from {prev['revenue'].mean():,.0f} to {cur['revenue'].mean():,.0f}")

    return "\n".join(lines)

if __name__ == "__main__":
    print(explain_drop("2026-03", "2026-02"))