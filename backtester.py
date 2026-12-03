# backtester.py — THE TIME MACHINE (Imports logic + Buy & Hold + Max Drawdown)

import yfinance as yf
import pandas as pd
from strategy import check_signal


def run_backtest(ticker="TATASTEEL.NS", start_date="2025-01-01", starting_cash=10000):
    print(f"Downloading data for {ticker}...")
    df = yf.download(ticker, start=start_date, interval="1d", progress=False)
    
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.droplevel(1)

    cash = starting_cash
    shares = 0
    fee_rate = 0.001  # 0.1% estimated brokerage + taxes per trade
    wins, losses = 0, 0

    peak_value = starting_cash
    max_drawdown = 0.0

    state = {"in_position": False, "entry_price": 0.0, "recent_high": 0.0}

    for date, row in df.iterrows():
        price = float(row["Close"])
        signal = check_signal(price, state)

        if signal == "BUY":
            shares = int(cash // (price * (1 + fee_rate)))
            if shares > 0:
                cash -= shares * price * (1 + fee_rate)
                state["in_position"] = True
                state["entry_price"] = price

        elif signal in ("SELL_PROFIT", "SELL_LOSS"):
            cash += shares * price * (1 - fee_rate)
            shares = 0
            state["in_position"] = False
            state["recent_high"] = price
            if signal == "SELL_PROFIT":
                wins += 1
            else:
                losses += 1

        # Track daily portfolio value & Max Drawdown
        current_value = cash + (shares * price)
        if current_value > peak_value:
            peak_value = current_value
        drawdown = (peak_value - current_value) / peak_value
        if drawdown > max_drawdown:
            max_drawdown = drawdown

    # Final Bot Performance
    final_price = float(df["Close"].iloc[-1])
    first_price = float(df["Close"].iloc[0])
    final_value = cash + (shares * final_price)
    bot_return_pct = ((final_value - starting_cash) / starting_cash) * 100

    # Buy & Hold Benchmark
    bh_shares = int(starting_cash // (first_price * (1 + fee_rate)))
    bh_leftover_cash = starting_cash - (bh_shares * first_price * (1 + fee_rate))
    bh_final_value = bh_leftover_cash + (bh_shares * final_price)
    bh_return_pct = ((bh_final_value - starting_cash) / starting_cash) * 100

    beat_market = bot_return_pct > bh_return_pct
    win_rate = (wins / (wins + losses) * 100) if (wins + losses) > 0 else 0

    print("\n" + "=" * 45)
    print(f"REPORT FOR: {ticker}")
    print("=" * 45)
    print(f"Bot Final Value:     ₹{final_value:.2f} ({bot_return_pct:+.2f}%)")
    print(f"Buy & Hold Value:    ₹{bh_final_value:.2f} ({bh_return_pct:+.2f}%)")
    print(f"Beat Buy & Hold?:    {'YES' if beat_market else 'NO'}")
    print("-" * 45)
    print(f"Total Trades:        {wins + losses} (Win Rate: {win_rate:.1f}%)")
    print(f"Max Drawdown:       -{max_drawdown * 100:.2f}% (Worst drop from peak)")
    print("=" * 45)


if __name__ == "__main__":
    stocks = ["TATASTEEL.NS", "RELIANCE.NS", "INFY.NS", "SBIN.NS"]
    for stock in stocks:
        run_backtest(ticker=stock)