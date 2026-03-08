def generate_signal(data, model, features):

    latest = data.iloc[-1:]

    prob = model.predict_proba(latest[features])[:,1][0]

    return prob