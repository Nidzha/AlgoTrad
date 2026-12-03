# strategy.py — THE BRAIN (Pure trading logic)

def check_signal(price, state, target_pct=0.05, stop_loss_pct=0.03, dip_pct=0.02):
    """
    - If holding cash: wait for a 2% dip from the recent high, then BUY.
    - If holding stock: SELL at +5% profit or -3% stop-loss.
    """
    if not state["in_position"]:
        if price > state["recent_high"]:
            state["recent_high"] = price
        
        if price <= state["recent_high"] * (1 - dip_pct):
            return "BUY"
        return "HOLD"

    pct_change = (price - state["entry_price"]) / state["entry_price"]

    if pct_change >= target_pct:
        return "SELL_PROFIT"
    elif pct_change <= -stop_loss_pct:
        return "SELL_LOSS"
    
    return "HOLD"