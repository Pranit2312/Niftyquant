import os
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from datetime import datetime

MODEL_FOLDER = os.path.join(
    os.path.dirname(__file__), "..", "models"
)
os.makedirs(MODEL_FOLDER, exist_ok=True)


def get_model_path():
    month_tag = datetime.now().strftime("%Y_%m")
    return os.path.join(MODEL_FOLDER, f"model_{month_tag}.pkl")


def load_or_train(data, features):

    model_path = get_model_path()

    if os.path.exists(model_path):
        print("Loading existing monthly model...")
        return joblib.load(model_path)

    print("Training new monthly model...")

    data = data.dropna()

    X = data[features]
    y = (data["Return"].shift(-1) > 0).astype(int)

    X = X[:-1]
    y = y[:-1]

    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=6,
        random_state=42
    )

    model.fit(X, y)

    joblib.dump(model, model_path)

    print("Model saved:", model_path)

    return model

def should_retrain() :
    model_path = get_model_path()
    return not os.path.exists(model_path)