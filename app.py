import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import time
import re
from collections import Counter

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="NewsIQ · Market Sentiment Analyzer",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

  html, body, [class*="css"] {
    font-family: 'Space Grotesk', sans-serif;
  }

  .stApp { background: #0a0e1a; color: #e8eaf0; }

  /* Sidebar */
  section[data-testid="stSidebar"] {
    background: #0d1220 !important;
    border-right: 1px solid #1e2a40;
  }

  /* Cards */
  .iq-card {
    background: #111827;
    border: 1px solid #1e2a40;
    border-radius: 12px;
    padding: 20px 24px;
    margin-bottom: 16px;
  }
  .iq-card-accent {
    border-left: 3px solid #00d4ff;
  }

  /* Metric tiles */
  .metric-tile {
    background: #111827;
    border: 1px solid #1e2a40;
    border-radius: 10px;
    padding: 18px 20px;
    text-align: center;
  }
  .metric-tile .val {
    font-family: 'JetBrains Mono', monospace;
    font-size: 2rem;
    font-weight: 600;
    line-height: 1;
    margin-bottom: 6px;
  }
  .metric-tile .lbl {
    font-size: 0.72rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #6b7280;
  }
  .positive { color: #22d3a5; }
  .negative { color: #f87171; }
  .neutral  { color: #94a3b8; }

  /* Signal badge */
  .signal-badge {
    display: inline-block;
    padding: 6px 18px;
    border-radius: 20px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.85rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    margin-bottom: 8px;
  }
  .badge-bull  { background: #052e1c; color: #22d3a5; border: 1px solid #22d3a5; }
  .badge-bear  { background: #2d0a0a; color: #f87171; border: 1px solid #f87171; }
  .badge-neut  { background: #1a1f2e; color: #94a3b8; border: 1px solid #94a3b8; }

  /* Headline rows */
  .headline-row {
    padding: 10px 0;
    border-bottom: 1px solid #1a2236;
    display: flex;
    align-items: flex-start;
    gap: 12px;
  }
  .headline-row:last-child { border-bottom: none; }
  .sent-dot {
    width: 8px; height: 8px;
    border-radius: 50%;
    margin-top: 6px;
    flex-shrink: 0;
  }
  .dot-pos { background: #22d3a5; }
  .dot-neg { background: #f87171; }
  .dot-neu { background: #475569; }
  .headline-text { font-size: 0.88rem; color: #cbd5e1; line-height: 1.45; }
  .headline-meta { font-size: 0.72rem; color: #475569; margin-top: 2px;
                   font-family: 'JetBrains Mono', monospace; }

  /* Score bar */
  .score-bar-bg {
    background: #1e2a40;
    border-radius: 4px;
    height: 6px;
    width: 100%;
    overflow: hidden;
    margin-top: 6px;
  }
  .score-bar-fill {
    height: 6px;
    border-radius: 4px;
  }

  /* Divider */
  hr { border-color: #1e2a40 !important; }

  /* Button */
  .stButton>button {
    background: linear-gradient(135deg, #0ea5e9, #00d4ff);
    color: #0a0e1a;
    font-weight: 700;
    font-family: 'Space Grotesk', sans-serif;
    border: none;
    border-radius: 8px;
    padding: 10px 28px;
    font-size: 0.9rem;
    letter-spacing: 0.04em;
    width: 100%;
    transition: opacity 0.2s;
  }
  .stButton>button:hover { opacity: 0.85; }

  /* Section headings */
  .section-eyebrow {
    font-size: 0.68rem;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #00d4ff;
    margin-bottom: 8px;
    font-weight: 600;
  }
  .section-title {
    font-size: 1.25rem;
    font-weight: 700;
    color: #e8eaf0;
    margin-bottom: 18px;
  }

  /* Keyword chip */
  .kw-chip {
    display: inline-block;
    background: #1a2236;
    border: 1px solid #1e2a40;
    border-radius: 20px;
    padding: 3px 12px;
    font-size: 0.75rem;
    color: #94a3b8;
    margin: 3px 3px 3px 0;
    font-family: 'JetBrains Mono', monospace;
  }
  .kw-chip-hot {
    background: #0d1f33;
    border-color: #0ea5e9;
    color: #7dd3fc;
  }

  /* Streamlit overrides */
  .stSelectbox label, .stTextInput label, .stSlider label {
    color: #94a3b8 !important;
    font-size: 0.8rem !important;
    letter-spacing: 0.06em;
    text-transform: uppercase;
  }
  [data-baseweb="select"] > div {
    background: #111827 !important;
    border-color: #1e2a40 !important;
    color: #e8eaf0 !important;
  }
  .stTextInput input {
    background: #111827 !important;
    border-color: #1e2a40 !important;
    color: #e8eaf0 !important;
  }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  SENTIMENT ENGINE  (lexicon-based, no extra model downloads needed)
# ══════════════════════════════════════════════════════════════════════════════

POSITIVE_WORDS = {
    "surge", "surges", "surged", "soar", "soars", "soared", "rally", "rallies",
    "gain", "gains", "gained", "rise", "rises", "rose", "jump", "jumps", "jumped",
    "boom", "booms", "boomed", "record", "profit", "profits", "growth", "growing",
    "grew", "grow", "strong", "stronger", "strongest", "beat", "beats", "beat",
    "exceed", "exceeds", "exceeded", "upgrade", "upgrades", "upgraded", "bullish",
    "optimistic", "opportunity", "opportunities", "positive", "recover", "recovery",
    "recovers", "recovered", "outperform", "outperforms", "robust", "resilient",
    "breakthrough", "innovation", "innovate", "expand", "expands", "expansion",
    "revenue", "increase", "increases", "increased", "higher", "high", "up",
    "winning", "win", "wins", "won", "success", "successful", "approve", "approved",
    "deal", "deals", "partnership", "launch", "launches", "launched", "invest",
    "investment", "investor", "acquire", "acquisition", "dividend", "dividends",
    "accelerate", "accelerating", "momentum", "confidence", "confident",
}

NEGATIVE_WORDS = {
    "crash", "crashes", "crashed", "plunge", "plunges", "plunged", "fall", "falls",
    "fell", "fallen", "drop", "drops", "dropped", "decline", "declines", "declined",
    "loss", "losses", "lose", "loses", "lost", "recession", "recessions", "crisis",
    "crises", "fear", "fears", "feared", "risk", "risks", "risky", "concern",
    "concerns", "concerning", "worried", "worry", "worries", "weak", "weaker",
    "weakest", "slow", "slows", "slowed", "slowdown", "miss", "misses", "missed",
    "downgrade", "downgrades", "downgraded", "bearish", "pessimistic", "negative",
    "threat", "threats", "threaten", "warning", "warns", "warned", "caution",
    "cautious", "volatile", "volatility", "uncertainty", "uncertain", "default",
    "bankrupt", "bankruptcy", "debt", "layoff", "layoffs", "cut", "cuts",
    "cutting", "investigation", "fraud", "lawsuit", "sanction", "sanctions",
    "tariff", "tariffs", "inflation", "inflationary", "deficit", "collapse",
    "collapses", "collapsed", "turmoil", "trouble", "troubles", "troubled",
    "disappoint", "disappoints", "disappointed", "disappointing", "pressure",
    "pressures", "struggle", "struggles", "struggling", "tension", "tensions",
}

INTENSIFIERS = {"very", "extremely", "highly", "severely", "significantly", "sharply",
                "dramatically", "substantially", "considerably", "notably", "record"}

NEGATORS = {"not", "no", "never", "neither", "nor", "without", "barely", "hardly",
            "scarcely", "doesn't", "don't", "didn't", "won't", "isn't", "aren't",
            "wasn't", "weren't", "cannot", "can't", "couldn't", "shouldn't"}


def analyze_sentiment(text: str) -> dict:
    """Lexicon-based sentiment analysis with negation & intensifier handling."""
    words = re.findall(r"\b\w+\b", text.lower())
    pos_score = 0.0
    neg_score = 0.0
    window = 3  # look-back window for negators/intensifiers

    for i, word in enumerate(words):
        if word in POSITIVE_WORDS or word in NEGATIVE_WORDS:
            context = words[max(0, i - window): i]
            negated = any(w in NEGATORS for w in context)
            amplified = 1.5 if any(w in INTENSIFIERS for w in context) else 1.0

            if word in POSITIVE_WORDS:
                if negated:
                    neg_score += 0.5 * amplified
                else:
                    pos_score += 1.0 * amplified
            else:
                if negated:
                    pos_score += 0.5 * amplified
                else:
                    neg_score += 1.0 * amplified

    total = pos_score + neg_score
    if total == 0:
        label, score = "Neutral", 0.0
    else:
        net = (pos_score - neg_score) / total
        if net > 0.15:
            label, score = "Positive", net
        elif net < -0.15:
            label, score = "Negative", net
        else:
            label, score = "Neutral", net

    return {
        "label": label,
        "score": round(score, 4),
        "pos_score": round(pos_score, 2),
        "neg_score": round(neg_score, 2),
        "confidence": round(min(abs(score) * 2, 1.0), 3),
    }


def extract_keywords(texts: list[str], top_n: int = 20) -> list[tuple]:
    """Extract most frequent meaningful keywords from headlines."""
    STOPWORDS = {
        "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
        "of", "with", "by", "from", "as", "is", "was", "are", "were", "be",
        "been", "being", "have", "has", "had", "do", "does", "did", "will",
        "would", "could", "should", "may", "might", "shall", "can", "its",
        "it", "this", "that", "these", "those", "i", "we", "you", "he", "she",
        "they", "their", "our", "your", "his", "her", "its", "new", "after",
        "over", "into", "up", "out", "about", "more", "says", "said", "amid",
        "despite", "amid", "report", "reports", "reported", "s", "us", "2024",
        "2025", "2026", "year", "month", "week", "day", "first", "second",
        "third", "one", "two", "three", "million", "billion", "percent", "per",
    }
    words = []
    for text in texts:
        tokens = re.findall(r"\b[a-zA-Z]{4,}\b", text.lower())
        words.extend([t for t in tokens if t not in STOPWORDS])
    return Counter(words).most_common(top_n)


def market_signal(df: pd.DataFrame) -> dict:
    """Derive an overall market signal from sentiment distribution."""
    counts = df["sentiment"].value_counts()
    pos = counts.get("Positive", 0)
    neg = counts.get("Negative", 0)
    neu = counts.get("Neutral", 0)
    total = len(df)

    bull_pct = pos / total * 100
    bear_pct = neg / total * 100
    avg_score = df["score"].mean()

    if bull_pct >= 50:
        signal, cls = "BULLISH", "badge-bull"
        desc = "Majority of headlines carry positive sentiment — market mood favours upside."
    elif bear_pct >= 50:
        signal, cls = "BEARISH", "badge-bear"
        desc = "Majority of headlines carry negative sentiment — caution signals present."
    elif bull_pct > bear_pct:
        signal, cls = "CAUTIOUSLY BULLISH", "badge-bull"
        desc = "Slight positive lean but significant uncertainty remains."
    elif bear_pct > bull_pct:
        signal, cls = "CAUTIOUSLY BEARISH", "badge-bear"
        desc = "Slight negative lean with mixed signals across sources."
    else:
        signal, cls = "NEUTRAL", "badge-neut"
        desc = "Sentiment is evenly balanced — no clear directional bias."

    return {
        "signal": signal, "badge_cls": cls, "desc": desc,
        "bull_pct": round(bull_pct, 1), "bear_pct": round(bear_pct, 1),
        "neu_pct": round(neu / total * 100, 1),
        "avg_score": round(avg_score, 4), "total": total,
    }


# ══════════════════════════════════════════════════════════════════════════════
#  NEWS API  (NewsAPI.org — free tier)
# ══════════════════════════════════════════════════════════════════════════════

def fetch_news(query: str, api_key: str, days_back: int = 3, max_articles: int = 40) -> list[dict]:
    from_date = (datetime.utcnow() - timedelta(days=days_back)).strftime("%Y-%m-%d")
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": query,
        "from": from_date,
        "sortBy": "publishedAt",
        "language": "en",
        "pageSize": min(max_articles, 100),
        "apiKey": api_key,
    }
    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if data.get("status") != "ok":
            st.error(f"API error: {data.get('message', 'Unknown error')}")
            return []
        return data.get("articles", [])
    except requests.exceptions.ConnectionError:
        st.error("Connection error — check your internet connection.")
        return []
    except requests.exceptions.Timeout:
        st.error("Request timed out — try again.")
        return []
    except requests.exceptions.HTTPError as e:
        if resp.status_code == 401:
            st.error("Invalid API key. Get a free key at newsapi.org")
        else:
            st.error(f"HTTP error: {e}")
        return []


def build_dataframe(articles: list[dict]) -> pd.DataFrame:
    rows = []
    for a in articles:
        title = (a.get("title") or "").strip()
        desc  = (a.get("description") or "").strip()
        if not title or title == "[Removed]":
            continue
        text = f"{title}. {desc}"
        sent = analyze_sentiment(text)
        rows.append({
            "title":       title,
            "source":      a.get("source", {}).get("name", "Unknown"),
            "published_at": a.get("publishedAt", ""),
            "url":         a.get("url", ""),
            "sentiment":   sent["label"],
            "score":       sent["score"],
            "pos_score":   sent["pos_score"],
            "neg_score":   sent["neg_score"],
            "confidence":  sent["confidence"],
        })
    return pd.DataFrame(rows)


# ══════════════════════════════════════════════════════════════════════════════
#  UI HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def color_for(label: str) -> str:
    return {"Positive": "#22d3a5", "Negative": "#f87171"}.get(label, "#475569")

def dot_cls(label: str) -> str:
    return {"Positive": "dot-pos", "Negative": "dot-neg"}.get(label, "dot-neu")

def fmt_time(iso: str) -> str:
    try:
        dt = datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ")
        return dt.strftime("%d %b · %H:%M UTC")
    except Exception:
        return iso


def render_headline(row):
    bar_color = color_for(row["sentiment"])
    fill_pct  = int((abs(row["score"]) + 0.5) * 50)   # map [-1,1] → [0,100] approx
    fill_pct  = max(10, min(fill_pct, 100))
    st.markdown(f"""
    <div class="headline-row">
      <div class="sent-dot {dot_cls(row['sentiment'])}"></div>
      <div style="flex:1">
        <div class="headline-text">
          <a href="{row['url']}" target="_blank"
             style="color:#cbd5e1;text-decoration:none;">{row['title']}</a>
        </div>
        <div class="headline-meta">{row['source']} &nbsp;·&nbsp; {fmt_time(row['published_at'])}
          &nbsp;·&nbsp; <span style="color:{bar_color}">{row['sentiment']}</span>
          &nbsp;·&nbsp; score {row['score']:+.3f}
        </div>
        <div class="score-bar-bg">
          <div class="score-bar-fill"
               style="width:{fill_pct}%;background:{bar_color};"></div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  CHARTS
# ══════════════════════════════════════════════════════════════════════════════

CHART_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Space Grotesk", color="#94a3b8", size=12),
    margin=dict(l=10, r=10, t=30, b=10),
)

def chart_donut(sig: dict) -> go.Figure:
    labels = ["Positive", "Negative", "Neutral"]
    values = [sig["bull_pct"], sig["bear_pct"], sig["neu_pct"]]
    colors = ["#22d3a5", "#f87171", "#334155"]
    fig = go.Figure(go.Pie(
        labels=labels, values=values, hole=0.68,
        marker=dict(colors=colors, line=dict(color="#0a0e1a", width=2)),
        textinfo="percent", textfont=dict(size=11, color="#e8eaf0"),
        showlegend=True,
    ))
    fig.update_layout(
        **CHART_LAYOUT,
        legend=dict(orientation="h", x=0.5, xanchor="center", y=-0.05,
                    font=dict(size=11)),
        height=240,
    )
    fig.add_annotation(
        text=f"<b>{sig['bull_pct']:.0f}%</b><br><span style='font-size:10px'>Positive</span>",
        x=0.5, y=0.5, showarrow=False,
        font=dict(size=14, color="#22d3a5"),
    )
    return fig


def chart_timeline(df: pd.DataFrame) -> go.Figure:
    df2 = df.copy()
    df2["published_at"] = pd.to_datetime(df2["published_at"], errors="coerce")
    df2 = df2.dropna(subset=["published_at"]).sort_values("published_at")
    df2["rolling"] = df2["score"].rolling(5, min_periods=1).mean()

    fig = go.Figure()
    # Scatter dots
    for lbl, col in [("Positive","#22d3a5"),("Negative","#f87171"),("Neutral","#475569")]:
        sub = df2[df2["sentiment"] == lbl]
        fig.add_trace(go.Scatter(
            x=sub["published_at"], y=sub["score"],
            mode="markers", name=lbl,
            marker=dict(color=col, size=7, opacity=0.7),
        ))
    # Rolling average line
    fig.add_trace(go.Scatter(
        x=df2["published_at"], y=df2["rolling"],
        mode="lines", name="5-article MA",
        line=dict(color="#0ea5e9", width=2, dash="dot"),
    ))
    fig.add_hline(y=0, line_dash="dash", line_color="#1e2a40", line_width=1)
    fig.update_layout(
        **CHART_LAYOUT,
        height=280,
        xaxis=dict(gridcolor="#1a2236", showgrid=True),
        yaxis=dict(gridcolor="#1a2236", showgrid=True, title="Sentiment Score",
                   range=[-1.1, 1.1]),
        legend=dict(orientation="h", x=0, y=-0.2, font=dict(size=10)),
    )
    return fig


def chart_sources(df: pd.DataFrame) -> go.Figure:
    top = (df.groupby("source")["score"].agg(["mean","count"])
             .sort_values("count", ascending=False).head(8).reset_index())
    colors = ["#22d3a5" if v >= 0 else "#f87171" for v in top["mean"]]
    fig = go.Figure(go.Bar(
        x=top["count"], y=top["source"],
        orientation="h",
        marker=dict(color=colors, line=dict(width=0)),
        text=[f"{m:+.2f}" for m in top["mean"]],
        textposition="outside",
        textfont=dict(size=10, color="#94a3b8"),
    ))
    fig.update_layout(
        **CHART_LAYOUT,
        height=260,
        xaxis=dict(gridcolor="#1a2236", title="Article count"),
        yaxis=dict(tickfont=dict(size=11)),
    )
    return fig


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN APP
# ══════════════════════════════════════════════════════════════════════════════

# ── Logo / Header ─────────────────────────────────────────────────────────────
st.markdown("""
<div style="padding: 28px 0 8px 0;">
  <span style="font-family:'Space Grotesk',sans-serif;font-size:1.9rem;
               font-weight:700;color:#e8eaf0;letter-spacing:-0.02em;">
    🧠 News<span style="color:#00d4ff">IQ</span>
  </span>
  <span style="font-size:0.8rem;color:#475569;margin-left:14px;
               font-family:'JetBrains Mono',monospace;letter-spacing:0.06em;">
    REAL-TIME SENTIMENT ANALYZER
  </span>
</div>
<div style="font-size:0.85rem;color:#6b7280;margin-bottom:24px;">
  Pull live headlines · run NLP sentiment analysis · read the market mood
</div>
<hr style="margin-bottom:28px;">
""", unsafe_allow_html=True)


# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="font-size:1.05rem;font-weight:700;color:#e8eaf0;
                margin-bottom:6px;padding-top:8px;">Configuration</div>
    <div style="font-size:0.75rem;color:#475569;margin-bottom:20px;">
      Powered by NewsAPI.org
    </div>
    """, unsafe_allow_html=True)

    api_key = st.text_input(
        "NewsAPI Key",
        type="password",
        placeholder="Paste your free key…",
        help="Get a free key at newsapi.org/register"
    )

    st.markdown("""
    <div style="font-size:0.7rem;color:#374151;background:#0d1220;
                border:1px solid #1e2a40;border-radius:8px;padding:10px;margin:6px 0 16px 0;">
      🔑 Free at <b style="color:#0ea5e9">newsapi.org</b><br>
      500 requests/day · No credit card
    </div>
    """, unsafe_allow_html=True)

    PRESET_TOPICS = {
        "📈 Stock Market":   "stock market OR S&P 500 OR Wall Street",
        "💰 Cryptocurrency": "bitcoin OR ethereum OR crypto",
        "🤖 Artificial Intelligence": "artificial intelligence OR AI OR machine learning",
        "🏦 Federal Reserve": "Federal Reserve OR interest rates OR inflation",
        "⚡ Energy Markets":  "oil OR energy OR OPEC OR natural gas",
        "🌍 Global Economy":  "economy OR GDP OR recession OR trade",
        "Custom…":           "",
    }

    topic_choice = st.selectbox("Topic Preset", list(PRESET_TOPICS.keys()))
    if topic_choice == "Custom…":
        query = st.text_input("Custom Query", placeholder="e.g. Tesla earnings")
    else:
        query = PRESET_TOPICS[topic_choice]
        st.caption(f"Query: `{query}`")

    col1, col2 = st.columns(2)
    with col1:
        days_back = st.slider("Days back", 1, 7, 3)
    with col2:
        max_art = st.slider("Articles", 10, 60, 30)

    filter_sent = st.multiselect(
        "Filter sentiment",
        ["Positive", "Negative", "Neutral"],
        default=["Positive", "Negative", "Neutral"],
    )

    st.markdown("<br>", unsafe_allow_html=True)
    run = st.button("⚡  Analyze Now")

    st.markdown("""
    <hr>
    <div style="font-size:0.7rem;color:#374151;margin-top:12px;line-height:1.6;">
      <b style="color:#6b7280">How it works</b><br>
      1. Fetches live headlines via NewsAPI<br>
      2. Lexicon NLP with negation + intensifier handling<br>
      3. Ensemble scoring → market signal
    </div>
    """, unsafe_allow_html=True)


# ── Main content ───────────────────────────────────────────────────────────────
if not run:
    # Landing state
    st.markdown("""
    <div class="iq-card" style="text-align:center;padding:48px 32px;">
      <div style="font-size:3rem;margin-bottom:16px;">📡</div>
      <div style="font-size:1.2rem;font-weight:600;color:#e8eaf0;margin-bottom:10px;">
        Ready to read the market
      </div>
      <div style="font-size:0.88rem;color:#6b7280;max-width:420px;margin:0 auto 24px auto;line-height:1.6;">
        Enter your NewsAPI key and pick a topic in the sidebar,
        then hit <b style="color:#00d4ff">Analyze Now</b> to pull live headlines
        and see the real-time sentiment breakdown.
      </div>
      <div style="display:flex;justify-content:center;gap:24px;flex-wrap:wrap;margin-top:8px;">
        <div class="metric-tile" style="min-width:130px;">
          <div class="val" style="color:#00d4ff;font-size:1.4rem;">NLP</div>
          <div class="lbl">Sentiment Engine</div>
        </div>
        <div class="metric-tile" style="min-width:130px;">
          <div class="val" style="color:#00d4ff;font-size:1.4rem;">Live</div>
          <div class="lbl">Real-time Data</div>
        </div>
        <div class="metric-tile" style="min-width:130px;">
          <div class="val" style="color:#00d4ff;font-size:1.4rem;">Signal</div>
          <div class="lbl">Market Mood</div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

if not api_key:
    st.warning("⚠️ Paste your NewsAPI key in the sidebar to get started.")
    st.stop()

if not query:
    st.warning("⚠️ Enter a topic or select a preset in the sidebar.")
    st.stop()


# ── Fetch & Process ────────────────────────────────────────────────────────────
with st.spinner("Fetching headlines…"):
    articles = fetch_news(query, api_key, days_back=days_back, max_articles=max_art)

if not articles:
    st.error("No articles returned. Check your API key or try a different query.")
    st.stop()

with st.spinner("Running sentiment analysis…"):
    df = build_dataframe(articles)

if df.empty:
    st.error("No usable articles after filtering.")
    st.stop()

# Apply sentiment filter
df_filtered = df[df["sentiment"].isin(filter_sent)].copy()
sig = market_signal(df)    # signal always from full dataset
keywords = extract_keywords(df["title"].tolist() + df["title"].tolist())

fetched_at = datetime.utcnow().strftime("%d %b %Y · %H:%M UTC")


# ── Row 1: Signal + Metrics ────────────────────────────────────────────────────
st.markdown(f"""
<div class="section-eyebrow">Market Signal</div>
""", unsafe_allow_html=True)

c1, c2, c3, c4, c5 = st.columns([2.2, 1, 1, 1, 1])

with c1:
    st.markdown(f"""
    <div class="iq-card iq-card-accent">
      <span class="signal-badge {sig['badge_cls']}">{sig['signal']}</span>
      <div style="font-size:0.83rem;color:#6b7280;margin-top:6px;line-height:1.5;">
        {sig['desc']}
      </div>
      <div style="font-size:0.7rem;color:#374151;margin-top:10px;
                  font-family:'JetBrains Mono',monospace;">
        Fetched {fetched_at}
      </div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="metric-tile">
      <div class="val">{sig['total']}</div>
      <div class="lbl">Articles</div>
    </div>""", unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="metric-tile">
      <div class="val positive">{sig['bull_pct']}%</div>
      <div class="lbl">Positive</div>
    </div>""", unsafe_allow_html=True)

with c4:
    st.markdown(f"""
    <div class="metric-tile">
      <div class="val negative">{sig['bear_pct']}%</div>
      <div class="lbl">Negative</div>
    </div>""", unsafe_allow_html=True)

with c5:
    avg_col = "positive" if sig['avg_score'] > 0 else ("negative" if sig['avg_score'] < 0 else "neutral")
    st.markdown(f"""
    <div class="metric-tile">
      <div class="val {avg_col}">{sig['avg_score']:+.3f}</div>
      <div class="lbl">Avg Score</div>
    </div>""", unsafe_allow_html=True)


st.markdown("<br>", unsafe_allow_html=True)

# ── Row 2: Donut + Timeline ────────────────────────────────────────────────────
col_l, col_r = st.columns([1, 2.4])

with col_l:
    st.markdown('<div class="section-eyebrow">Distribution</div>', unsafe_allow_html=True)
    st.plotly_chart(chart_donut(sig), use_container_width=True, config={"displayModeBar": False})

with col_r:
    st.markdown('<div class="section-eyebrow">Sentiment Over Time</div>', unsafe_allow_html=True)
    st.plotly_chart(chart_timeline(df), use_container_width=True, config={"displayModeBar": False})


# ── Row 3: Sources + Keywords ──────────────────────────────────────────────────
col_a, col_b = st.columns([1.6, 1])

with col_a:
    st.markdown('<div class="section-eyebrow">Top Sources by Volume</div>', unsafe_allow_html=True)
    st.plotly_chart(chart_sources(df), use_container_width=True, config={"displayModeBar": False})

with col_b:
    st.markdown('<div class="section-eyebrow">Hot Keywords</div>', unsafe_allow_html=True)
    chips_html = ""
    for word, freq in keywords[:16]:
        hot = "kw-chip-hot" if freq >= 3 else ""
        chips_html += f'<span class="kw-chip {hot}">{word} <span style="color:#374151">{freq}</span></span>'
    st.markdown(f'<div class="iq-card" style="padding:16px 18px;">{chips_html}</div>',
                unsafe_allow_html=True)


# ── Headlines ──────────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown(f"""
<div class="section-eyebrow">Headlines</div>
<div class="section-title">
  {len(df_filtered)} articles
  <span style="font-size:0.8rem;font-weight:400;color:#475569;margin-left:8px;">
    · filtered: {', '.join(filter_sent)}
  </span>
</div>
""", unsafe_allow_html=True)

sort_col = st.selectbox("Sort by", ["published_at (newest)", "score (most positive)", "score (most negative)"],
                        label_visibility="collapsed")

if "newest" in sort_col:
    df_disp = df_filtered.sort_values("published_at", ascending=False)
elif "most positive" in sort_col:
    df_disp = df_filtered.sort_values("score", ascending=False)
else:
    df_disp = df_filtered.sort_values("score", ascending=True)

st.markdown('<div class="iq-card" style="padding:12px 20px;">', unsafe_allow_html=True)
for _, row in df_disp.iterrows():
    render_headline(row)
st.markdown('</div>', unsafe_allow_html=True)


# ── Download ───────────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
csv = df.to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇️  Export CSV",
    data=csv,
    file_name=f"newsiq_{query[:20].replace(' ','_')}_{datetime.utcnow().strftime('%Y%m%d_%H%M')}.csv",
    mime="text/csv",
)

st.markdown("""
<div style="text-align:center;font-size:0.72rem;color:#374151;
            font-family:'JetBrains Mono',monospace;margin-top:32px;padding-bottom:16px;">
  NewsIQ · Built with Python · scikit-style NLP · Streamlit · Plotly · NewsAPI
</div>
""", unsafe_allow_html=True)
