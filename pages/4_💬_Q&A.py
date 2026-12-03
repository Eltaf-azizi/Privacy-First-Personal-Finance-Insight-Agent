import streamlit as st
from src.storage import load_transactions
from src.qa import answer_question
from src.anomaly import flag_anomalies

df = load_transactions()
if df.empty:
    st.warning("No data — upload a CSV in ⚙️ Settings.")
    st.stop()

df = flag_anomalies(df)

st.subheader("💬 Ask a question")
st.caption("Everything is answered locally — questions never leave the machine.")

q = st.text_input("Your question",
                  placeholder="e.g. how much on dining in march?")
if q:
    answer = answer_question(q, df, use_llm=False)
    st.success(answer)

st.markdown("### Example questions")
for ex in [
    "how much on dining in march?",
    "what is my biggest category?",
    "what is my total spend?",
    "how many transactions in january?",
    "compare groceries and dining",
    "are there any unusual transactions?",
    "what did I spend last month?",
]:
    if st.button(ex):
        st.info(f"**{ex}** → {answer_question(ex, df)}")