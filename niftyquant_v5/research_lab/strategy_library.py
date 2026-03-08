import json
import os

BASE_DIR = os.path.dirname(__file__)

LIB_FILE = os.path.join(BASE_DIR, "strategies.json")


def save_strategy(strategy, score):

    data = []

    if os.path.exists(LIB_FILE):

        with open(LIB_FILE, "r") as f:
            try:
                data = json.load(f)
            except:
                data = []

    data.append({
        "rules": strategy,
        "score": float(score)
    })

    with open(LIB_FILE, "w") as f:
        json.dump(data, f, indent=4)

    print("Saved strategy with score:", score)