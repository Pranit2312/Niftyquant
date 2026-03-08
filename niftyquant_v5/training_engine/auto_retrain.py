import os
import joblib
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestClassifier

MODEL_DIR = "models"
META_FILE = os.path.join(MODEL_DIR, "model_meta.txt")

os.makedirs(MODEL_DIR, exist_ok=True)


def retrain_needed():

    if not os.path.exists(META_FILE):
        return True

    with open(META_FILE, "r") as f:
        last_train = datetime.fromisoformat(f.read())

    if datetime.now() - last_train > timedelta(days=30):
        return True

    return False


def save_train_time():

    with open(META_FILE, "w") as f:
        f.write(datetime.now().isoformat())


def retrain_model(data, features):

    X = data[features]
    y = data["Target"]

    model = RandomForestClassifier(
        n_estimators=300,
        max_depth=6,
        random_state=42
    )

    model.fit(X, y)

    joblib.dump(model, os.path.join(MODEL_DIR, "rf_model.pkl"))

    save_train_time()

    print("Model retrained and saved.")

    return model


def load_model():

    path = os.path.join(MODEL_DIR, "rf_model.pkl")

    if os.path.exists(path):
        return joblib.load(path)

    return None