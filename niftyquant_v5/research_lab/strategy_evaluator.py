import numpy as np

def evaluate_strategy(df, rules):

    signals = []

    for i in range(len(df)):

        valid = True

        for a,b in rules:

            if df[a].iloc[i] <= df[b].iloc[i]:
                valid = False
                break

        signals.append(1 if valid else 0)

    returns = df["Return"].values

    capital = 1

    for s,r in zip(signals, returns):

        capital *= (1 + s*r)

    return capital