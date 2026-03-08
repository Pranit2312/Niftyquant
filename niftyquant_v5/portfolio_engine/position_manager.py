import os
import json

from execution_engine.market_costs import apply_slippage, brokerage_cost

STOP_LOSS = 0.03
TAKE_PROFIT = 0.06

BASE_DIR = os.path.dirname(__file__)

POSITIONS_FILE = os.path.join(
    BASE_DIR,
    "..",
    "storage",
    "positions.json"
)

# Ensure storage folder exists
os.makedirs(os.path.dirname(POSITIONS_FILE), exist_ok=True)


# --------------------------------
# LOAD POSITIONS
# --------------------------------

def load_positions():

    if not os.path.exists(POSITIONS_FILE):

        with open(POSITIONS_FILE, "w") as f:
            json.dump({}, f)

        return {}

    with open(POSITIONS_FILE, "r") as f:
        return json.load(f)


# --------------------------------
# SAVE POSITIONS
# --------------------------------

def save_positions(positions):

    with open(POSITIONS_FILE, "w") as f:
        json.dump(positions, f, indent=4)


# --------------------------------
# POSITION UPDATE ENGINE
# --------------------------------

def update_positions(signals, data_dict, capital):

    positions = load_positions()

    realized_pnl = 0

    for stock, info in signals.items():

        size = info["size"]

        if stock not in data_dict:
            continue

        df = data_dict[stock]

        if "Close" not in df.columns or len(df) == 0:
            continue

        market_price = float(df["Close"].iloc[-1])

        # -----------------------
        # ENTRY
        # -----------------------

        if size > 0 and stock not in positions:

            price = apply_slippage(market_price, "buy")

            allocation = capital * size

            qty = allocation / price

            positions[stock] = {
                "entry_price": price,
                "qty": qty
            }

            print(f"OPEN {stock} qty={qty:.2f} price={price:.2f}")

        # -----------------------
        # EXIT LOGIC
        # -----------------------

        elif stock in positions:

            entry_price = positions[stock]["entry_price"]
            qty = positions[stock]["qty"]

            price = apply_slippage(market_price, "sell")

            pnl_pct = (price - entry_price) / entry_price

            exit_trade = False

            # STOP LOSS
            if pnl_pct <= -STOP_LOSS:
                print(f"STOP LOSS triggered for {stock}")
                exit_trade = True

            # TAKE PROFIT
            elif pnl_pct >= TAKE_PROFIT:
                print(f"TAKE PROFIT triggered for {stock}")
                exit_trade = True

            # SIGNAL EXIT
            elif size == 0:
                print(f"SIGNAL EXIT {stock}")
                exit_trade = True

            if exit_trade:

                pnl = (price - entry_price) * qty

                trade_value = price * qty
                cost = brokerage_cost(trade_value)

                pnl -= cost

                realized_pnl += pnl

                print(f"CLOSE {stock} PnL={pnl:.2f}")

                del positions[stock]

    save_positions(positions)

    return realized_pnl