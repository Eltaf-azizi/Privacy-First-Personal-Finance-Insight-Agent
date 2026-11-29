import streamlit as st
from src.storage import load_transactions
from src.categorise import save_correction, CATEGORIES

df = load_transactions()
if df.empty:
    st.warning("No data — upload a CSV in ⚙️ Settings.")
    st.stop()

# Filters
c1, c2, c3 = st.columns(3)
cats = c1.multiselect("Category", sorted(df["category"].dropna().unique()))
date_range = c2.date_input("Date range",
                           [df["date"].min(), df["date"].max()])
search = c3.text_input("Search merchant")

view = df.copy()
if cats:
    view = view[view["category"].isin(cats)]
if len(date_range) == 2:
    view = view[(view["date"] >= str(date_range[0])) &
                (view["date"] <= str(date_range[1]))]
if search:
    view = view[view["merchant"].str.contains(search, case=False, na=False)]

st.dataframe(view[["date", "merchant", "amount", "category", "confidence"]],
             use_container_width=True)

# Manual correction
st.subheader("✏️ Correct a transaction")
merchant = st.selectbox("Merchant", sorted(df["merchant"].unique()))
new_cat = st.selectbox("New category", CATEGORIES)
if st.button("Save correction"):
    save_correction(merchant, new_cat)
    st.success(f"Saved: {merchant} → {new_cat}")
    st.rerun()

st.download_button("⬇️ Export filtered CSV",
                   view.to_csv(index=False).encode(),
                   "transactions_filtered.csv", "text/csv")