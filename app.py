# app.py — QUANT RESEARCH LAB
# Complete Streamlit quantitative research platform (DEMO / SIMULATED data).
# All signals, prices, and performance figures are hypothetical.

import json
from datetime import datetime

import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

# ---------------------------------------------------------------------------
# 1. PAGE CONFIG & THEME
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="QUANT RESEARCH LAB",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        .main { background-color: #0e1117; }
        .block-container { padding-top: 1rem; padding-bottom: 1rem; }
        h1, h2, h3, h4 { color: #e6e6e6; }
        .stTabs [data-baseweb="tab-list"] { gap: 6px; }
        .stTabs [data-baseweb="tab"] {
            background-color: #1e2530;
            border-radius: 6px 6px 0 0;
            padding: 10px 18px;
            color: #b0b8c4;
            font-weight: 600;
        }
        .stTabs [aria-selected="true"] {
            background-color: #2a3441;
            color: #ffffff;
        }
        .demo-banner {
            background-color: #3a2e1a;
            border: 1px solid #b8860b;
            color: #ffd700;
            padding: 10px 16px;
            border-radius: 6px;
            margin-bottom: 14px;
            font-weight: 600;
        }
        .section-note {
            color: #8a94a3;
            font-size: 0.9rem;
            margin-bottom: 8px;
        }
        div[data-testid="stMetricValue"] { font-size: 1.35rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# 2. DEMO DATA GENERATION (cached, reproducible)
# ---------------------------------------------------------------------------
STOCKS = [
    ("AAPL", "Technology"), ("MSFT", "Technology"), ("GOOGL", "Technology"),
    ("AMZN", "Consumer Discretionary"), ("META", "Communication Services"),
    ("NVDA", "Technology"), ("TSLA", "Consumer Discretionary"),
    ("JPM", "Financials"), ("BAC", "Financials"), ("WFC", "Financials"),
    ("GS", "Financials"), ("MS", "Financials"),
    ("XOM", "Energy"), ("CVX", "Energy"),
    ("JNJ", "Healthcare"), ("PFE", "Healthcare"),
    ("UNH", "Healthcare"), ("LLY", "Healthcare"),
    ("PG", "Consumer Staples"), ("KO", "Consumer Staples"),
    ("PEP", "Consumer Staples"), ("WMT", "Consumer Staples"),
    ("TGT", "Consumer Discretionary"), ("HD", "Consumer Discretionary"),
    ("LOW", "Consumer Discretionary"),
    ("DIS", "Communication Services"), ("NFLX", "Communication Services"),
    ("ADBE", "Technology"), ("CRM", "Technology"), ("ORCL", "Technology"),
]

STARTING_CAPITAL = 100_000.0


@st.cache_data(show_spinner=False, ttl=3600)
def generate_demo_data():
    """Return (price_histories, signals, dates). All data are SIMULATED."""
    n_days = 90
    end_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    dates = pd.date_range(end=end_date, periods=n_days, freq="B")

    price_histories = {}
    signals = []

    for i, (ticker, sector) in enumerate(STOCKS):
        rng = np.random.RandomState(1000 + i)

        base_price = rng.uniform(25.0, 450.0)
        drift = rng.uniform(-0.0004, 0.0014)
        vol = rng.uniform(0.009, 0.024)
        daily_returns = rng.normal(drift, vol, n_days)
        prices = base_price * np.exp(np.cumsum(daily_returns))
        price_histories[ticker] = pd.Series(prices, index=dates)

        entry_day = int(rng.randint(30, 65))
        entry_price = float(prices[entry_day])
        direction = "LONG" if rng.rand() < 0.65 else "SHORT"

        if direction == "LONG":
            tp_price = entry_price * (1.0 + rng.uniform(0.05, 0.20))
            sl_price = entry_price * (1.0 - rng.uniform(0.03, 0.10))
        else:
            tp_price = entry_price * (1.0 - rng.uniform(0.05, 0.20))
            sl_price = entry_price * (1.0 + rng.uniform(0.03, 0.10))

        status = "OPEN"
        exit_day_idx = None
        exit_price = None

        for d in range(entry_day + 1, n_days):
            p = float(prices[d])
            if direction == "LONG":
                if p >= tp_price:
                    status = "CLOSED"
                    exit_day_idx = d
                    exit_price = tp_price
                    break
                if p <= sl_price:
                    status = "CLOSED"
                    exit_day_idx = d
                    exit_price = sl_price
                    break
            else:
                if p <= tp_price:
                    status = "CLOSED"
                    exit_day_idx = d
                    exit_price = tp_price
                    break
                if p >= sl_price:
                    status = "CLOSED"
                    exit_day_idx = d
                    exit_price = sl_price
                    break

        position_size_pct = float(rng.choice([0.03, 0.05, 0.08]))

        signals.append(
            {
                "signal_id": f"SIG-{i + 1:04d}",
                "ticker": ticker,
                "sector": sector,
                "direction": direction,
                "entry_timestamp": dates[entry_day],
                "entry_price": round(entry_price, 2),
                "take_profit": round(tp_price, 2),
                "stop_loss": round(sl_price, 2),
                "position_size_pct": position_size_pct,
                "status": status,
                "exit_day": dates[exit_day_idx] if exit_day_idx is not None else None,
                "exit_price": round(exit_price, 2) if exit_price is not None else None,
                "source": "Proprietary",
                "internal_source": "quant_algorithm_v1",  # internal audit only
            }
        )

    return price_histories, signals, dates


# ---------------------------------------------------------------------------
# 3. SIGNAL REGISTRY — enrichment
# ---------------------------------------------------------------------------
def enrich_signals(signals, price_histories, current_date):
    enriched = []
    for s in signals:
        hist = price_histories[s["ticker"]]

        if s["status"] == "CLOSED" and s["exit_price"] is not None:
            current_price = float(s["exit_price"])
            last_update = s["exit_day"]
        else:
            current_price = round(float(hist.iloc[-1]), 2)
            last_update = current_date

        entry = float(s["entry_price"])
        if s["direction"] == "LONG":
            directional_return = (current_price - entry) / entry
        else:
            directional_return = (entry - current_price) / entry

        risk = abs(entry - s["stop_loss"])
        reward = abs(s["take_profit"] - entry)
        rr = reward / risk if risk > 0 else 0.0

        capital = s["position_size_pct"] * STARTING_CAPITAL
        pnl = directional_return * capital

        enriched.append(
            {
                **s,
                "current_price": current_price,
                "directional_return_pct": round(directional_return * 100.0, 3),
                "risk_reward": round(rr, 2),
                "capital_allocated": round(capital, 2),
                "unrealized_pnl": round(pnl, 2) if s["status"] == "OPEN" else 0.0,
                "realized_pnl": round(pnl, 2) if s["status"] == "CLOSED" else 0.0,
                "last_update": last_update,
            }
        )
    return enriched


# ---------------------------------------------------------------------------
# 4. PORTFOLIO ACCOUNTING — equity curve derived from signals
# ---------------------------------------------------------------------------
def compute_portfolio_equity(enriched_signals, price_histories, dates):
    values = []
    for d in dates:
        total_pnl = 0.0
        for s in enriched_signals:
            if d < s["entry_timestamp"]:
                continue

            hist = price_histories[s["ticker"]]
            try:
                price_at_d = float(hist.loc[d])
            except KeyError:
                continue

            if (
                s["status"] == "CLOSED"
                and s["exit_day"] is not None
                and d >= s["exit_day"]
            ):
                ref_price = float(s["exit_price"])
            else:
                ref_price = price_at_d

            entry = float(s["entry_price"])
            if s["direction"] == "LONG":
                ret = (ref_price - entry) / entry
            else:
                ret = (entry - ref_price) / entry

            total_pnl += ret * s["capital_allocated"]

        values.append(STARTING_CAPITAL + total_pnl)

    return pd.Series(values, index=dates, name="Portfolio Value")


# ---------------------------------------------------------------------------
# 5. PERFORMANCE ANALYTICS
# ---------------------------------------------------------------------------
def compute_metrics(equity, enriched_signals):
    returns = equity.pct_change().dropna()

    total_return = float(equity.iloc[-1] / equity.iloc[0] - 1.0)
    daily_return = float(returns.iloc[-1]) if len(returns) > 0 else 0.0

    if len(returns) > 1 and returns.std() > 0:
        sharpe = float((returns.mean() / returns.std()) * np.sqrt(252))
    else:
        sharpe = 0.0

    cummax = equity.cummax()
    drawdown = (equity - cummax) / cummax
    max_dd = float(drawdown.min()) if len(drawdown) > 0 else 0.0

    closed = [s for s in enriched_signals if s["status"] == "CLOSED"]
    wins = [s for s in closed if s["realized_pnl"] > 0]
    losses = [s for s in closed if s["realized_pnl"] < 0]

    win_rate = len(wins) / len(closed) if closed else 0.0
    total_wins = sum(s["realized_pnl"] for s in wins)
    total_losses = abs(sum(s["realized_pnl"] for s in losses))
    if total_losses > 0:
        profit_factor = total_wins / total_losses
    elif total_wins > 0:
        profit_factor = float("inf")
    else:
        profit_factor = 0.0

    all_returns = [s["directional_return_pct"] for s in enriched_signals]
    avg_signal_return = float(np.mean(all_returns)) if all_returns else 0.0

    total_capital = sum(s["capital_allocated"] for s in enriched_signals)
    if total_capital > 0:
        weighted_avg = sum(
            s["directional_return_pct"] * s["capital_allocated"]
            for s in enriched_signals
        ) / total_capital
    else:
        weighted_avg = 0.0

    unrealized = sum(
        s["unrealized_pnl"] for s in enriched_signals if s["status"] == "OPEN"
    )
    realized = sum(
        s["realized_pnl"] for s in enriched_signals if s["status"] == "CLOSED"
    )

    return {
        "total_return": total_return,
        "daily_return": daily_return,
        "sharpe": sharpe,
        "max_drawdown": max_dd,
        "win_rate": win_rate,
        "profit_factor": profit_factor,
        "avg_signal_return": avg_signal_return,
        "weighted_avg_signal_return": weighted_avg,
        "unrealized_pnl": unrealized,
        "realized_pnl": realized,
        "n_open": len([s for s in enriched_signals if s["status"] == "OPEN"]),
        "n_closed": len(closed),
        "n_winning": len(wins),
        "n_losing": len(losses),
    }


# ---------------------------------------------------------------------------
# 6. TRADINGVIEW WIDGET BUILDERS (official embeds only)
# ---------------------------------------------------------------------------
def _widget(script_url, config, height):
    cfg = json.dumps(config)
    return f"""
    <div class="tradingview-widget-container" style="width:100%;height:{height}px;">
      <div class="tradingview-widget-container__widget" style="width:100%;height:100%;"></div>
      <script type="text/javascript" src="{script_url}" async>
      {cfg}
      </script>
    </div>
    """


def tv_stock_heatmap(height=650):
    cfg = {
        "exchanges": [],
        "dataSource": "SPX500",
        "grouping": "sector",
        "blockSize": "market_cap_basic",
        "blockColor": "change",
        "locale": "en",
        "symbolUrl": "",
        "colorTheme": "dark",
        "hasTopBar": True,
        "isDataSetEnabled": True,
        "isZoomEnabled": True,
        "hasSymbolTooltip": True,
        "isMonoSize": False,
        "width": "100%",
        "height": height,
    }
    return _widget(
        "https://s3.tradingview.com/external-embedding/embed-widget-stock-heatmap.js",
        cfg,
        height,
    )


def tv_crypto_heatmap(height=650):
    cfg = {
        "dataSource": "Crypto",
        "blockSize": "market_cap_calc",
        "blockColor": "change|24h",
        "locale": "en",
        "symbolUrl": "",
        "colorTheme": "dark",
        "hasTopBar": True,
        "isDataSetEnabled": True,
        "isZoomEnabled": True,
        "hasSymbolTooltip": True,
        "isMonoSize": False,
        "width": "100%",
        "height": height,
    }
    return _widget(
        "https://s3.tradingview.com/external-embedding/embed-widget-crypto-coins-heatmap.js",
        cfg,
        height,
    )


def tv_market_overview(height=700):
    cfg = {
        "colorTheme": "dark",
        "dateRange": "12M",
        "showChart": True,
        "locale": "en",
        "width": "100%",
        "height": height,
        "largeChartUrl": "",
        "isTransparent": False,
        "showSymbolLogo": True,
        "showFloatingTooltip": True,
        "tabs": [
            {
                "title": "World",
                "symbols": [
                    {"s": "FOREXCOM:SPXUSD", "d": "S&P 500"},
                    {"s": "FOREXCOM:NSXUSD", "d": "Nasdaq 100"},
                    {"s": "FOREXCOM:DJI", "d": "Dow Jones"},
                    {"s": "INDEX:NKY", "d": "Nikkei 225"},
                    {"s": "INDEX:DEU40", "d": "DAX"},
                    {"s": "FOREXCOM:UKXGBP", "d": "FTSE 100"},
                    {"s": "INDEX:HSI", "d": "Hang Seng"},
                    {"s": "INDEX:SHCOMP", "d": "Shanghai Comp."},
                ],
            },
            {
                "title": "Americas",
                "symbols": [
                    {"s": "FOREXCOM:SPXUSD", "d": "S&P 500"},
                    {"s": "FOREXCOM:NSXUSD", "d": "Nasdaq 100"},
                    {"s": "FOREXCOM:DJI", "d": "Dow Jones"},
                    {"s": "BMFBOVESPA:IBOV", "d": "Bovespa"},
                    {"s": "TSX:TSX", "d": "TSX Composite"},
                ],
            },
            {
                "title": "Europe",
                "symbols": [
                    {"s": "FOREXCOM:UKXGBP", "d": "FTSE 100"},
                    {"s": "INDEX:DEU40", "d": "DAX"},
                    {"s": "INDEX:CAC40", "d": "CAC 40"},
                    {"s": "INDEX:IBEX", "d": "IBEX 35"},
                    {"s": "INDEX:FTMIB", "d": "FTSE MIB"},
                ],
            },
            {
                "title": "Asia-Pacific",
                "symbols": [
                    {"s": "INDEX:NKY", "d": "Nikkei 225"},
                    {"s": "INDEX:HSI", "d": "Hang Seng"},
                    {"s": "INDEX:SHCOMP", "d": "Shanghai Comp."},
                    {"s": "ASX:ASX", "d": "ASX 200"},
                    {"s": "NSE:NIFTY", "d": "Nifty 50"},
                ],
            },
        ],
    }
    return _widget(
        "https://s3.tradingview.com/external-embedding/embed-widget-market-overview.js",
        cfg,
        height,
    )


def tv_economic_calendar(height=750):
    cfg = {
        "colorTheme": "dark",
        "isCalendar": True,
        "locale": "en",
        "importanceFilter": "-1,0,1",
        "countryFilter": "us,eu,gb,jp,cn,de,fr,it,ca,au",
        "width": "100%",
        "height": height,
    }
    return _widget(
        "https://s3.tradingview.com/external-embedding/embed-widget-events.js",
        cfg,
        height,
    )


# ---------------------------------------------------------------------------
# 7. TAB RENDERERS
# ---------------------------------------------------------------------------
def render_market_insights():
    st.header("Market Insights")
    st.markdown(
        '<div class="section-note">Interactive TradingView heatmaps — official embeds, real market data.</div>',
        unsafe_allow_html=True,
    )

    sub_stock, sub_crypto = st.tabs(["📈 Stock Heatmap", "🪙 Cryptocurrency Heatmap"])

    with sub_stock:
        st.markdown(
            "**S&P 500 Stock Heatmap** — market-cap-weighted, sector-grouped, "
            "green/red price-change tiles. Zoom, hover, and interact freely."
        )
        components.html(tv_stock_heatmap(height=650), height=700, scrolling=False)

    with sub_crypto:
        st.markdown(
            "**Cryptocurrency Heatmap** — market-cap-weighted, "
            "24-hour percentage change."
        )
        components.html(tv_crypto_heatmap(height=650), height=700, scrolling=False)


def render_global_markets():
    st.header("Global Markets")
    st.markdown(
        '<div class="section-note">World Market Summary — major global equity indices '
        "with regional tabs (World / Americas / Europe / Asia-Pacific).</div>",
        unsafe_allow_html=True,
    )
    components.html(tv_market_overview(height=700), height=750, scrolling=False)

    st.subheader("Regional Overview")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            "**🇺🇸 United States**\n"
            "- S&P 500\n"
            "- Nasdaq 100\n"
            "- Dow Jones Industrial Average"
        )
    with col2:
        st.markdown(
            "**🇪🇺 Europe**\n"
            "- FTSE 100 (UK)\n"
            "- DAX (Germany)\n"
            "- CAC 40 (France)\n"
            "- IBEX 35 (Spain)\n"
            "- FTSE MIB (Italy)"
        )
    with col3:
        st.markdown(
            "**🌏 Asia-Pacific**\n"
            "- Nikkei 225 (Japan)\n"
            "- Hang Seng (Hong Kong)\n"
            "- Shanghai Composite (China)\n"
            "- ASX 200 (Australia)\n"
            "- Nifty 50 (India)"
        )


def render_economics():
    st.header("Economics")
    st.markdown(
        '<div class="section-note">Economic Calendar — global macroeconomic events, '
        "filterable by country and importance.</div>",
        unsafe_allow_html=True,
    )
    components.html(tv_economic_calendar(height=750), height=800, scrolling=False)


def render_trading_signals(enriched_signals, current_date):
    st.header("Trading Signals")
    st.markdown(
        f'<div class="section-note">Proprietary signal registry — '
        f"last data refresh: {current_date.strftime('%Y-%m-%d')}</div>",
        unsafe_allow_html=True,
    )

    n_open = sum(1 for s in enriched_signals if s["status"] == "OPEN")
    n_closed = sum(1 for s in enriched_signals if s["status"] == "CLOSED")
    total_unrealized = sum(s["unrealized_pnl"] for s in enriched_signals)
    total_realized = sum(s["realized_pnl"] for s in enriched_signals)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Signals", len(enriched_signals))
    c2.metric("Open", n_open)
    c3.metric("Closed", n_closed)
    c4.metric("Realized P&L", f"${total_realized:,.2f}")

    rows = []
    for s in enriched_signals:
        entry_ts = s["entry_timestamp"]
        last_upd = s["last_update"]
        rows.append(
            {
                "Signal ID": s["signal_id"],
                "Ticker": s["ticker"],
                "Sector": s["sector"],
                "Direction": s["direction"],
                "Entry Date": entry_ts.strftime("%Y-%m-%d")
                if pd.notna(entry_ts)
                else "N/A",
                "Entry Price": s["entry_price"],
                "Current Price": s["current_price"],
                "Return %": s["directional_return_pct"],
                "Size %": round(s["position_size_pct"] * 100.0, 1),
                "Capital $": s["capital_allocated"],
                "TP": s["take_profit"],
                "SL": s["stop_loss"],
                "R:R": s["risk_reward"],
                "Status": s["status"],
                "Last Update": last_upd.strftime("%Y-%m-%d")
                if pd.notna(last_upd)
                else "N/A",
                "Unrealized P&L": s["unrealized_pnl"],
                "Realized P&L": s["realized_pnl"],
                "Source": s["source"],
            }
        )

    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, height=620)
    st.caption(
        "Directional returns: LONG = (Current − Entry)/Entry, "
        "SHORT = (Entry − Current)/Entry. "
        "All values are DEMO / SIMULATED."
    )


def render_portfolio_performance(equity, enriched_signals, metrics):
    st.header("Portfolio Performance")
    st.markdown(
        '<div class="section-note">Derived from the same signal registry as the '
        "Trading Signals tab — no separate or random equity curve.</div>",
        unsafe_allow_html=True,
    )

    current_value = float(equity.iloc[-1])

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Starting Capital", f"${STARTING_CAPITAL:,.2f}")
    c2.metric("Current Value", f"${current_value:,.2f}")
    c3.metric("Total Return", f"{metrics['total_return'] * 100:.2f}%")
    c4.metric("Daily Return", f"{metrics['daily_return'] * 100:.2f}%")

    c5, c6, c7, c8 = st.columns(4)
    c5.metric("Sharpe (ann.)", f"{metrics['sharpe']:.2f}")
    c6.metric("Max Drawdown", f"{metrics['max_drawdown'] * 100:.2f}%")
    c7.metric("Win Rate", f"{metrics['win_rate'] * 100:.1f}%")
    pf = metrics["profit_factor"]
    pf_display = "∞" if pf == float("inf") else f"{pf:.2f}"
    c8.metric("Profit Factor", pf_display)

    c9, c10, c11, c12 = st.columns(4)
    c9.metric("Winning Signals", metrics["n_winning"])
    c10.metric("Losing Signals", metrics["n_losing"])
    c11.metric("Unrealized P&L", f"${metrics['unrealized_pnl']:,.2f}")
    c12.metric("Realized P&L", f"${metrics['realized_pnl']:,.2f}")

    st.subheader("Portfolio Equity Curve")
    equity_df = pd.DataFrame(
        {"Portfolio Value": equity.values}, index=equity.index
    )
    st.line_chart(equity_df)

    st.subheader("Drawdown")
    cummax = equity.cummax()
    drawdown = (equity - cummax) / cummax * 100.0
    dd_df = pd.DataFrame({"Drawdown %": drawdown.values}, index=drawdown.index)
    st.area_chart(dd_df)

    st.subheader("Performance by Direction")
    by_dir = {}
    for s in enriched_signals:
        d = s["direction"]
        if d not in by_dir:
            by_dir[d] = {"count": 0, "total_pnl": 0.0, "wins": 0}
        by_dir[d]["count"] += 1
        pnl = s["realized_pnl"] + s["unrealized_pnl"]
        by_dir[d]["total_pnl"] += pnl
        if pnl > 0:
            by_dir[d]["wins"] += 1

    dir_rows = []
    for k, v in by_dir.items():
        wr = v["wins"] / v["count"] * 100.0 if v["count"] > 0 else 0.0
        dir_rows.append(
            {
                "Direction": k,
                "Signals": v["count"],
                "Total P&L": round(v["total_pnl"], 2),
                "Wins": v["wins"],
                "Win Rate %": round(wr, 1),
            }
        )
    st.dataframe(pd.DataFrame(dir_rows), use_container_width=True)

    st.subheader("Performance by Instrument")
    by_ticker = {}
    for s in enriched_signals:
        t = s["ticker"]
        if t not in by_ticker:
            by_ticker[t] = {"count": 0, "total_pnl": 0.0}
        by_ticker[t]["count"] += 1
        by_ticker[t]["total_pnl"] += s["realized_pnl"] + s["unrealized_pnl"]

    ticker_rows = [
        {
            "Ticker": k,
            "Signals": v["count"],
            "Total P&L": round(v["total_pnl"], 2),
        }
        for k, v in sorted(by_ticker.items(), key=lambda x: -x[1]["total_pnl"])
    ]
    st.dataframe(pd.DataFrame(ticker_rows), use_container_width=True)

    st.subheader("Signal-Level Detail (same registry as Trading Signals tab)")
    detail_rows = []
    for s in enriched_signals:
        detail_rows.append(
            {
                "Signal ID": s["signal_id"],
                "Ticker": s["ticker"],
                "Direction": s["direction"],
                "Status": s["status"],
                "Return %": s["directional_return_pct"],
                "Capital $": s["capital_allocated"],
                "Unrealized P&L": s["unrealized_pnl"],
                "Realized P&L": s["realized_pnl"],
            }
        )
    st.dataframe(pd.DataFrame(detail_rows), use_container_width=True, height=420)


# ---------------------------------------------------------------------------
# 8. MAIN
# ---------------------------------------------------------------------------
def main():
    st.title("📊 QUANT RESEARCH LAB")
    st.markdown("### Quantitative Market Intelligence Platform")

    st.markdown(
        '<div class="demo-banner">⚠️ DEMO / SIMULATED DATA — All signals, prices, '
        "and performance figures are hypothetical and for platform demonstration "
        "only. TradingView widgets display real market data. Not financial advice.</div>",
        unsafe_allow_html=True,
    )

    price_histories, signals, dates = generate_demo_data()
    current_date = dates[-1]
    enriched_signals = enrich_signals(signals, price_histories, current_date)
    equity = compute_portfolio_equity(enriched_signals, price_histories, dates)
    metrics = compute_metrics(equity, enriched_signals)

    tab_market, tab_global, tab_econ, tab_signals, tab_portfolio = st.tabs(
        [
            "Market Insights",
            "Global Markets",
            "Economics",
            "Trading Signals",
            "Portfolio Performance",
        ]
    )

    with tab_market:
        render_market_insights()

    with tab_global:
        render_global_markets()

    with tab_econ:
        render_economics()

    with tab_signals:
        render_trading_signals(enriched_signals, current_date)

    with tab_portfolio:
        render_portfolio_performance(equity, enriched_signals, metrics)


if __name__ == "__main__":
    main()
