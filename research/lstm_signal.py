import numpy as np
import pandas as pd
import yfinance as yf

from tensorflow.keras.models import load_model
import joblib

print("\n===== LSTM Trading Signal =====\n")

# Load model

model = load_model("../models/lstm_model.h5", compile=False)

scaler = joblib.load("../models/lstm_scaler.pkl")


# Download data

stock="RELIANCE.NS"

df=yf.download(stock,start="2015-01-01")

df.reset_index(inplace=True)


# Scale prices

scaled=scaler.transform(df[['Close']])


# Last 60 days window

window=60

X=scaled[-window:]

X=X.reshape(1,window,1)


# Prediction

pred=model.predict(X)[0][0]

last_price=float(df['Close'].iloc[-1])


# Probability approximation

prob_up=float(pred/np.max(scaled))


# Signal

if prob_up>0.55:
    signal="BUY"

elif prob_up<0.45:
    signal="SELL"

else:
    signal="HOLD"


print("Stock:",stock)
print("Price:",round(last_price,2))
print("Probability Up:",round(prob_up,3))
print("Signal:",signal)