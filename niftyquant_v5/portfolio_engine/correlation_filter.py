import os
import pandas as pd
import numpy as np
from portfolio_engine.position_manager import load_positions


def correlation_ok(stock, data_dict, threshold=0.75):

    positions = load_positions()

    if len(positions) == 0:
        return True

    new_returns = data_dict[stock]["Return"].dropna()

    for held_stock in positions:

        if held_stock not in data_dict:
            continue

        held_returns = data_dict[held_stock]["Return"].dropna()

        min_len = min(len(new_returns), len(held_returns))

        if min_len < 30:
            continue

        corr = np.corrcoef(
            new_returns[-min_len:],
            held_returns[-min_len:]
        )[0, 1]

        if corr > threshold:
            print(f"SKIP {stock} (correlated with {held_stock} corr={corr:.2f})")
            return False

    return True