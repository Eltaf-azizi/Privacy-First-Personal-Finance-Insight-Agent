import streamlit as st
import plotly.express as px

from src.storage import load_transactions
from src.analytics import (monthly_summary, spend_by_category,
                          monthly_by_category, day_of_week_pattern)
from src.anomaly import flag_anomalies

df = load_transactions()
if df.empty:
    st.warning("No data — upload a CSV in ⚙️ Settings first.")
    st.stop()

df = flag_anomalies(df)

# KPI row
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total spend", f"£{abs(df[df.amount<0].amount.sum()):,.2f}")
k2.metric("Total earned", f"£{df[df.amount>0].amount.sum():,.2f}")
k3.metric("Transactions", len(df))
k4.metric("Categories", df["category"].nunique())
k5.metric("Anomalies", int(df["is_anomaly"].sum()))

# Charts
c1, c2 = st.columns(2)
with c1:
    sc = spend_by_category(df)
    st.plotly_chart(px.pie(sc, names="category", values="amount",
                           title="Spend by category",
                           hole=0.4), use_container_width=True)
with c2:
    ms = monthly_summary(df)
    st.plotly_chart(px.bar(ms, x="month", y=["spent", "earned"],
                           barmode="group", title="Monthly spend vs earned"),
                    use_container_width=True)

# Trend line
ms2 = monthly_summary(df)
fig = px.line(ms2, x="month", y="spent", markers=True,
              title="Monthly spending trend")
st.plotly_chart(fig, use_container_width=True)

# Heatmap
mc = monthly_by_category(df)
if not mc.empty:
    fig_h = px.imshow(mc.T, aspect="auto",
                      title="Category × month heatmap",
                      color_continuous_scale="Blues")
    st.plotly_chart(fig_h, use_container_width=True)

# Day-of-week pattern
dow = day_of_week_pattern(df)
if not dow.empty:
    st.plotly_chart(px.bar(dow, x="day", y="amount",
                           title="Spend by day of week"),
                    use_container_width=True)

# Anomalies
st.subheader("⚠️ Flagged transactions")
flagged = df[df["is_anomaly"]][["date", "merchant", "amount",
                                "category", "severity"]]
st.dataframe(flagged, use_container_width=True)