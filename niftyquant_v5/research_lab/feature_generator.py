import pandas as pd

def generate_features(df):

    features = {}

    close = df["Close"]

    features["ma10"] = close.rolling(10).mean()
    features["ma30"] = close.rolling(30).mean()

    features["momentum10"] = close / close.shift(10)

    features["volatility20"] = close.pct_change().rolling(20).std()

    return pd.DataFrame(features)