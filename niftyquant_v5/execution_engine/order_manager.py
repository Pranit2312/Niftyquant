import json
import os

BASE_DIR = os.path.dirname(__file__)

ORDER_FILE = os.path.join(
    BASE_DIR,
    "..",
    "storage",
    "orders.json"
)

os.makedirs(os.path.dirname(ORDER_FILE), exist_ok=True)


def load_orders():

    if not os.path.exists(ORDER_FILE):

        with open(ORDER_FILE, "w") as f:
            json.dump({}, f)

        return {}

    with open(ORDER_FILE, "r") as f:
        return json.load(f)


def save_orders(orders):

    with open(ORDER_FILE, "w") as f:
        json.dump(orders, f, indent=4)


def validate_order(stock, size):

    orders = load_orders()

    # prevent duplicate orders
    if stock in orders:

        existing = orders[stock]

        if existing["size"] == size:
            return False

    return True


def record_order(stock, size):

    orders = load_orders()

    orders[stock] = {
        "size": size
    }

    save_orders(orders)