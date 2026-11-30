import streamlit as st
from src.ingest import load_transactions
from src.categorise import categorise
from src.anomaly import flag_anomalies
from src.storage import save_transactions, load_transactions as load_from_db
from src.validate import validate_transactions

st.subheader("📤 Upload a CSV")

uploaded = st.file_uploader("Upload your bank CSV", type=["csv"])

if uploaded is not None:
    import pandas as pd
    preview = pd.read_csv(uploaded, nrows=0)
    cols = list(preview.columns)
    uploaded.seek(0)

    st.write("**Map your columns:**")
    c1, c2, c3 = st.columns(3)
    date_col = c1.selectbox("Date", cols,
                            index=cols.index("Date") if "Date" in cols else 0)
    desc_col = c2.selectbox("Description", cols,
                            index=cols.index("Description") if "Description" in cols else 0)
    amt_col = c3.selectbox("Amount", cols,
                           index=cols.index("Amount") if "Amount" in cols else 0)
    mapping = {date_col: "date", desc_col: "description", amt_col: "amount"}

    use_llm = st.checkbox("Use local LLM fallback (Ollama)", value=False)

    if st.button("🚀 Process & save"):
        try:
            df = load_transactions(uploaded, mapping=mapping)
            report = validate_transactions(df)
            st.text(report.summary())
            if report.ok:
                df = categorise(df, use_llm=use_llm)
                df = flag_anomalies(df)
                save_transactions(df)
                st.success(f"Saved {len(df)} transactions")
                st.dataframe(df.head(20))
        except Exception as e:
            st.error(f"Error: {e}")

st.divider()
st.subheader("📂 Current data")
current = load_from_db()
if current.empty:
    st.info("No data loaded yet.")
else:
    st.dataframe(current.head(30), use_container_width=True)
    st.caption(f"Total: {len(current)} rows")