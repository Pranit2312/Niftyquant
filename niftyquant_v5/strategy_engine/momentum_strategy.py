import numpy as np

def momentum_signal(data) :

    close = data["Close"]

    ma20 = close.rolling(20).mean()
    ma50 = close.rolling(50).mean()

    if ma20.iloc[-1] > ma50.iloc[-1] :
        return 0.7
    
    return 0.3