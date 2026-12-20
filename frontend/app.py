import pandas as pd
import requests
import streamlit as st

API = "http://127.0.0.1:8000"
st.set_page_config(page_title="FinPulse AI", page_icon="💸", layout="wide")
st.title("💸 FinPulse AI")
st.caption("Personal spending insights from synthetic demo history · amounts in INR")
try:
    users = requests.get(f"{API}/transactions", params={"user_id": "demo_01", "limit": 1}, timeout=3)
    users.raise_for_status()
except requests.RequestException:
    st.error("Start the API first: `uvicorn backend.app.main:app --reload`")
    st.stop()

user = st.sidebar.selectbox("Demo user", [f"demo_{i:02d}" for i in range(1, 9)])
st.sidebar.caption("Synthetic data only")
try:
    response = requests.get(f"{API}/analysis/{user}", timeout=15)
    response.raise_for_status()
    data = response.json()
    a, b, c = st.columns(3)
    a.metric("Recorded expenses", f"₹{data['expense_total_inr']:,.0f}")
    b.metric("This month", f"₹{data['current_month_inr']:,.0f}")
    c.metric("Simple 30-day estimate", f"₹{data['estimated_30_day_spend_inr']:,.0f}")
    st.subheader("Spending by category")
    st.bar_chart(pd.Series(data["category_totals_inr"], name="INR").sort_values(ascending=False))
    st.subheader("Personalized observations")
    for tip in data["tips"]:
        st.info(tip)
    with st.expander("Add a transaction"):
        with st.form("add_transaction"):
            tx_date = st.date_input("Date")
            description = st.text_input("Merchant or description")
            category = st.selectbox("Category", ["Food", "Transport", "Shopping", "Bills", "Rent", "Utilities", "Entertainment", "Healthcare", "Other", "Salary"])
            amount = st.number_input("Amount (₹)", min_value=1.0, value=250.0)
            kind = st.selectbox("Type", ["expense", "income"])
            if st.form_submit_button("Save"):
                result = requests.post(f"{API}/transactions", json={"user_id": user, "date": tx_date.isoformat(), "description": description or category, "category": category, "amount_inr": amount, "transaction_type": kind}, timeout=10)
                if result.ok:
                    st.success("Saved. Refresh the page to update the analysis.")
                else:
                    st.error(result.text)
    with st.expander("Recent transactions"):
        rows = requests.get(f"{API}/transactions", params={"user_id": user, "limit": 100}, timeout=10).json()
        st.dataframe(pd.DataFrame(rows).sort_values("date", ascending=False), use_container_width=True, hide_index=True)
except requests.RequestException as exc:
    st.error(f"Could not load analysis: {exc}")
