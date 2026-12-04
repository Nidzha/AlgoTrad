import yfinance as yf
import matplotlib.pyplot as plt
from strategy import check_signal

# 1. Download data & compute 50-day SMA
ticker = "TATASTEEL.NS"
df = yf.download(ticker, start="2025-01-01", interval="1d", multi_level_index=False, progress=False)
df["SMA_50"] = df["Close"].rolling(50).mean()
df = df.dropna()

# 2. Run your strategy and record Buy/Sell points
state = {"in_position": False, "entry_price": 0.0, "recent_high": 0.0, "highest_price": 0.0}
buy_dates, buy_prices = [], []
sell_dates, sell_prices = [], []

for date, row in df.iterrows():
    price = float(row["Close"])
    sma_50 = float(row["SMA_50"])
    signal = check_signal(price, sma_50, state)

    if signal == "BUY":
        state["in_position"] = True
        state["entry_price"] = price
        state["highest_price"] = price
        buy_dates.append(date)
        buy_prices.append(price)

    elif signal in ("SELL_PROFIT", "SELL_LOSS"):
        state["in_position"] = False
        state["recent_high"] = price
        sell_dates.append(date)
        sell_prices.append(price)

# 3. Plot Price, SMA, and Trade Markers
plt.figure(figsize=(12, 6))
plt.plot(df.index, df["Close"], label="Close Price (₹)", color="blue", linewidth=1.3, alpha=0.8)
plt.plot(df.index, df["SMA_50"], label="50-Day SMA", color="orange", linestyle="--", linewidth=1.3)
plt.scatter(buy_dates, buy_prices, marker="^", color="green", s=100, zorder=5, label="BUY")
plt.scatter(sell_dates, sell_prices, marker="v", color="red", s=100, zorder=5, label="SELL")

plt.title(f"{ticker} — Strategy Trades (SMA-50 + 5% Trailing Stop)")
plt.xlabel("Date")
plt.ylabel("Price (₹)")
plt.legend()
plt.grid(True, alpha=0.3)

plt.savefig("chart_trades.png", dpi=150, bbox_inches="tight")
print(f"Saved chart_trades.png! ({len(buy_dates)} buys, {len(sell_dates)} sells)")