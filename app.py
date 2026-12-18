import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np
import json

# ==================================================
# PAGE CONFIGURATION
# ==================================================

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

# ==================================================
# TRADINGVIEW WIDGET HELPER
# ==================================================

def widget(
    script,
    settings,
    height=750,
    link="https://www.tradingview.com/"
):

    settings_json = json.dumps(settings)

    html = f"""
    <div class="tradingview-widget-container"
         style="width:100%;height:{height - 35}px;">

        <div class="tradingview-widget-container__widget"
             style="width:100%;height:100%;">
        </div>

        <script
            type="text/javascript"
            src="https://s3.tradingview.com/external-embedding/{script}"
            async>
            {settings_json}
        </script>

    </div>

    <div style="font-size:12px;padding-top:5px;">
        <a href="{link}"
           target="_blank"
           rel="noopener nofollow">
            Market data by TradingView
        </a>
    </div>
    """

    components.html(
        html,
        height=height,
        scrolling=False
    )


# ==================================================
# STOCK HEATMAP
# ==================================================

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


# ==================================================
# CRYPTO HEATMAP
# ==================================================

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


# ==================================================
# WORLD MARKET MAP
# ==================================================

def world_map():

    html = """
    <div style="height:730px;width:100%;">

        <script
            type="module"
            src="https://widgets.tradingview-widget.com/w/en/tv-world-market-summary.js">
        </script>

        <tv-world-market-summary
            style="display:block;width:100%;height:700px;">
        </tv-world-market-summary>

        <a href="https://www.tradingview.com/markets/"
           target="_blank"
           rel="noopener nofollow"
           style="font-size:12px;">
            World markets by TradingView
        </a>

    </div>
    """

    components.html(
        html,
        height=750,
        scrolling=False
    )


# ==================================================
# ECONOMIC CALENDAR
# ==================================================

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


# ==================================================
# DEMO SIGNAL REGISTRY
# ==================================================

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

    base_time = pd.Timestamp(
        "2026-12-01 14:30:00",
        tz="UTC"
    )

    update_time = pd.Timestamp(
        "2026-12-15 20:00:00",
        tz="UTC"
    )

    for i, ticker in enumerate(tickers, start=1):

        direction = rng.choice(["LONG", "SHORT"])

        entry = round(
            float(rng.uniform(100, 500)),
            2
        )

        position_size = round(
            float(rng.uniform(0.5, 3.0)),
            2
        )

        simulated_move = float(
            rng.normal(0, 0.04)
        )

        current_price = round(
            entry * (1 + simulated_move),
            2
        )

        if direction == "LONG":

            take_profit = entry * 1.05
            stop_loss = entry * 0.97

            return_pct = (
                (current_price - entry) / entry
            ) * 100

        else:

            take_profit = entry * 0.95
            stop_loss = entry * 1.03

            return_pct = (
                (entry - current_price) / entry
            ) * 100

        timestamp = base_time + pd.Timedelta(
            hours=i
        )

        rows.append({
            "Signal ID": f"SIG-{i:04d}",
            "Ticker": ticker,
            "Source": "Proprietary",
            "Direction": direction,
            "Timestamp": timestamp,
            "Entry Price": entry,
            "Current Price": current_price,
            "Change vs Entry (%)": round(return_pct, 2),
            "Position Size (%)": position_size,
            "Take Profit": round(take_profit, 2),
            "Stop Loss": round(stop_loss, 2),
            "Status": "SIMULATED",
            "Last Price Update": update_time
        })

    return pd.DataFrame(rows)


# ==================================================
# SIGNAL PERFORMANCE CALCULATIONS
# ==================================================

def calculate_performance(signals):

    if signals.empty:
        return {
            "total": 0,
            "winners": 0,
            "losers": 0,
            "win_rate": 0.0,
            "average_return": 0.0,
            "weighted_return": 0.0
        }

    returns = signals["Change vs Entry (%)"]

    weights = signals["Position Size (%)"]

    total = len(signals)

    winners = int((returns > 0).sum())

    losers = int((returns < 0).sum())

    win_rate = winners / total * 100

    average_return = float(returns.mean())

    weighted_return = float(
        np.average(
            returns,
            weights=weights
        )
    )

    return {
        "total": total,
        "winners": winners,
        "losers": losers,
        "win_rate": win_rate,
        "average_return": average_return,
        "weighted_return": weighted_return
    }


# ==================================================
# SIMULATED PORTFOLIO PATH
# ==================================================

@st.cache_data
def demo_portfolio_path():

    signals = demo_signals()

    weights = signals["Position Size (%)"].to_numpy()

    final_returns = (
        signals["Change vs Entry (%)"].to_numpy() / 100
    )

    # Hypothetical daily paths ending at each signal's
    # simulated current-price return.

    rng = np.random.default_rng(123)

    periods = 15

    paths = []

    for final_return in final_returns:

        random_steps = rng.normal(
            0,
            0.006,
            periods
        )

        random_path = np.concatenate(
            ([0.0], np.cumsum(random_steps))
        )

        # Force the hypothetical path to end at
        # the recorded simulated signal return.

        adjustment = np.linspace(
            0,
            final_return - random_path[-1],
            periods + 1
        )

        path = random_path + adjustment

        paths.append(path)

    paths = np.array(paths)

    portfolio_returns = np.average(
        paths,
        axis=0,
        weights=weights
    )

    starting_capital = 10000.0

    equity = starting_capital * (
        1 + portfolio_returns
    )

    dates = pd.date_range(
        start="2026-12-01",
        periods=periods + 1,
        freq="D"
    )

    return pd.DataFrame({
        "Date": dates,
        "Portfolio Value": equity
    }).set_index("Date")


