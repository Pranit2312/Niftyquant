def apply_slippage(price, side):

    slippage_rate = 0.0005  # 0.05%

    if side == "buy":
        return price * (1 + slippage_rate)

    if side == "sell":
        return price * (1 - slippage_rate)

    return price


def brokerage_cost(value):

    brokerage = value * 0.0003

    if brokerage > 20:
        brokerage = 20

    return brokerage