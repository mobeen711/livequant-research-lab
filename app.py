import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Quant Research Lab",
    page_icon="📈",
    layout="wide"
)

st.title("Quant Research Lab")

st.caption(
    "Market Insights | Proprietary Trading Signals | Portfolio Analytics"
)

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

page = st.sidebar.radio(
    "Navigation",
    [
        "Market Insights",
        "Trading Signals",
        "Portfolio Performance"
    ]
)

# --------------------------------------------------
# TRADINGVIEW HEATMAP
# --------------------------------------------------

def tradingview_heatmap():

    heatmap_html = """
    <div class="tradingview-widget-container"
         style="height:680px;width:100%;">

        <div class="tradingview-widget-container__widget"
             style="height:100%;width:100%;">
        </div>

        <div class="tradingview-widget-copyright">
            <a href="https://www.tradingview.com/heatmap/stock/"
               rel="noopener nofollow"
               target="_blank">
                Stock Heatmap by TradingView
            </a>
        </div>

        <script
            type="text/javascript"
            src="https://s3.tradingview.com/external-embedding/embed-widget-stock-heatmap.js"
            async>
        {
            "dataSource": "SPX500",
            "blockSize": "market_cap_basic",
            "blockColor": "change",
            "grouping": "sector",
            "locale": "en",
            "symbolUrl": "",
            "colorTheme": "dark",
            "exchanges": [],
            "hasTopBar": true,
            "isDataSetEnabled": true,
            "isZoomEnabled": true,
            "hasSymbolTooltip": true,
            "isMonoSize": false,
            "width": "100%",
            "height": "100%"
        }
        </script>

    </div>
    """

    components.html(
        heatmap_html,
        height=730,
        scrolling=False
    )


# --------------------------------------------------
# DEMO SIGNAL GENERATION
# --------------------------------------------------

@st.cache_data
def generate_demo_signals():

    rng = np.random.default_rng(42)

    tickers = [
        "AAPL", "MSFT", "NVDA", "AMZN", "GOOG",
        "META", "TSLA", "AVGO", "AMD", "MU",
        "JPM", "V", "MA", "WMT", "COST",
        "LLY", "JNJ", "XOM", "CVX", "PG",
        "KO", "ABBV", "CSCO", "PLTR", "HD",
        "GE", "PANW", "BRK-B", "ORCL", "NFLX"
    ]

    signals = []

    for index, ticker in enumerate(tickers, start=1):

        direction = rng.choice(["LONG", "SHORT"])

        entry = round(
            float(rng.uniform(100, 500)),
            2
        )

        position_size = round(
            float(rng.uniform(0.5, 3.0)),
            2
        )

        if direction == "LONG":
            take_profit = entry * 1.05
            stop_loss = entry * 0.97

        else:
            take_profit = entry * 0.95
            stop_loss = entry * 1.03

        signals.append({
            "Signal ID": f"SIG-{index:04d}",
            "Ticker": ticker,
            "Source": "Proprietary",
            "Direction": direction,
            "Entry Price": entry,
            "Position Size (%)": position_size,
            "Take Profit": round(take_profit, 2),
            "Stop Loss": round(stop_loss, 2),
            "Status": "SIMULATED"
        })

    return pd.DataFrame(signals)


# --------------------------------------------------
# MARKET INSIGHTS
# --------------------------------------------------

if page == "Market Insights":

    st.header("Market Insights")

    st.subheader("S&P 500 Market Heatmap")

    tradingview_heatmap()

    st.caption(
        "Market heatmap powered by TradingView. "
        "Market data may be delayed."
    )

    st.divider()

    st.subheader("Market Research")

    st.info(
        "Quantitative research, market commentary, "
        "technical indicators and sentiment analysis "
        "will be integrated here."
    )


# --------------------------------------------------
# TRADING SIGNALS
# --------------------------------------------------

elif page == "Trading Signals":

    st.header("Proprietary Trading Signals")

    st.warning(
        "DEMO MODE: All signals and prices below "
        "are hypothetical."
    )

    signals = generate_demo_signals()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Signals",
        len(signals)
    )

    col2.metric(
        "Long Signals",
        len(signals[signals["Direction"] == "LONG"])
    )

    col3.metric(
        "Short Signals",
        len(signals[signals["Direction"] == "SHORT"])
    )

    st.divider()

    selected_ticker = st.selectbox(
        "Filter by Instrument",
        ["All"] + signals["Ticker"].tolist()
    )

    if selected_ticker != "All":
        signals = signals[
            signals["Ticker"] == selected_ticker
        ]

    st.dataframe(
        signals,
        use_container_width=True,
        hide_index=True
    )


# --------------------------------------------------
# PORTFOLIO PERFORMANCE
# --------------------------------------------------

elif page == "Portfolio Performance":

    st.header("Portfolio Performance")

    st.warning(
        "DEMO MODE: Portfolio returns are randomly "
        "simulated and are not derived from trading signals."
    )

    rng = np.random.default_rng(42)

    starting_capital = 10000

    daily_returns = rng.normal(
        0.0005,
        0.01,
        100
    )

    equity = starting_capital * np.cumprod(
        np.concatenate(([1.0], 1 + daily_returns))
    )

    portfolio = pd.DataFrame({
        "Portfolio Value": equity
    })

    current_value = equity[-1]

    total_return = (
        current_value / starting_capital - 1
    ) * 100

    running_peak = np.maximum.accumulate(equity)

    drawdown = equity / running_peak - 1

    max_drawdown = drawdown.min() * 100

    if np.std(daily_returns, ddof=1) > 0:
        sharpe = (
            np.mean(daily_returns)
            / np.std(daily_returns, ddof=1)
        ) * np.sqrt(252)
    else:
        sharpe = 0.0

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Portfolio Value",
        f"${current_value:,.2f}"
    )

    col2.metric(
        "Total Return",
        f"{total_return:.2f}%"
    )

    col3.metric(
        "Sharpe Ratio",
        f"{sharpe:.2f}"
    )

    col4.metric(
        "Maximum Drawdown",
        f"{max_drawdown:.2f}%"
    )

    st.divider()

    st.subheader("Portfolio Equity Curve")

    st.line_chart(
        portfolio
    )

    st.subheader("Drawdown")

    st.area_chart(
        pd.DataFrame({
            "Drawdown (%)": drawdown * 100
        })
    )

    st.caption(
        "Simulated performance assumes zero risk-free rate "
        "and excludes transaction costs."
    )
