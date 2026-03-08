import argparse
import os
import pandas as pd
import logging
import traceback

from config import INITIAL_CAPITAL, STOCKS, FEATURES, BROKER
from risk_engine.position_sizer import position_size
from execution_engine.paper_executor import execute, load_last_capital
from portfolio_engine.correlation_filter import correlation_ok
from portfolio_engine.regime_engine import market_regime
from analytics_engine.performance_tracker import generate_report
from risk_engine.risk_parity import volatility_position_adjustment
from execution_engine.order_manager import validate_order, record_order
from execution_engine.zerodha_executor import place_order
from portfolio_engine.regime_strategy_router import select_strategy
from strategy_engine.momentum_strategy import momentum_signal
from strategy_engine.mean_reversion import mean_reversion_signal
from training_engine.auto_retrain import retrain_model, retrain_needed, load_model


# ---------------------------
# MODE SELECTOR
# ---------------------------

parser = argparse.ArgumentParser()

parser.add_argument(
    "--mode",
    type=str,
    default="daily",
    choices=["daily", "intraday", "hybrid"]
)

args = parser.parse_args()
MODE = args.mode

print("===== NIFTYQUANT V5 PRODUCTION SYSTEM =====")
print("Running Mode:", MODE)


# ---------------------------
# LOGGING
# ---------------------------

os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    filename="logs/system.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logging.info("System started")


# ---------------------------
# LOAD CAPITAL
# ---------------------------

capital = load_last_capital(INITIAL_CAPITAL)


# ---------------------------
# CORE TRADING CYCLE
# ---------------------------

def run_cycle():

    global capital

    regime = market_regime()

    print("Market Regime:", regime)
    print("Starting Capital:", capital)

    signals_today = {}
    current_exposure = 0

    data_dict = {}

    # ---------------------------
    # MODEL PREPARATION
    # ---------------------------

    model = None

    if retrain_needed():

        print("Retraining model...")

        # use first stock dataset for training
        for s in STOCKS:
            path = os.path.join("storage", f"{s}.csv")
            if os.path.exists(path):
                df = pd.read_csv(path)
                model = retrain_model(df, FEATURES)
                break

    else:

        model = load_model()

    # ---------------------------
    # LOOP THROUGH STOCKS
    # ---------------------------

    for stock in STOCKS:

        try:

            # ---------------------------
            # DATA FETCH
            # ---------------------------

            if MODE == "intraday":

                from data_engine.intraday_fetcher import fetch_intraday
                data = fetch_intraday(stock)

            else:

                path = os.path.join("storage", f"{stock}.csv")

                if not os.path.exists(path):
                    continue

                data = pd.read_csv(path)

            if len(data) < 100:
                continue

            data_dict[stock] = data

            # ---------------------------
            # FEATURE VALIDATION
            # ---------------------------

            missing = [f for f in FEATURES if f not in data.columns]

            if missing:
                continue

            if "Return" not in data.columns:
                continue

            # ---------------------------
            # STRATEGY SELECTION
            # ---------------------------

            strategy = select_strategy(regime)

            if strategy == "ml":

                if model is None:
                    continue

                X = data[FEATURES].iloc[-1:]
                win_prob = model.predict_proba(X)[0][1]

            elif strategy == "momentum":

                win_prob = momentum_signal(data)

            elif strategy == "mean_reversion":

                win_prob = mean_reversion_signal(data)

            else:

                win_prob = 0.5

            # ---------------------------
            # POSITION SIZING
            # ---------------------------

            size = position_size(win_prob, current_exposure)

            if regime == "bull":
                size *= 1.2

            elif regime == "sideways":
                size *= 0.8

            elif regime == "high_vol":
                size *= 0.5

            vol_adj = volatility_position_adjustment(data)

            size *= vol_adj

            if current_exposure + size > 0.5:
                continue

            # ---------------------------
            # CORRELATION FILTER
            # ---------------------------

            if not correlation_ok(stock, data_dict):
                continue

            # ---------------------------
            # OMS
            # ---------------------------

            if validate_order(stock, size):

                record_order(stock, size)

                signals_today[stock] = {"size": size}

                current_exposure += size

        except Exception as e:

            logging.error(str(e))
            logging.error(traceback.format_exc())

            continue


    # ---------------------------
    # EXECUTION
    # ---------------------------

    if BROKER == "paper":

        capital = execute(signals_today, capital)

    else:

        for stock, info in signals_today.items():

            place_order(stock, info["size"])

    print("Updated Capital:", capital)

    logging.info(f"Capital updated {capital}")

    generate_report()


# ---------------------------
# MODE EXECUTION
# ---------------------------

if MODE == "intraday":

    from intraday_engine.live_loop import run_live_trading

    print("🔁 Intraday Engine Started")

    run_live_trading(run_cycle, 900)

else:

    run_cycle()