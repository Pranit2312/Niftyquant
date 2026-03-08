import yfinance as yf
import os
import pandas as pd
from config import START_DATE

DATA_FOLDER = os.path.join(
    os.path.dirname(__file__),
    "..",
    "storage"
)
os.makedirs(DATA_FOLDER, exist_ok=True)

def update_data(stock):

    file_path = os.path.join(DATA_FOLDER, f"{stock}.csv")

    if os.path.exists(file_path):

        old = pd.read_csv(file_path)

        # ✅ FIX: Ensure Date column is datetime
        old["Date"] = pd.to_datetime(old["Date"], errors="coerce")

        last_date = old["Date"].max()

        if pd.isna(last_date):
            last_date = START_DATE

        df = yf.download(stock, start=last_date, progress=False)
        df.reset_index(inplace=True)

        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

        new_df = pd.concat([old, df]).drop_duplicates(subset="Date")

    else:

        new_df = yf.download(stock, start=START_DATE, progress=False)
        new_df.reset_index(inplace=True)

        new_df["Date"] = pd.to_datetime(new_df["Date"], errors="coerce")

    new_df.sort_values("Date", inplace=True)

    new_df.to_csv(file_path, index=False)

    return new_df