import numpy as np
from numba import njit

@njit
def fast_backtest(returns, signals):

    capital = 1.0

    for i in range(len(returns)):

        capital *= (1 + signals[i] * returns[i])

    return capital