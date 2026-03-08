from config import STOCKS
from data_engine.live_data_fetcher import update_data
from feature_engine.feature_builder import build_features_from_df
from training_engine.walkforward_trainer import train_model
from portfolio_engine.signal_generator import generate_signals
from portfolio_engine.macro_engine import macro_exposure
from execution_engine.paper_broker import execute

FEATURES = [
'RSI','EMA20','EMA50','SMA20',
'MACD','MACD_signal','BB_high',
'BB_low','Volatility'
]

signals_today = {}

print("===== NIFTYQUANT v4 LIVE SYSTEM =====")

exposure = macro_exposure()

for stock in STOCKS:

    df = update_data(stock)

    from feature_engine.feature_builder import build_features_from_df

    data = build_features_from_df(df,stock)

    if data is None or len(data)<200 :
        print(f"Not enough data for {stock},skipping.")
        continue

    model = train_model(data, FEATURES)

    signal = generate_signals(data, model, FEATURES)

    signals_today[stock] = {
        "signal": signal,
        "macro_exposure": exposure
    }

execute(signals_today)