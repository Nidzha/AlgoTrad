# strategy.py — Fixed with Trend Filter + Trailing Stop-Loss

def check_signal(price, sma_50, state, trailing_stop_pct=0.05, dip_pct=0.02):
    """
    - Buy only in an uptrend (price > 50-day average) on a 2% dip.
    - No profit cap: trail the peak price and sell if it drops 5% from the high.
    """
    if not state["in_position"]:
        # Rule 1: Trend Filter — stay in cash during downtrends
        if price < sma_50:
            state["recent_high"] = price
            return "HOLD"

        if price > state["recent_high"]:
            state["recent_high"] = price

        if price <= state["recent_high"] * (1 - dip_pct):
            return "BUY"
        return "HOLD"

    # Rule 2: Trailing Stop-Loss — update the highest price seen since buying
    if price > state["highest_price"]:
        state["highest_price"] = price

    # Sell if price drops 5% below the peak
    if price <= state["highest_price"] * (1 - trailing_stop_pct):
        if price > state["entry_price"]:
            return "SELL_PROFIT"
        return "SELL_LOSS"

    return "HOLD"