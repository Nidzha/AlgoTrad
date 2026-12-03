import yfinance as yf
import pandas as pd

# ==========================================
# 1. THE BRAIN (Modular Strategy Function)
# ==========================================
def check_signal(price, state, target_pct=0.05, stop_loss_pct=0.03, dip_pct=0.02):
    """
    The sticky-note rules:
    - If holding cash: wait for a 2% dip from the recent high, then BUY.
    - If holding stock: SELL at +5% profit or -3% stop-loss.
    """
    if not state["in_position"]:
        # Track the highest price seen while waiting to buy
        if price > state["recent_high"]:
            state["recent_high"] = price
        
        # Buy if price dips 2% below recent high
        if price <= state["recent_high"] * (1 - dip_pct):
            return "BUY"
        return "HOLD"

    # Calculate profit/loss percentage
    pct_change = (price - state["entry_price"]) / state["entry_price"]

    if pct_change >= target_pct:
        return "SELL_PROFIT"
    elif pct_change <= -stop_loss_pct:
        return "SELL_LOSS"
    
    return "HOLD"


# ==========================================
# 2. THE BACKTESTER (Time Machine)
# ==========================================
def run_backtest(ticker="TATASTEEL.NS", start_date="2025-01-01", starting_cash=10000):
    print(f"Downloading data for {ticker}...")
    df = yf.download(ticker, start=start_date, interval="1d", progress=False)
    
    # Fix MultiIndex columns returned by newer yfinance versions
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.droplevel(1)

    cash = starting_cash
    shares = 0
    fee_rate = 0.001  # 0.1% estimated brokerage + taxes per trade
    wins, losses = 0, 0

    # The robot's memory
    state = {"in_position": False, "entry_price": 0.0, "recent_high": 0.0}

    # Replay history one day at a time
    for date, row in df.iterrows():
        price = float(row["Close"])
        signal = check_signal(price, state)

        if signal == "BUY":
            shares = int(cash // (price * (1 + fee_rate)))
            if shares > 0:
                cost = shares * price * (1 + fee_rate)
                cash -= cost
                state["in_position"] = True
                state["entry_price"] = price
                print(f"{date.date()} | BUY  {shares} shares @ ₹{price:.2f}")

        elif signal in ("SELL_PROFIT", "SELL_LOSS"):
            revenue = shares * price * (1 - fee_rate)
            cash += revenue
            shares = 0
            state["in_position"] = False
            state["recent_high"] = price  # Reset peak for the next dip

            if signal == "SELL_PROFIT":
                wins += 1
                print(f"{date.date()} | SELL (PROFIT) @ ₹{price:.2f} | Cash: ₹{cash:.2f}")
            else:
                losses += 1
                print(f"{date.date()} | SELL (LOSS)   @ ₹{price:.2f} | Cash: ₹{cash:.2f}")

    # Final portfolio value (cash + any stock still held on the last day)
    final_value = cash + (shares * float(df["Close"].iloc[-1]))
    profit = final_value - starting_cash
    profit_pct = (profit / starting_cash) * 100

    print("\n" + "=" * 40)
    print(f"Starting Cash: ₹{starting_cash:.2f}")
    print(f"Final Value:   ₹{final_value:.2f} ({profit_pct:+.2f}%)")
    print(f"Total Trades:  {wins + losses} (Wins: {wins}, Losses: {losses})")
    print("=" * 40)

if __name__ == "__main__":
    run_backtest()