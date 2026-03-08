import os
import pandas as pd

LOG_FOLDER = os.path.join(
    os.path.dirname(__file__), "..", "logs"
)

trade_file = os.path.join(LOG_FOLDER, "trades.csv")


def estimate_kelly():
    """
    Estimate Kelly fraction from historical trade performance
    """

    if not os.path.exists(trade_file):
        return 0.05  # Conservative default

    df = pd.read_csv(trade_file)

    if len(df) < 30:
        return 0.05

    wins = df[df["return"] > 0]
    losses = df[df["return"] <= 0]

    win_rate = len(wins) / len(df)

    avg_win = wins["return"].mean() if len(wins) > 0 else 0
    avg_loss = abs(losses["return"].mean()) if len(losses) > 0 else 0

    if avg_loss == 0:
        return 0.05

    reward_risk = avg_win / avg_loss

    edge = win_rate * reward_risk - (1 - win_rate)

    if reward_risk == 0:
        return 0.05

    kelly = edge / reward_risk

    if kelly < 0:
        return 0

    # Half Kelly + cap
    return min(kelly * 0.5, 0.25)