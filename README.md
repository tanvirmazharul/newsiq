# 🧠 NewsIQ — Real-Time News Sentiment & Market Signal Analyzer

> Pull live headlines from any topic, run NLP sentiment analysis, and read the market mood — all in a sleek real-time dashboard.

[![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-red?logo=streamlit)](https://streamlit.io)
[![Plotly](https://img.shields.io/badge/Plotly-5.18+-purple?logo=plotly)](https://plotly.com)
[![NewsAPI](https://img.shields.io/badge/NewsAPI-Live_Data-green)](https://newsapi.org)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

---

## 🎯 What It Does

Enter any topic — stocks, crypto, AI, energy, macro — and NewsIQ:

- Fetches **live headlines** from 80,000+ news sources via NewsAPI
- Runs **NLP sentiment analysis** with negation & intensifier handling
- Delivers a **BULLISH / BEARISH / NEUTRAL market signal**
- Shows sentiment timeline, source breakdowns, and keyword heatmap
- Lets you **export results as CSV** for further analysis

---

## 🧠 NLP Architecture

| Component | Detail |
|-----------|--------|
| Approach | Lexicon-based NLP (no model downloads, runs instantly) |
| Lexicon | Custom 60+ positive / 60+ negative financial/news terms |
| Negation Handling | 3-token look-back window (e.g. "not rising" → Negative) |
| Intensifiers | 11 amplifier tokens boost signal strength by 1.5× |
| Signal Logic | Weighted scoring → Positive / Negative / Neutral label |
| Market Signal | Ensemble of article distribution + average score |

### Feature Highlights

- `negation window` — "didn't surge" correctly scores negative
- `intensifier amplification` — "dramatically crashed" scores harder
- `rolling average` — 5-article moving average on the timeline chart
- `source sentiment scoring` — per-source average score with article count

---

## 📊 Dashboard Panels

| Panel | What it shows |
|-------|---------------|
| **Market Signal** | BULLISH / BEARISH / NEUTRAL badge + description |
| **Metric Tiles** | Article count, % positive, % negative, avg score |
| **Donut Chart** | Sentiment distribution at a glance |
| **Timeline** | Score scatter + 5-article rolling average over time |
| **Source Chart** | Top 8 sources by volume, color-coded by avg sentiment |
| **Keywords** | Most frequent meaningful terms, hot-word highlighting |
| **Headlines** | Full sortable list with score bars + direct source links |
| **CSV Export** | Download all results with scores for your own analysis |

---

## 🚀 Run Locally

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/newsiq.git
cd newsiq
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Get a free NewsAPI key

Sign up at [newsapi.org/register](https://newsapi.org/register) — it's free, no credit card, 500 requests/day.

### 4. Launch

```bash
streamlit run app.py
```

Opens at `http://localhost:8501` — paste your API key in the sidebar and go.

---

## 🖥️ App Preview

**Sidebar controls:**
- Paste your NewsAPI key (stored only in your session)
- Choose a preset topic or enter a custom query
- Set how many days back to search (1–7)
- Set max articles to fetch (10–60)
- Filter by sentiment type

**Main dashboard:**
- Signal badge and metrics update instantly
- All charts are interactive (hover, zoom, click legend)
- Headlines sorted by date, most positive, or most negative

---

## 📁 Project Structure

```
newsiq/
├── app.py              # Full Streamlit application (~400 lines)
├── requirements.txt    # 4 dependencies only
├── .gitignore
└── README.md
```

---

## 🛣️ Potential Extensions

- Swap lexicon NLP for a transformer model (e.g. `finbert` — finance-specific BERT)
- Add Reddit/Twitter data sources via their APIs
- Track sentiment over weeks and alert on sudden swings
- Build a backtesting module — does sentiment predict next-day price moves?
- Deploy to Streamlit Cloud (one click, free hosting)
- Add SHAP explanations — show exactly which words drove each score

---

## ☁️ Deploy Free on Streamlit Cloud

1. Push to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect GitHub → select this repo → `app.py`
4. Click **Deploy** — live public URL in 60 seconds

> Note: users enter their own API key in the app — no secrets needed in deployment.

---

## 🧑‍💻 Author

**Tanvir Mazharul** — Software Developer & ML Enthusiast  
📍 Lappeenranta, Finland  
🔗 [tanvirmazharul.com](https://www.tanvirmazharul.com)  
📧 tanvirmazharul04@gmail.com

---

## 📄 License

MIT License — free to use, modify, and distribute.
