import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np
import json

st.set_page_config(
    page_title="Quant Research Lab",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
.block-container {
    max-width: 100%;
    padding: 1rem 1.5rem;
}
[data-testid="stSidebar"] {
    display: none;
}
.stTabs [data-baseweb="tab-list"] {
    gap: 16px;
    flex-wrap: wrap;
}
.stTabs [data-baseweb="tab"] {
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)

st.title("Quant Research Lab")
st.caption(
    "Market Intelligence | Proprietary Signals | Portfolio Analytics"
)

def widget(script, settings, height=750, link="https://www.tradingview.com/"):
    settings = json.dumps(settings)

    html = f"""
    <div style="width:100%;height:{height-35}px;">
      <div class="tradingview-widget-container"
           style="width:100%;height:100%;">
        <div class="tradingview-widget-container__widget"
             style="width:100%;height:100%;"></div>
        <script type="text/javascript"
          src="https://s3.tradingview.com/external-embedding/{script}"
          async>{settings}</script>
      </div>
    </div>
    <div style="font-size:12px;padding-top:5px;">
      <a href="{link}" target="_blank" rel="noopener nofollow">
        Market data by TradingView
      </a>
    </div>
    """

    components.html(html, height=height, scrolling=False)


def stock_heatmap():
    widget(
        "embed-widget-stock-heatmap.js",
        {
            "dataSource": "SPX500",
            "blockSize": "market_cap_basic",
            "blockColor": "change",
            "grouping": "sector",
            "locale": "en",
            "colorTheme": "dark",
            "exchanges": [],
            "symbolUrl": "",
            "hasTopBar": True,
            "isDataSetEnabled": True,
            "isZoomEnabled": True,
            "hasSymbolTooltip": True,
            "isMonoSize": False,
            "width": "100%",
            "height": "100%"
        },
        height=850,
        link="https://www.tradingview.com/heatmap/stock/"
    )


def crypto_heatmap():
    widget(
        "embed-widget-crypto-coins-heatmap.js",
        {
            "dataSource": "Crypto",
            "blockSize": "market_cap_calc",
            "blockColor": "24h_close_change|5",
            "locale": "en",
            "colorTheme": "dark",
            "symbolUrl": "",
            "hasTopBar": True,
            "isDataSetEnabled": True,
            "isZoomEnabled": True,
            "hasSymbolTooltip": True,
            "isMonoSize": False,
            "width": "100%",
            "height": "100%"
        },
        height=850,
        link="https://www.tradingview.com/heatmap/crypto/"
    )


def world_map():
    html = """
    <div style="height:730px;width:100%;">
      <script type="module"
        src="https://widgets.tradingview-widget.com/w/en/tv-world-market-summary.js">
      </script>
      <tv-world-market-summary
        style="display:block;width:100%;height:700px;">
      </tv-world-market-summary>
      <a href="https://www.tradingview.com/markets/"
         target="_blank" rel="noopener nofollow"
         style="font-size:12px;">
         World markets by TradingView
      </a>
    </div>
    """
    components.html(html, height=750, scrolling=False)


def economic_calendar():
    widget(
        "embed-widget-events.js",
        {
            "colorTheme": "dark",
            "isTransparent": False,
            "locale": "en",
            "countryFilter": (
                "ar,au,br,ca,cn,fr,de,in,id,it,"
                "jp,kr,mx,ru,sa,za,tr,gb,us,eu"
            ),
            "importanceFilter": "-1,0,1",
            "width": "100%",
            "height": 700
        },
        height=750,
        link="https://www.tradingview.com/economic-calendar/"
    )


@st.cache_data
def demo_signals():
    rng = np.random.default_rng(42)

    tickers = [
        "AAPL", "MSFT", "NVDA", "AMZN", "GOOG",
        "META", "TSLA", "AVGO", "AMD", "MU",
        "JPM", "V", "MA", "WMT", "COST",
        "LLY", "JNJ", "XOM", "CVX", "PG",
        "KO", "ABBV", "CSCO", "PLTR", "HD",
        "GE", "PANW", "BRK-B", "ORCL", "NFLX"
    ]

    rows = []

    for i, ticker in enumerate(tickers, 1):
        direction = rng.choice(["LONG", "SHORT"])
        entry = round(float(rng.uniform(100, 500)), 2)
        size = round(float(rng.uniform(0.5, 3)), 2)

        if direction == "LONG":
            target = entry * 1.05
            stop = entry * 0.97
        else:
            target = entry * 0.95
            stop = entry * 1.03

        rows.append({
            "Signal ID": f"SIG-{i:04d}",
            "Ticker": ticker,
            "Source": "Proprietary",
            "Direction": direction,
            "Entry": entry,
            "Position Size (%)": size,
            "Take Profit": round(target, 2),
            "Stop Loss": round(stop, 2),
            "Status": "SIMULATED"
        })

    return pd.DataFrame(rows)


# TOP NAVIGATION

tabs = st.tabs([
    "Market Insights",
    "Global Markets",
    "Economics",
    "Trading Signals",
    "Portfolio Performance"
])


with tabs[0]:
    st.header("Market Insights")

    heatmap_tabs = st.tabs([
        "Stock Heatmap",
        "Crypto Heatmap"
    ])

    with heatmap_tabs[0]:
        st.subheader("S&P 500 Stock Heatmap")
        stock_heatmap()

    with heatmap_tabs[1]:
        st.subheader("Cryptocurrency Heatmap")
        crypto_heatmap()


with tabs[1]:
    st.header("Global Markets")
    st.subheader("World Market Performance")
    world_map()


with tabs[2]:
    st.header("Economic Intelligence")
    st.subheader("Global Economic Calendar")
    economic_calendar()


with tabs[3]:
    st.header("Proprietary Trading Signals")

    st.warning(
        "DEMO MODE: All signals and entry prices are hypothetical."
    )

    df = demo_signals()

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Signals", len(df))
    c2.metric("Long Signals", (df["Direction"] == "LONG").sum())
    c3.metric("Short Signals", (df["Direction"] == "SHORT").sum())

    ticker = st.selectbox(
        "Select Instrument",
        ["All"] + df["Ticker"].tolist()
    )

    if ticker != "All":
        df = df[df["Ticker"] == ticker]

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )


