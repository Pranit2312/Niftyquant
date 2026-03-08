from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
import numpy as np


def train_ensemble(data, features):

    X = data[features]
    y = data["Target"]

    # -------------------------
    # Random Forest
    # -------------------------

    rf = RandomForestClassifier(
        n_estimators=200,
        max_depth=6,
        random_state=42
    )

    rf.fit(X, y)

    # -------------------------
    # XGBoost
    # -------------------------

    xgb = XGBClassifier(
        n_estimators=200,
        max_depth=4,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8
    )

    xgb.fit(X, y)

    return rf, xgb


def ensemble_probability(data, rf, xgb, features):

    X = data[features].iloc[-1:]

    rf_prob = rf.predict_proba(X)[0][1]
    xgb_prob = xgb.predict_proba(X)[0][1]

    final_prob = 0.5 * rf_prob + 0.5 * xgb_prob

    return final_prob