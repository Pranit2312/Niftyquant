import pandas as pd

def generate_signals(data, model, features):

    latest = data.iloc[-1]

    X = pd.DataFrame([latest[features]], columns=features)
    prob = model.predict_proba(X)[0][1]

    if prob > 0.6:
        return 1
    elif prob < 0.4:
        return -1
    else:
        return 0