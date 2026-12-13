import re
import sqlite3
import pandas as pd
from assistant import ask_llm

SCHEMA = """
Table customers(customer_id INTEGER, name TEXT, city TEXT)
Table orders(order_id INTEGER, order_date TEXT, customer_id INTEGER,
             category TEXT, quantity INTEGER, unit_price REAL, revenue REAL)

Notes:
- order_date is text in the format YYYY-MM-DD. Data covers 2026-01 to 2026-06.
- To get the month, use substr(order_date, 1, 7), e.g. '2026-03'.
- Categories: Electronics, Furniture, Clothing, Groceries.
- Cities: Chennai, Mumbai, Delhi, Bengaluru, Hyderabad.
- revenue = quantity * unit_price. Use SUM(revenue) for revenue totals.
"""


def build_prompt(question, bad_sql=None, error=None):
    prompt = f"""You write SQLite queries.
{SCHEMA}
Rules:
- Return exactly ONE SELECT query and nothing else (no explanation, no markdown).
- Use only the tables and columns listed above.
- Add LIMIT 20 unless the question asks for a total or a single value.
- Always include the measure (for example SUM(revenue) AS total_revenue) as a column next to any names, even when the question only asks "which".
Question: {question}"""
    if bad_sql:
        prompt += f"\n\nYour previous query failed.\nQuery: {bad_sql}\nError: {error}\nWrite a corrected query."
    return prompt


def clean_sql(text):
    text = text.strip()
    text = re.sub(r"^```(?:sql)?", "", text, flags=re.IGNORECASE).strip()
    text = re.sub(r"```$", "", text).strip()
    return text.rstrip(";").strip()


def check_sql(sql):
    lowered = sql.lower()
    if not (lowered.startswith("select") or lowered.startswith("with")):
        raise ValueError("Only SELECT queries are allowed.")
    if ";" in sql:
        raise ValueError("Only one statement is allowed.")
    banned = r"\b(insert|update|delete|drop|alter|create|attach|pragma|replace|vacuum)\b"
    if re.search(banned, lowered):
        raise ValueError("This query contains a blocked keyword.")


def run_sql(sql):
    conn = sqlite3.connect("file:sales.db?mode=ro", uri=True)
    try:
        return pd.read_sql(sql, conn)
    finally:
        conn.close()


def ask_data(question):
    sql = clean_sql(ask_llm(build_prompt(question)))
    for attempt in range(2):
        try:
            check_sql(sql)
            df = run_sql(sql)
            break
        except Exception as e:
            if attempt == 1:
                raise
            sql = clean_sql(ask_llm(build_prompt(question, sql, str(e))))

    prompt = f"""You are a business analyst. Using ONLY the result table below,
answer the question in 2-3 simple sentences for a business manager.
Include the key numbers. Do not invent any numbers.
Do not mention "the table", "the data provided" or "the report".
Question: {question}
Result table:
{df.head(20).to_string(index=False)}"""
    return sql, df, ask_llm(prompt)


if __name__ == "__main__":
    q = input("Ask a question about the sales data: ")
    sql, df, answer = ask_data(q)
    print("\nSQL used:\n" + sql)
    print("\nResult:\n" + df.to_string(index=False))
    print("\nAnswer:\n" + answer)