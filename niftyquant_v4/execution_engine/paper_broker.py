import json
import os

SIGNAL_FOLDER = "storage/signals"
os.makedirs(SIGNAL_FOLDER, exist_ok=True)

def execute(signals):

    file_path = os.path.join(SIGNAL_FOLDER, "latest_signals.json")

    with open(file_path, "w") as f:
        json.dump(signals, f, indent=4)

    print("Signals saved for execution.")