with tabs[4]:
    st.header("Portfolio Performance")

    st.warning(
        "DEMO MODE: Portfolio returns are randomly simulated "
        "and are not calculated from the displayed signals."
    )

    rng = np.random.default_rng(42)

    capital = 10000.0
    returns = rng.normal(0.0005, 0.01, 100)

    equity = capital * np.cumprod(
        np.concatenate(([1.0], 1 + returns))
    )

    total_return = (equity[-1] / capital - 1) * 100

    peaks = np.maximum.accumulate(equity)
    drawdowns = equity / peaks - 1

    max_drawdown = drawdowns.min() * 100

    volatility = np.std(returns, ddof=1)

    sharpe = (
        np.mean(returns) / volatility * np.sqrt(252)
        if volatility > 0 else 0.0
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Portfolio Value", f"${equity[-1]:,.2f}")
    c2.metric("Total Return", f"{total_return:.2f}%")
    c3.metric("Sharpe Ratio", f"{sharpe:.2f}")
    c4.metric("Max Drawdown", f"{max_drawdown:.2f}%")

    st.subheader("Portfolio Equity Curve")

    st.line_chart(
        pd.DataFrame({"Portfolio Value": equity})
    )

    st.subheader("Portfolio Drawdown")

    st.area_chart(
        pd.DataFrame({
            "Drawdown (%)": drawdowns * 100
        })
    )

    st.caption(
        "Simulated results. Zero risk-free rate assumed. "
        "Transaction costs excluded."
    )
