import numpy as np

def mean_reversion_signal(data):

    close = data["Close"]

    mean = close.rolling(20).mean()

    std = close.rolling(20).std()

    z = (close.iloc[-1] - mean.iloc[-1]) / std.iloc[-1]

    if z < -1:
        return 0.75

    if z > 1:
        return 0.25

    return 0.5