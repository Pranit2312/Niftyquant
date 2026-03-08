import json
import os

LIB_FILE = os.path.join(
    os.path.dirname(__file__),
    "strategies.json"
)

def load_strategies():

    if not os.path.exists(LIB_FILE):
        return []

    with open(LIB_FILE, "r") as f:
        return json.load(f)


def rank_strategies():

    strategies = load_strategies()

    if not strategies:
        return []

    ranked = sorted(
        strategies,
        key=lambda x: x["score"],
        reverse=True
    )

    return ranked


def select_top_strategies(n=10):

    ranked = rank_strategies()

    return ranked[:n]