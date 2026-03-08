import yfinance as yf
import numpy as np


def market_regime():

    try:

        data = yf.download("^NSEI", period="6mo", progress=False)

        close = data["Close"]

        returns = close.pct_change().dropna()

        vol = np.std(returns[-20:])

        trend = close.iloc[-1] > close.rolling(50).mean().iloc[-1]

        # Regime classification

        if vol > 0.025:
            return "high_vol"

        if trend:
            return "bull"

        return "sideways"

    except:
        return "unknown"