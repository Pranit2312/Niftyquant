def vwap_signal(data):

    price = data["Close"]

    volume = data["Volume"]

    vwap = (price * volume).cumsum() / volume.cumsum()

    if price.iloc[-1] < vwap.iloc[-1]:
        return 0.7

    return 0.3