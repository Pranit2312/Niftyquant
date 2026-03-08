import os
import pandas as pd
from datetime import datetime
from portfolio_engine.position_manager import update_positions

LOG_FOLDER = os.path.join(
    os.path.dirname(__file__), "..", "logs"
)

os.makedirs(LOG_FOLDER, exist_ok=True)

capital_file = os.path.join(LOG_FOLDER, "capital.csv")
trade_file = os.path.join(LOG_FOLDER, "trades.csv")

INITIAL_CAPITAL_REFERENCE = 100000


# ------------------------------------
# LOAD LAST CAPITAL
# ------------------------------------

def load_last_capital(default_capital):

    if os.path.exists(capital_file):
        df = pd.read_csv(capital_file)
        if len(df) > 0:
            return float(df["capital"].iloc[-1])

    return default_capital


# ------------------------------------
# EXECUTE PORTFOLIO
# ------------------------------------

def execute(signals, capital):

    data_dict = {}

    for stock in signals:
        path = os.path.join("storage", f"{stock}.csv")
        if os.path.exists(path):
            data_dict[stock] = pd.read_csv(path)

    realized_pnl = update_positions(signals, data_dict, capital)

    capital += realized_pnl

    log_capital(capital)

    return capital


# ------------------------------------
# LOG TRADES
# ------------------------------------

def log_trade(trades):

    if not trades:
        return

    df = pd.DataFrame(trades)

    if os.path.exists(trade_file):
        df.to_csv(trade_file, mode="a", header=False, index=False)
    else:
        df.to_csv(trade_file, index=False)


# ------------------------------------
# LOG CAPITAL
# ------------------------------------

def log_capital(capital):

    df = pd.DataFrame([{
        "date": datetime.now(),
        "capital": capital
    }])

    if os.path.exists(capital_file):
        df.to_csv(capital_file, mode="a", header=False, index=False)
    else:
        df.to_csv(capital_file, index=False)