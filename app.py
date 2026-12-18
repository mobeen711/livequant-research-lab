import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np
import json

st.set_page_config(page_title="Quant Research Lab", layout="wide", initial_sidebar_state="collapsed")
st.markdown("""<style>[data-testid='stSidebar']{display:none}.block-container{max-width:100%;padding:1rem 1.5rem}</style>""", unsafe_allow_html=True)
st.title("Quant Research Lab")
st.caption("Market Insights | Global Markets | Economics | Proprietary Signals | Performance")

def tv_widget(script, settings, height=750, link="https://www.tradingview.com/"):
    payload = json.dumps(settings)
    html = f"""<div class='tradingview-widget-container' style='width:100%;height:{height-35}px'>
    <div class='tradingview-widget-container__widget' style='width:100%;height:100%'></div>
    <script type='text/javascript' src='https://s3.tradingview.com/external-embedding/{script}' async>{payload}</script>
    </div><div style='padding-top:5px;font-size:12px'><a href='{link}' target='_blank' rel='noopener nofollow'>Market data by TradingView</a></div>"""
    components.html(html, height=height, scrolling=False)

def stock_heatmap():
    tv_widget("embed-widget-stock-heatmap.js", {
        "dataSource":"SPX500", "blockSize":"market_cap_basic", "blockColor":"change",
        "grouping":"sector", "locale":"en", "symbolUrl":"", "colorTheme":"dark",
        "exchanges":[], "hasTopBar":True, "isDataSetEnabled":True,
        "isZoomEnabled":True, "hasSymbolTooltip":True, "isMonoSize":False,
        "width":"100%", "height":"100%"
    }, 850, "https://www.tradingview.com/heatmap/stock/")

def crypto_heatmap():
    tv_widget("embed-widget-crypto-coins-heatmap.js", {
        "dataSource":"Crypto", "blockSize":"market_cap_calc", "blockColor":"24h_close_change|5",
        "locale":"en", "symbolUrl":"", "colorTheme":"dark", "hasTopBar":True,
        "isDataSetEnabled":True, "isZoomEnabled":True, "hasSymbolTooltip":True,
        "isMonoSize":False, "width":"100%", "height":"100%"
    }, 850, "https://www.tradingview.com/heatmap/crypto/")

def world_map():
    html = """<div style='height:720px;width:100%'>
    <script type='module' src='https://widgets.tradingview-widget.com/w/en/tv-world-market-summary.js'></script>
    <tv-world-market-summary style='display:block;width:100%;height:690px'></tv-world-market-summary>
    <a href='https://www.tradingview.com/markets/' target='_blank' rel='noopener nofollow'>World markets by TradingView</a></div>"""
    components.html(html, height=750, scrolling=False)

def economic_calendar():
    tv_widget("embed-widget-events.js", {
        "colorTheme":"dark", "isTransparent":False, "locale":"en",
        "countryFilter":"ar,au,br,ca,cn,fr,de,in,id,it,jp,kr,mx,ru,sa,za,tr,gb,us,eu",
        "importanceFilter":"-1,0,1", "width":"100%", "height":700
    }, 750, "https://www.tradingview.com/economic-calendar/")

@st.cache_data
def demo_signals():
    rng = np.random.default_rng(42)
    tickers = ["AAPL","MSFT","NVDA","AMZN","GOOG","META","TSLA","AVGO","AMD","MU",
               "JPM","V","MA","WMT","COST","LLY","JNJ","XOM","CVX","PG",
               "KO","ABBV","CSCO","PLTR","HD","GE","PANW","BRK-B","ORCL","NFLX"]
    rows = []
    base = pd.Timestamp("2026-12-01 14:30:00", tz="UTC")
    updated = pd.Timestamp("2026-12-15 20:00:00", tz="UTC")
    for i, ticker in enumerate(tickers, 1):
        direction = str(rng.choice(["LONG","SHORT"]))
        entry = round(float(rng.uniform(100,500)), 2)
        current = round(entry * (1 + float(rng.normal(0,0.04))), 2)
        weight = round(float(rng.uniform(0.5,3.0)), 2)
        side = 1 if direction == "LONG" else -1
        ret = side * (current / entry - 1) * 100
        rows.append({
            "Signal ID":f"SIG-{i:04d}", "Ticker":ticker, "Source":"Proprietary",
            "Direction":direction, "Timestamp":base + pd.Timedelta(hours=i),
            "Entry Price":entry, "Current Price":current,
            "Change vs Entry (%)":round(ret,2), "Position Size (%)":weight,
            "Take Profit":round(entry * (1 + side * 0.05),2),
            "Stop Loss":round(entry * (1 - side * 0.03),2),
            "Last Price Update":updated, "Status":"SIMULATED"
        })
    return pd.DataFrame(rows)

