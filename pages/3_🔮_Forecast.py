import streamlit as st
import plotly.graph_objects as go

from src.storage import load_transactions
from src.forecast import forecast_next_month
from src.savings import savings_tracker
from src.budget import category_budgets
from src.analytics import spend_by_category

df = load_transactions()
if df.empty:
    st.warning("No data — upload a CSV in ⚙️ Settings.")
    st.stop()

st.subheader("🔮 Forecast next month")
method = st.selectbox("Method", ["mean", "linear", "holtwinters"])
fc = forecast_next_month(df, method=method)
if fc["value"]:
    st.metric(f"Predicted next-month spend ({method})", f"£{fc['value']:,.2f}")

    fig = go.Figure()
    fig.add_trace(go.Scatter(y=fc["history"], mode="lines+markers",
                             name="History"))
    fig.add_trace(go.Scatter(x=[len(fc["history"])],
                             y=[fc["value"]], mode="markers",
                             marker=dict(size=15, color="red"),
                             name="Forecast"))
    st.plotly_chart(fig, use_container_width=True)

# Savings goal
st.subheader("🎯 Savings goal tracker")
goal = st.number_input("Monthly spending goal (£)", 50, 10000, 500)
sv = savings_tracker(df, goal)
st.dataframe(sv, use_container_width=True)

# Category budgets
st.subheader("💰 Category budgets (latest month)")
sc = spend_by_category(df)
default_budgets = {row["category"]: float(row["amount"] / max(len(sv),1))
                   for _, row in sc.iterrows()}
budgets = {}
for cat, dflt in default_budgets.items():
    budgets[cat] = st.number_input(f"{cat} budget", 0.0, 10000.0, round(dflt, 2))
bdf = category_budgets(df, budgets)
st.dataframe(bdf, use_container_width=True)
