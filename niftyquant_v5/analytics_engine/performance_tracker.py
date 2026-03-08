import os
import pandas as pd
import numpy as np

LOG_FOLDER = os.path.join(
    os.path.dirname(__file__), "..", "logs"
)

capital_file = os.path.join(LOG_FOLDER, "capital.csv")


def generate_report():

    if not os.path.exists(capital_file):
        print("No capital log found.")
        return

    df = pd.read_csv(capital_file)

    df["capital"] = df["capital"].astype(float)

    equity = df["capital"].values

    if len(equity) < 2:
        print("Not enough data.")
        return

    daily_returns = pd.Series(equity).pct_change().dropna()

    years = len(equity) / 252

    cagr = (equity[-1] / equity[0])**(1/years) - 1 if years > 0 else 0

    sharpe = 0
    if daily_returns.std() != 0:
        sharpe = np.sqrt(252) * daily_returns.mean() / daily_returns.std()

    drawdown = equity / np.maximum.accumulate(equity) - 1

    print("\n===== PERFORMANCE REPORT =====\n")
    print("Final Capital:", round(equity[-1],2))
    print("CAGR:", round(cagr*100,2), "%")
    print("Sharpe:", round(sharpe,2))
    print("Max Drawdown:", round(drawdown.min()*100,2), "%")