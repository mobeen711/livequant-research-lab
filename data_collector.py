import pandas as pd
import yfinance as yf
from datetime import datetime, timezone

# Read our stock universe
stocks = pd.read_csv("stocks.csv")

tickers = stocks["ticker"].dropna().unique()

results = []

for ticker in tickers:
    try:
        stock = yf.Ticker(ticker)
        history = stock.history(period="3mo")

        if history.empty:
            print(f"No data found: {ticker}")
            continue

        results.append({
            "ticker": ticker,
            "last_close": history["Close"].iloc[-1],
            "volume": history["Volume"].iloc[-1],
            "sma_20": history["Close"].rolling(20).mean().iloc[-1],
            "sma_50": history["Close"].rolling(50).mean().iloc[-1],
            "last_updated": datetime.now(
                timezone.utc
            ).isoformat()
        })

        print(f"Processed: {ticker}")

    except Exception as e:
        print(f"Error processing {ticker}: {e}")

df = pd.DataFrame(results)

df.to_csv("research_data.csv", index=False)

print(f"Successfully processed {len(df)} stocks.")
