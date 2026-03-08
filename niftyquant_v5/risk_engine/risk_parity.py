import numpy as np


def volatility_position_adjustment(data):

    returns = data["Return"].dropna()

    if len(returns) < 30:
        return 1

    vol = np.std(returns[-30:])

    if vol == 0:
        return 1

    # target volatility
    target_vol = 0.02

    adjustment = target_vol / vol

    # cap extreme allocations
    adjustment = min(adjustment, 2)

    return adjustment