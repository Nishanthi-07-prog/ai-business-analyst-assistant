import sqlite3
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
from assistant import answer

st.set_page_config(page_title="AI Business Analyst", page_icon="📊")
st.title("📊 AI Business Analyst Assistant")
st.write("Ask a business question about the sales data (Jan to Jun 2026).")


@st.cache_data
def load_monthly():
    conn = sqlite3.connect("sales.db")
    df = pd.read_sql("""
        SELECT substr(order_date, 1, 7) AS month,
               SUM(revenue) AS revenue
        FROM orders
        GROUP BY month
    """, conn)
    conn.close()
    return df


question = st.text_input("Your question", "Why did revenue drop in March?")

if st.button("Analyze"):
    with st.spinner("Analyzing the data..."):
        try:
            st.subheader("Insight")
            st.write(answer(question))
        except Exception as e:
            st.error("Something went wrong. Please try again in a moment.")

st.subheader("Monthly Revenue")
df = load_monthly()
colors = ["red" if m == "2026-03" else "steelblue" for m in df["month"]]
fig, ax = plt.subplots(figsize=(8, 4))
ax.bar(df["month"], df["revenue"] / 1_000_000, color=colors)
ax.set_ylabel("Revenue (millions)")
ax.set_xlabel("Month")
st.pyplot(fig)