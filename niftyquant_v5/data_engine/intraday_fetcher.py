import yfinance as yf
import pandas as pd
from feature_engine.feature_builder import build_features_from_df

def fetch_intraday(stock):

    df = yf.download(
        stock,
        period="5d",
        interval="15m",
        progress=False
    )

    df.reset_index(inplace=True)

    # Add Return column
    df["Return"] = df["Close"].pct_change()

    # Apply feature builder
    df = build_features_from_df(df, stock)

    return df