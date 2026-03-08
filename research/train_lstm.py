import pandas as pd
import numpy as np
import yfinance as yf

from sklearn.preprocessing import MinMaxScaler

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout

import joblib


# =====================
# Download Data
# =====================

print("Downloading Data...")

df = yf.download("RELIANCE.NS",start="2010-01-01")

df.reset_index(inplace=True)

df['Return']=df['Close'].pct_change()

df.dropna(inplace=True)


# =====================
# Scaling
# =====================

scaler = MinMaxScaler()

data_scaled = scaler.fit_transform(df[['Close']])


# =====================
# Sequence Creation
# =====================

X=[]
y=[]

window=60

for i in range(window,len(data_scaled)):

    X.append(data_scaled[i-window:i])

    y.append(data_scaled[i])


X=np.array(X)
y=np.array(y)


# =====================
# Train Test Split
# =====================

split=int(0.8*len(X))

X_train=X[:split]
X_test=X[split:]

y_train=y[:split]
y_test=y[split:]


# =====================
# LSTM Model
# =====================

model=Sequential()

model.add(LSTM(64,return_sequences=True,input_shape=(window,1)))

model.add(Dropout(0.2))

model.add(LSTM(64))

model.add(Dense(1))


model.compile(

optimizer='adam',
loss='mse'

)


print("Training LSTM...")

model.fit(

X_train,
y_train,
epochs=10,
batch_size=32

)


# =====================
# Save Model
# =====================

import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

MODEL_DIR = os.path.join(BASE_DIR, "models")

if not os.path.exists(MODEL_DIR):
    os.makedirs(MODEL_DIR)

model.save(os.path.join(MODEL_DIR, "lstm_model.h5"))

joblib.dump(scaler,
            os.path.join(MODEL_DIR, "lstm_scaler.pkl"))

print("LSTM Model Saved Successfully")