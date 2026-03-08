import yfinance as yf
import pandas as pd
import numpy as np
import joblib
import os
import sys

from tensorflow.keras.models import load_model

# Add parent directory to path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(BASE_DIR)

from features import create_features


print("\n=========== NIFTYQUANT FINAL ENGINE ===========\n")


####################################
# LOAD MODELS
####################################

ml_model = joblib.load(os.path.join(BASE_DIR,"models","best_model.pkl"))

scaler = joblib.load(os.path.join(BASE_DIR,"models","scaler.pkl"))

lstm_model = load_model(
    os.path.join(BASE_DIR,"models","lstm_model.h5"),
    compile=False
)



####################################
# ML PROBABILITY ENGINE
####################################

stock = "RELIANCE.NS"

print("Downloading Stock Data...")

df = yf.download(stock,start="2015-01-01",progress=False)

df.reset_index(inplace=True)


temp_path = os.path.join(BASE_DIR,"data","temp.csv")

df.to_csv(temp_path,index=False)

data = create_features(temp_path)


features=[

'RSI',
'EMA20',
'EMA50',
'SMA20',
'MACD',
'MACD_signal',
'BB_high',
'BB_low',
'Volatility'

]


X=data[features]

latest=scaler.transform(X.iloc[-1:])

ml_prob=float(
ml_model.predict_proba(latest)[0][1]
)

price=float(
data['Close'].iloc[-1]
)



####################################
# LSTM ENGINE
####################################

print("Running LSTM Model...")

# Load LSTM scaler
lstm_scaler = joblib.load(
    os.path.join(BASE_DIR,"models","lstm_scaler.pkl")
)

# Close prices
close_prices = data['Close'].values.reshape(-1,1)

scaled = lstm_scaler.transform(close_prices)

seq_length = 60

sequence = scaled[-seq_length:]

sequence = sequence.reshape(1,seq_length,1)

pred_scaled = float(
lstm_model.predict(sequence)[0][0]
)

last_scaled = float(
scaled[-1][0]
)

# Convert prediction into probability
diff = pred_scaled - last_scaled

# Smooth probability
lstm_prob = 1/(1+np.exp(-10*diff))



####################################
# MACRO ENGINE
####################################

print("Running Macro Engine...")

assets={

"NIFTY":"^NSEI",
"SP500":"^GSPC",
"GOLD":"GC=F"

}


series=[]


for name,ticker in assets.items():

    df=yf.download(ticker,start="2015-01-01",progress=False)

    df=df[['Close']]

    df.columns=[name]

    series.append(df)



macro_df=pd.concat(series,axis=1)

macro_df.dropna(inplace=True)


macro_returns=macro_df.pct_change().dropna()


corr_sp500=float(
macro_returns['NIFTY'].rolling(60).corr(
macro_returns['SP500']
).iloc[-1]
)


corr_gold=float(
macro_returns['NIFTY'].rolling(60).corr(
macro_returns['GOLD']
).iloc[-1]
)


volatility=float(
macro_returns['NIFTY'].rolling(30).std().iloc[-1]
)



####################################
# MACRO SCORE
####################################

macro_score=0


if corr_sp500>0.5:
    macro_score+=0.4


if corr_gold<0:
    macro_score+=0.3


if volatility<0.015:
    macro_score+=0.3



####################################
# MACRO REGIME
####################################

if macro_score>0.6:

    regime="RISK ON"

elif macro_score<0.4:

    regime="RISK OFF"

else:

    regime="NEUTRAL"



####################################
# FINAL QUANT SCORE
####################################

final_score=(
0.4*ml_prob +
0.4*lstm_prob +
0.2*macro_score
)



####################################
# SIGNAL
####################################

if final_score>0.65:

    signal="STRONG BUY"

elif final_score>0.55:

    signal="BUY"

elif final_score<0.35:

    signal="STRONG SELL"

elif final_score<0.45:

    signal="SELL"

else:

    signal="HOLD"



####################################
# POSITION SIZE
####################################

if regime=="RISK ON":

    position="LARGE"

elif regime=="NEUTRAL":

    position="MEDIUM"

else:

    position="SMALL"



####################################
# OUTPUT
####################################

print("\nStock:",stock)

print("Price:",round(price,2))


print("\n------ MODEL OUTPUTS ------")

print("ML Probability:",round(ml_prob,3))

print("LSTM Probability:",round(lstm_prob,3))

print("Macro Score:",round(macro_score,2))

print("Macro Regime:",regime)



print("\n------ FINAL DECISION ------")

print("Final Score:",round(final_score,3))

print("Signal:",signal)

print("Position Size:",position)


print("\n======================================\n")