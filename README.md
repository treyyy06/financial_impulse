# 💸 Financial Impulse Behaviour Detector

A Streamlit-based interactive dashboard that detects impulsive and emotional spending patterns in young adults using behavioural analytics.

---

## 🚀 Features

- **Impulse Risk Score (0–100)**: A dynamic score calculated from your most recent spending behaviour, weighted by late-night activity, non-essential spending ratios, and transaction frequency spikes.
- **Spending Behaviour Profile**: Automatically assigns one of four profiles:
  - 🔴 **Emotional Spender** — High late-night, non-essential purchases
  - 🟠 **Weekend Spurger** — Concentrated spend on weekends
  - 🟡 **Impulsive Shopper** — Frequent transaction spikes
  - 🟢 **Disciplined Saver** — Low non-essential spend ratio
- **Personalized Nudges**: Actionable, empathetic alerts based on your detected patterns (e.g. *"Try a 24-hour cart abandonment rule!"*).
- **Interactive Risk Trend Chart**: A time-series chart showing how your Impulse Risk Score evolves over time, with colour-coded risk zones.
- **Manual Transaction Entry**: Add new transactions via the sidebar — the dashboard recalculates and updates all metrics instantly.
- **User Creation**: Create new user profiles and start tracking their spending from scratch.

---

## 📁 Project Structure

```
financial_impulse/
├── app.py                      # Main Streamlit dashboard
├── analytics.py                # Feature engineering, risk scoring, trend calculation
├── data_generator.py           # Synthetic transaction data generator
├── synthetic_transactions.csv  # Generated transaction data (auto-created)
├── requirements.txt            # Python dependencies
└── README.md
```

---

## 🛠️ Setup & Installation

**Prerequisites**: Python 3.10+

```bash
# 1. Clone the repository
git clone https://github.com/treyyy06/financial_impulse.git
cd financial_impulse

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate synthetic data
python data_generator.py

# 4. Launch the dashboard
streamlit run app.py
```

Open your browser to `http://localhost:8501`.

---

## 📊 How the Risk Score Works

The Impulse Risk Score is computed from the user's **last 30 transactions** using a weighted formula:

| Feature | Weight |
|---|---|
| Late-night spending ratio (10pm–3am) | 30% |
| Non-essential spending ratio | 40% |
| Frequency spike score | 20% |
| Weekend spending ratio | 10% |

A score of **0–39** is Low Risk 🟢, **40–69** is Medium Risk 🟡, and **70–100** is High Risk 🔴.

---

## 🧪 Input Features Used

| Feature | Description |
|---|---|
| Transaction timestamps | Detects time-of-day and day-of-week patterns |
| Merchant categories | Classifies essential vs non-essential spend |
| Rolling frequency (48h) | Identifies spending spikes |
| End-of-month flag | Detects month-end splurge patterns |
| Behavioural clustering | Groups users into risk profiles |

---

## 📦 Dependencies

```
streamlit
pandas
numpy
plotly
```
