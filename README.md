<h1 align"center"> E6 · Privacy-First Personal-Finance Insight Agent</h1>


> **Q2 · Economics · 26, 30h over 4 weeks · Prerequisites: pandas, E1**


Hey I'm a 17-year-old student who got tired of handing my bank CSV to random budgeting apps that upload everything to a server I'll never see. So for this quarter's project I built an agent that reads your transaction CSV, categorises it, spots weird spending, and answers questions like *"how much did I spend on food in March?"* — **entirely on your machine**.

No cloud. No API keys leaving your laptop. No "we take your privacy seriously" marketing fluff. Just pandas, SQLite, a local LLM, and Streamlit.

---


## What it does

- **Imports any bank CSV** with a configurable column mapping (because every bank names their columns differently).
- **Categorises transactions** with rules first, and only asks the local LLM when the rule is unsure.
- **Monthly summaries, trends, and anomaly flags** so you can see where your money actually goes.
- **Natural-language Q&A** over your data — plain English in, plain English out.
- **Charts** for spend by category and spend over time.
- **Runs 100% locally.** Documented guarantee, not a vibe.


---

## The Privacy Guarantee (the whole point)


This is the part I care most about. Financial data is about as personal as it gets, and most "free" budgeting apps monetise exactly that data.

**Here is the guarantee, stated plainly:**


> No transaction row, no account balance, no question you type, and no LLM prompt ever leaves the machine running this app.


**How that is enforced:**

1. **Storage is local SQLite.** The database file lives in your project folder. There is no sync, no backup-to-cloud, no telemetry[reference:0].
2. **The LLM runs locally via Ollama.** Ollama runs a model on your own hardware. The Python SDK talks to `http://127.0.0.1:11434` — localhost, not the internet[reference:1].
3. **No external API calls anywhere in the code.** You can literally unplug your Wi-Fi after setup and the app still works.
4. **No analytics, no crash reporting, no "anonymous usage data."** If I wanted your data I'd have to break into your house.

> **The only exception:** if you manually choose a *free cloud API* instead of Ollama (some people do this on low-spec laptops), you are responsible for anonymising the data first. The default and recommended path is Ollama + local model. The README for that path is what you're reading.

---


## 🛠 Tech stack


| Layer | Tool | Why I picked it |
|---|---|---|
| Data wrangling | **pandas** | Prerequisite for the quarter, and honestly the right tool. |
| Local database | **SQLite** | Built into Python, zero setup, single file[reference:2]. |
| Local LLM | **Ollama** | Easiest way to run a model locally; Python SDK is clean[reference:3]. |
| UI | **Streamlit** | Turns a Python script into a dashboard without me learning React. |
| Charts | **Plotly** (via Streamlit) | Interactive pie + line charts for free. |

---


## 🚀 Setup

### 1. Clone and install

```bash
git clone https://github.com/YOUR_USERNAME/e6-privacy-first-finance-agent.git
cd e6-privacy-first-finance-agent
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

2. Install Ollama and pull a small model

Download Ollama from ollama.com/download. Then:

```bash
ollama pull llama3.2:3b
```

Hardware note: llama3.2:3b is a good balance. If your laptop is struggling, try gemma3:1b or qwen3:0.6b. The app does not need a GPU, but it's much faster if you have one.


3. Add your CSV

Drop your bank export into data/transactions.csv. Then edit config.yaml to map your bank's column names:

```yaml
column_mapping:
  date: "Transaction Date"
  description: "Narrative"
  amount: "Amount"
  balance: "Balance"       # optional
```
4. Run it

```bash
streamlit run app.py
Open http://localhost:8501. Done.
```
## Project Stucture 

```
finance-agent/
├── data/
│   ├── fake_transactions.csv
│   ├── transactions.db
│   └── logs/
├── config/
│   └── config.yaml
├── src/
│   ├── __init__.py
│   ├── config.py           # Config loading
│   ├── logger.py           # Logging setup
│   ├── ingest.py           # CSV loading + auto-detect
│   ├── validate.py         # Data validation
│   ├── categorise.py       # Rules + LLM + ML
│   ├── merchant.py         # Merchant normalization
│   ├── analytics.py        # Summaries, trends
│   ├── anomaly.py          # Multiple anomaly methods
│   ├── forecast.py         # Forecasting
│   ├── savings.py          # Savings goals
│   ├── budget.py           # Budget tracking
│   ├── recurring.py        # Recurring transactions
│   ├── qa.py               # NL Q&A
│   ├── storage.py          # SQLite
│   └── privacy.py          # Network monitor
├── tests/
│   ├── test_ingest.py
│   ├── test_categorise.py
│   ├── test_analytics.py
│   └── test_qa.py
├── app.py                  # Streamlit main
├── pages/
│   ├── 1_Dashboard.py
│   ├── 2_Transactions.py
│   ├── 3_Insights.py
│   ├── 4_Q&A.py
│   └── 5_Settings.py
├── cli.py                  # CLI interface
├── make_fake_data.py
├── check_rules.py
├── test_analytics.py
├── check_qa.py
├── check_all.py
├── requirements.txt
├── privacy.md
├── README.md
├── EVIDENCE.md
└── pyproject.toml
```

---

## What I got stuck on (and how I fixed it)

1. My rules only covered 60% of rows. I added more merchant patterns and a case-insensitive regex join, and got to 91%. The lesson: rules are boring but they work.

2. The LLM categoriser was slow. I made it batch the unclear rows into one prompt instead of one call per transaction.

3. Streamlit re-ran the whole script on every click. @st.cache_data saved my life here — cache the CSV load and the analysis results.

---

## Definition of Done (self-assessment)

☑ Categorises ≥90% of the sample transactions correctly
☑ Answers 5 sample questions correctly
☑ Runs fully offline/local (verified by disabling Wi-Fi after setup)
☑ Privacy guarantee documented (this README)
☑ Charts render for category breakdown and spend-over-time

---


# Learning Notes: the functions and concepts behind every step

Now the teaching part. I'll walk through each requirement and explain the actual pandas / SQLite / Ollama / Streamlit functions you need,
with small runnable snippets.

---

## 1. Importing a CSV with a configurable column mapping

**Core functions:** `pd.read_csv`, `df.rename`, `df.pipe`

The problem: every bank names columns differently. One says `"Transaction Date"`, another says `"Date"`. You want the user to tell the app the mapping, not hard-code it.

```python
import pandas as pd
import yaml

def load_transactions(csv_path: str, config_path: str = "config.yaml") -> pd.DataFrame:
    with open(config_path) as f:
        cfg = yaml.safe_load(f)

    mapping = cfg["column_mapping"]
    df = pd.read_csv(csv_path)

    # Rename only the columns that exist in the mapping
    rename_dict = {src: dst for dst, src in mapping.items() if src in df.columns}
    df = df.rename(columns=rename_dict)

    # Ensure required columns exist
    for required in ["date", "description", "amount"]:
        if required not in df.columns:
            raise ValueError(f"Missing required column after mapping: {required}")

    # Parse date and coerce amount to numeric
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

    # Drop rows that couldn't be parsed
    df = df.dropna(subset=["date", "amount"])

    return df
```
