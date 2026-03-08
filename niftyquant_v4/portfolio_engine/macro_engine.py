import yfinance as yf
import numpy as np

def macro_exposure():

    df = yf.download("^NSEI", period="6mo", progress=False)

    if df.empty:
        return 0.6  # fallback if download fails

    close = df["Close"]

    returns = close.pct_change()

    vol_series = returns.rolling(20).std()

    vol_series = vol_series.dropna()

    if len(vol_series) == 0:
        return 0.6

    vol = vol_series.iloc[-1].item()

    if vol < 0.015:
        return 1.0
    elif vol < 0.03:
        return 0.6
    else:
        return 0.3