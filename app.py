import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="Quant Research Lab",
    page_icon="📈",
    layout="wide"
)

st.title("Quant Research Lab")
st.caption("Systematic Research | Trading Signals | Portfolio Analytics")

st.warning(
    "DEMO MODE: All signals, prices and performance figures "
    "are simulated and do not represent actual trading."
)

# Generate reproducible hypothetical data
rng = np.random.default_rng(42)

tickers = [
    "AAPL", "MSFT", "NVDA", "AMZN", "GOOG",
    "META", "TSLA", "AVGO", "AMD", "MU"
]

analysts = [
    "Quant Strategy",
    "YouTube Analyst 1",
    "YouTube Analyst 2",
    "Discord Analyst"
]

signals = []

for ticker in tickers:
    for analyst in analysts:
        direction = rng.choice(["LONG", "SHORT", "NEUTRAL"])
        entry = round(float(rng.uniform(100, 500)), 2)

        signals.append({
            "Ticker": ticker,
            "Analyst": analyst,
            "Direction": direction,
            "Entry": entry,
            "Position Size": "Demo",
            "Take Profit": round(entry * 1.05, 2),
            "Stop Loss": round(entry * 0.97, 2)
        })

df = pd.DataFrame(signals)

# Navigation
page = st.sidebar.radio(
    "Navigation",
    [
        "Research",
        "Trading Signals",
        "Consensus Engine",
        "Portfolio Performance",
        "Strategies"
    ]
)

if page == "Research":
    st.header("Market Research")
    st.dataframe(df, use_container_width=True)

elif page == "Trading Signals":
    st.header("Signal Registry")
    st.dataframe(df, use_container_width=True)

elif page == "Consensus Engine":
    st.header("Analyst Consensus")

    for ticker in tickers:
        subset = df[df["Ticker"] == ticker]
        counts = subset["Direction"].value_counts()

        st.write(f"**{ticker}**")
        st.write(counts)

elif page == "Portfolio Performance":
    st.header("Simulated Portfolio Performance")

    returns = rng.normal(0.0005, 0.01, 100)
    equity = 10000 * np.cumprod(1 + returns)

    chart = pd.DataFrame({
        "Portfolio Value": equity
    })

    st.line_chart(chart)

    st.metric("Starting Capital", "$10,000")
    st.metric("Current Value", f"${equity[-1]:,.2f}")

elif page == "Strategies":
    st.header("Python Trading Strategies")

    st.write("Momentum Strategy")
    st.write("Mean Reversion Strategy")
    st.write("Quantamental Strategy")
    st.write("News Sentiment Strategy")

    st.info("Strategy results will be connected in later stages.")
