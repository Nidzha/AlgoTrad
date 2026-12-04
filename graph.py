import yfinance as yf
import matplotlib.pyplot as plt

# 1. Download data
ticker = "TATASTEEL.NS"
df = yf.download(ticker, start="2025-01-01", interval="1d", multi_level_index=False, progress=False)

# 2. Calculate 50-day Moving Average
df["SMA_50"] = df["Close"].rolling(50).mean()

# 3. Plot Price vs. SMA_50
plt.figure(figsize=(12, 6))
plt.plot(df.index, df["Close"], label="Close Price (₹)", color="blue", linewidth=1.5)
plt.plot(df.index, df["SMA_50"], label="50-Day SMA (Trend Filter)", color="orange", linestyle="--", linewidth=1.5)

plt.title(f"{ticker} — Price vs. 50-Day Moving Average")
plt.xlabel("Date")
plt.ylabel("Price (₹)")
plt.legend()
plt.grid(True, alpha=0.3)

# 4. Save as an image you can view right inside Codespaces
plt.savefig("chart.png", dpi=150, bbox_inches="tight")
print("Saved chart.png! Click it in the Explorer sidebar to view.")