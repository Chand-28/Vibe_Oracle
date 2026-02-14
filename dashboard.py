import streamlit as st
import pandas as pd
import plotly.express as px
from sentiment_engine import analyze_vibe

# --- PAGE CONFIG ---
st.set_page_config(page_title="Vibe Oracle", page_icon="🔮", layout="wide")

# --- IMPROVED CUSTOM CSS (Dark Theme + Modern White Cards) ---
st.markdown("""
    <style>
    /* 1. Main Background */
    .stApp {
        background-color: #0e1117;
    }
    
    /* 2. Metric Card Styling (White with Shadow & Border) */
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        padding: 20px 25px;
        border-radius: 15px;
        box-shadow: 0 8px 16px rgba(0,0,0,0.3);
        border-left: 8px solid #1f618d;
        transition: transform 0.3s ease;
        margin-bottom: 10px;
    }
    
    div[data-testid="stMetric"]:hover {
        transform: translateY(-5px);
    }

    /* 3. Text Styling inside Cards */
    [data-testid="stMetricLabel"] { 
        color: #566573 !important; 
        font-weight: 700 !important;
        font-size: 1rem !important;
    }
    [data-testid="stMetricValue"] { 
        color: #1a5276 !important; 
        font-size: 2.8rem !important; 
        font-weight: 900 !important;
    }
    
    /* 4. Section Headers */
    .section-header {
        color: #a2d9ce;
        font-size: 1.2rem;
        font-weight: bold;
        letter-spacing: 1px;
        margin: 25px 0 15px 0;
        text-transform: uppercase;
        border-left: 4px solid #a2d9ce;
        padding-left: 10px;
    }

    /* 5. Typography and Sidebar */
    h1 { color: #ffffff !important; font-weight: 800; text-align: center; }
    h3 { color: #94a3b8 !important; text-align: center; margin-bottom: 30px; }
    .stSidebar { background-color: #161b22; }
    </style>
    """, unsafe_allow_html=True)

# --- SIDEBAR: VISION & TASKS ---
with st.sidebar:
    st.title("🔮 Oracle Specs")
    st.info("**The Vibe**\n\nMarkets move on narratives. Convert real‑time social discussion into a reliable, quantitative signal.")
    with st.expander("The Vision", expanded=False):
        st.write("Smart contracts lack direct access to public sentiment. This Oracle bridges that gap.")
    st.divider()
    st.markdown("### 🛠️ Core Tasks")
    st.caption("1. Content Ingestion (X/Discord)")
    st.caption("2. NLP Sentiment AI Compute")
    st.caption("3. On-Chain Data Push")
    st.caption("4. Automated Trade Triggers")

# --- MAIN HEADER ---
st.title("The Tokenized Sentiment Oracle")
st.markdown("### DeFi / NLP / Market Intelligence")

# --- DATA LOADING ---
@st.cache_data
def load_historical_data():
    try:
        df = pd.read_csv('bitcoin_sentiments_21_24.csv')
        if 'Date' in df.columns:
            df['Date'] = pd.to_datetime(df['Date'])
        else:
            # Fallback if Date is missing to enable trend charts
            df['Date'] = pd.date_range(start='2021-01-01', periods=len(df), freq='D')
        return df.sort_values('Date')
    except FileNotFoundError:
        return pd.DataFrame(columns=['Short Description', 'Accurate Sentiments', 'Date'])

data = load_historical_data()

# --- ROW 1: KEY METRICS ---
st.markdown("<div class='section-header'>Market At A Glance</div>", unsafe_allow_html=True)
col1, col2, col3 = st.columns(3)

if not data.empty:
    avg_score = int(data['Accurate Sentiments'].mean())
    vibe_status = "BULLISH 🚀" if avg_score > 60 else "BEARISH 📉" if avg_score < 40 else "NEUTRAL ⚖️"
    total_events = len(data)
else:
    avg_score, vibe_status, total_events = 0, "NO DATA", 0

with col1:
    st.metric(label="Global Vibe Score", value=f"{avg_score}/100", delta="Signal: Active")
with col2:
    st.metric(label="Market Narrative", value=vibe_status)
with col3:
    st.metric(label="Analyzed Events", value=total_events)

# --- ROW 2: ANALYTICS ---
st.write("")
c1, c2 = st.columns([1, 1])

with c1:
    st.markdown("<div class='section-header'>Sentiment Breakdown</div>", unsafe_allow_html=True)
    if not data.empty:
        fig_donut = px.pie(data, names='Accurate Sentiments', hole=0.6, 
                          color_discrete_sequence=px.colors.sequential.Tealgrn)
        fig_donut.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', 
                               font_color="white", showlegend=False, margin=dict(t=0, b=0, l=0, r=0))
        st.plotly_chart(fig_donut, use_container_width=True)

with c2:
    st.markdown("<div class='section-header'>Signal Frequency</div>", unsafe_allow_html=True)
    if not data.empty:
        fig_hist = px.histogram(data, x='Accurate Sentiments', nbins=15, 
                               color_discrete_sequence=['#a2d9ce'])
        fig_hist.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', 
                              font_color="white", margin=dict(t=20, b=0, l=0, r=0))
        st.plotly_chart(fig_hist, use_container_width=True)

# --- ROW 3: HISTORICAL TREND (SMOOTHED) ---
st.markdown("<div class='section-header'>Historical Narrative Trend</div>", unsafe_allow_html=True)
if not data.empty:
    # Calculate 7-day rolling average for smoothing
    data['Smooth Score'] = data['Accurate Sentiments'].rolling(window=7).mean()

    fig_line = px.line(data, x='Date', y=['Accurate Sentiments', 'Smooth Score'],
                       color_discrete_map={
                           "Accurate Sentiments": "rgba(31, 97, 141, 0.3)", # Faded Raw Data
                           "Smooth Score": "#A2D9CE" # Bright Highlighted Trend
                       })

    # Add Range Selectors
    fig_line.update_xaxes(
        rangeselector=dict(
            buttons=list([
                dict(count=1, label="1m", step="month", stepmode="backward"),
                dict(count=6, label="6m", step="month", stepmode="backward"),
                dict(count=1, label="YTD", step="year", stepmode="todate"),
                dict(step="all")
            ]),
            bgcolor="#1A5276", activecolor="#A2D9CE"
        ),
        type="date"
    )

    fig_line.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', 
                          font_color="white", hovermode="x unified",
                          legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
    st.plotly_chart(fig_line, use_container_width=True)

# --- ROW 4: INTERACTIVE SIMULATOR ---
st.write("")
st.markdown("<div class='section-header'>Oracle Live Simulator</div>", unsafe_allow_html=True)
user_input = st.text_input("Enter a headline to generate an on-chain signal:", 
                          placeholder="e.g., Bitcoin breaks $100k as adoption spreads...")

if user_input:
    sim_score = analyze_vibe([user_input])
    st.code(f"BROADCASTING TO BLOCKCHAIN... SCORE: {sim_score} | STATUS: SUCCESS", language="bash")
    if sim_score > 60: st.success(f"BULLISH SIGNAL GENERATED: {sim_score}")
    elif sim_score < 40: st.error(f"BEARISH SIGNAL GENERATED: {sim_score}")
    else: st.warning(f"NEUTRAL SIGNAL GENERATED: {sim_score}")

# --- DATA EXPLORER ---
st.write("")
with st.expander("🔍 View Raw Oracle Ingestion Logs"):
    st.dataframe(data, use_container_width=True)