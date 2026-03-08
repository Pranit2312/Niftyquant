import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from config import SEQ_LEN

def train_model(data, features):

    split = int(len(data)*0.7)

    train = data.iloc[:split]
    test = data.iloc[split:]

    X_train = train[features]
    y_train = (train["Return"].shift(-1) > 0).astype(int)

    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=6,
        random_state=42
    )

    model.fit(X_train, y_train)

    return model