def demo_equity(signals):
    rng = np.random.default_rng(123)
    final_returns = signals["Change vs Entry (%)"].to_numpy() / 100
    weights = signals["Position Size (%)"].to_numpy()
    paths = []
    for final in final_returns:
        steps = rng.normal(0, 0.006, 15)
        path = np.r_[0, np.cumsum(steps)]
        path += np.linspace(0, final - path[-1], len(path))
        paths.append(path)
    weighted = np.average(np.array(paths), axis=0, weights=weights)
    dates = pd.date_range("2026-12-01", periods=len(weighted), freq="D")
    return pd.Series(10000 * (1 + weighted), index=dates, name="Portfolio Value")

market, world, economics, signals_tab, portfolio_tab = st.tabs([
    "Market Insights", "Global Markets", "Economics", "Trading Signals", "Portfolio Performance"
])

with market:
    stocks, crypto = st.tabs(["Stock Heatmap", "Crypto Heatmap"])
    with stocks:
        st.subheader("S&P 500 Stock Heatmap")
        stock_heatmap()
    with crypto:
        st.subheader("Crypto Heatmap")
        crypto_heatmap()

with world:
    st.subheader("World Market Performance")
    world_map()

with economics:
    st.subheader("Global Economic Calendar")
    economic_calendar()

with signals_tab:
    st.subheader("Proprietary Trading Signals")
    st.warning("DEMO: All signals, timestamps, prices and position sizes are hypothetical.")
    signals = demo_signals()
    a,b,c = st.columns(3)
    a.metric("Total Signals", len(signals))
    b.metric("Long", int((signals["Direction"] == "LONG").sum()))
    c.metric("Short", int((signals["Direction"] == "SHORT").sum()))
    selected = st.selectbox("Instrument", ["All"] + signals["Ticker"].tolist())
    shown = signals if selected == "All" else signals[signals["Ticker"] == selected]
    st.dataframe(shown, hide_index=True, use_container_width=True)

with portfolio_tab:
    st.subheader("Portfolio Performance")
    st.warning("DEMO: Returns are hypothetical. This is not executed trading performance.")
    signals = demo_signals()
    equity = demo_equity(signals)
    dd = equity / equity.cummax() - 1
    daily = equity.pct_change().dropna()
    volatility = float(daily.std())
    sharpe = float(daily.mean() / volatility * np.sqrt(252)) if volatility > 0 else 0.0
    returns = signals["Change vs Entry (%)"]
    weights = signals["Position Size (%)"]
    a,b,c,d = st.columns(4)
    a.metric("Portfolio Value", f"${equity.iloc[-1]:,.2f}")
    b.metric("Total Return", f"{(equity.iloc[-1]/10000-1)*100:.2f}%")
    c.metric("Illustrative Sharpe", f"{sharpe:.2f}")
    d.metric("Illustrative Max Drawdown", f"{dd.min()*100:.2f}%")
    st.line_chart(equity)
    st.area_chart(pd.DataFrame({"Drawdown (%)":dd*100}))
    st.subheader("Aggregate Signal Performance")
    a,b,c = st.columns(3)
    a.metric("Signal Win Rate", f"{(returns > 0).mean()*100:.2f}%")
    b.metric("Average Signal Return", f"{returns.mean():.2f}%")
    c.metric("Weighted Signal Return", f"{np.average(returns,weights=weights):.2f}%")
    st.subheader("Individual Signal Performance")
    st.dataframe(signals, hide_index=True, use_container_width=True)
    st.caption("Illustrative path is generated from simulated final signal returns; no real prices or trades are used.")
