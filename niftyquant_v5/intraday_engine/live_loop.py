import time
import datetime


def run_live_trading(cycle_function, interval_seconds=900):
    """
    Runs trading cycle every N seconds
    Default = 900 sec (15 min)
    """

    print("🔁 Live Intraday Engine Started")

    while True:

        now = datetime.datetime.now()
        print(f"\nRunning Cycle at {now}")

        try:
            cycle_function()
        except Exception as e:
            print("Error in live cycle:", e)

        print(f"Sleeping for {interval_seconds} seconds...")
        time.sleep(interval_seconds)