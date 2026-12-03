<h1 align"center"> E6 · Privacy-First Personal-Finance Insight Agent</h1>


> **Q2 · Economics · 26, 30h over 4 weeks · Prerequisites: pandas, E1**


Hey 👋 I'm a 17-year-old student who got tired of handing my bank CSV to random budgeting apps that upload everything to a server I'll never see. So for this quarter's project I built an agent that reads your transaction CSV, categorises it, spots weird spending, and answers questions like *"how much did I spend on food in March?"* — **entirely on your machine**.

No cloud. No API keys leaving your laptop. No "we take your privacy seriously" marketing fluff. Just pandas, SQLite, a local LLM, and Streamlit.

---


## ✨ What it does

- **Imports any bank CSV** with a configurable column mapping (because every bank names their columns differently).
- **Categorises transactions** with rules first, and only asks the local LLM when the rule is unsure.
- **Monthly summaries, trends, and anomaly flags** so you can see where your money actually goes.
- **Natural-language Q&A** over your data — plain English in, plain English out.
- **Charts** for spend by category and spend over time.
- **Runs 100% locally.** Documented guarantee, not a vibe.


---

