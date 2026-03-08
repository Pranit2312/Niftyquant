import random

def generate_strategy():

    rules = []

    indicators = ["ma10", "ma30", "momentum10", "volatility20"]

    for _ in range(2):

        a = random.choice(indicators)
        b = random.choice(indicators)

        rules.append((a, b))

    return rules