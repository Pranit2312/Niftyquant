from kiteconnect import KiteConnect
from config import ZERODHA_API_KEY, ZERODHA_ACCESS_TOKEN


def get_kite():

    kite = KiteConnect(api_key=ZERODHA_API_KEY)
    kite.set_access_token(ZERODHA_ACCESS_TOKEN)

    return kite


def place_order(stock, size):

    kite = get_kite()

    qty = int(size * 100)  # example position scaling

    if qty <= 0:
        return

    try:

        kite.place_order(
            tradingsymbol=stock.replace(".NS", ""),
            exchange="NSE",
            transaction_type="BUY",
            quantity=qty,
            order_type="MARKET",
            product="CNC",
            variety="regular"
        )

        print(f"ZERODHA ORDER PLACED: {stock} qty={qty}")

    except Exception as e:

        print("ZERODHA ORDER FAILED:", e)