# ==================================================
# TOP NAVIGATION
# ==================================================

tabs = st.tabs([
    "Market Insights",
    "Global Markets",
    "Economics",
    "Trading Signals",
    "Portfolio Performance"
])


# ==================================================
# MARKET INSIGHTS
# ==================================================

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


# ==================================================
# GLOBAL MARKETS
# ==================================================

with tabs[1]:

    st.header("Global Markets")

    st.subheader("World Market Performance")

    world_map()


# ==================================================
# ECONOMICS
# ==================================================

with tabs[2]:

    st.header("Economic Intelligence")

    st.subheader("Global Economic Calendar")

    economic_calendar()


# ==================================================
# TRADING SIGNALS
# ==================================================

with tabs[3]:

    st.header("Proprietary Trading Signals")

    st.warning(
        "DEMO MODE: All signal prices, timestamps, "
        "position sizes and returns are hypothetical."
    )

    signals = demo_signals()

    performance = calculate_performance(signals)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Signals",
        performance["total"]
    )

    c2.metric(
        "Long Signals",
        int((signals["Direction"] == "LONG").sum())
    )

    c3.metric(
        "Short Signals",
        int((signals["Direction"] == "SHORT").sum())
    )

    c4.metric(
        "Average Signal Return",
        f"{performance['average_return']:.2f}%"
    )

    st.divider()

    ticker = st.selectbox(
        "Select Instrument",
        ["All"] + signals["Ticker"].tolist()
    )

    if ticker != "All":

        display_signals = signals[
            signals["Ticker"] == ticker
        ]

    else:

        display_signals = signals

    st.dataframe(
        display_signals,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Positive Change vs Entry indicates a profitable "
        "hypothetical LONG or SHORT signal before costs."
    )


# ==================================================
# PORTFOLIO PERFORMANCE
# ==================================================

with tabs[4]:

    st.header("Portfolio Performance")

    st.warning(
        "DEMO MODE: All portfolio figures and historical "
        "prices are simulated. No actual trades are represented."
    )

    signals = demo_signals()

    performance = calculate_performance(signals)

    portfolio = demo_portfolio_path()

    starting_capital = 10000.0

    current_value = float(
        portfolio["Portfolio Value"].iloc[-1]
    )

    total_return = (
        current_value / starting_capital - 1
    ) * 100

    equity = portfolio["Portfolio Value"]

    running_peak = equity.cummax()

    drawdown = equity / running_peak - 1

    max_drawdown = float(
        drawdown.min() * 100
    )

    daily_returns = equity.pct_change().dropna()

    volatility = daily_returns.std()

    sharpe = (
        daily_returns.mean() / volatility * np.sqrt(252)
        if pd.notna(volatility) and volatility > 0
        else 0.0
    )

    # ----------------------------------------------
    # PORTFOLIO METRICS
    # ----------------------------------------------

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Portfolio Value",
        f"${current_value:,.2f}"
    )

    c2.metric(
        "Total Return",
        f"{total_return:.2f}%"
    )

    c3.metric(
        "Sharpe Ratio",
        f"{sharpe:.2f}"
    )

    c4.metric(
        "Maximum Drawdown",
        f"{max_drawdown:.2f}%"
    )

    st.divider()

    # ----------------------------------------------
    # EQUITY CURVE
    # ----------------------------------------------

    st.subheader("Portfolio Equity Curve")

    st.line_chart(
        portfolio["Portfolio Value"]
    )

    st.subheader("Portfolio Drawdown")

    st.area_chart(
        pd.DataFrame({
            "Drawdown (%)": drawdown * 100
        })
    )

    st.divider()

    # ----------------------------------------------
    # AGGREGATE SIGNAL PERFORMANCE
    # ----------------------------------------------

    st.subheader("Aggregate Signal Performance")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Signals",
        performance["total"]
    )

    c2.metric(
        "Profitable Signals",
        performance["winners"]
    )

    c3.metric(
        "Signal Win Rate",hted Signal Return",
        f"{performance['weighted_return']:.2f}%"
    )

    st.divider()

    # ----------------------------------------------
    # INDIVIDUAL SIGNAL PERFORMANCE
    # ----------------------------------------------

    st.subheader("Individual Signal Performance")

    columns = [
        "Signal ID",
        "Ticker",
        "Direction",
        "Timestamp",
        "Entry Price",
        "Current Price",
        "Change vs Entry (%)",
        "Position Size (%)",
        "Take Profit",
        "Stop Loss",
        "Last Price Update",
        "Status"
    ]

    st.dataframe(
        signals[columns],
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "The simulated portfolio assumes fixed allocations "
        "and no transaction costs. The equity curve is a "
        "hypothetical illustration constrained to match "
        "the simulated final signal returns."
    )
