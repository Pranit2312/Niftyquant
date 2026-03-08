import yfinance as yf
import pandas as pd
import numpy as np
import joblib
import os
import sys
import matplotlib.pyplot as plt

from tensorflow.keras.models import load_model


print("\n======= QUANT RESEARCH REPORT =======\n")


#############################################
# PATH SETUP
#############################################

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

sys.path.append(BASE_DIR)

from features import create_features


#############################################
# LOAD MODELS
#############################################

ml_model = joblib.load(
    os.path.join(BASE_DIR,"models","best_model.pkl")
)

scaler = joblib.load(
    os.path.join(BASE_DIR,"models","scaler.pkl")
)

lstm_model = load_model(
    os.path.join(BASE_DIR,"models","lstm_model.h5"),
    compile=False
)

lstm_scaler = joblib.load(
    os.path.join(BASE_DIR,"models","lstm_scaler.pkl")
)



#############################################
# DOWNLOAD DATA
#############################################

print("Downloading Data...")

stock="RELIANCE.NS"

df=yf.download(stock,start="2010-01-01",progress=False)

df.reset_index(inplace=True)

temp_path=os.path.join(BASE_DIR,"data","temp.csv")

df.to_csv(temp_path,index=False)

data=create_features(temp_path)



#############################################
# FEATURES
#############################################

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

prices=data['Close'].values
returns=data['Return'].values


#############################################
# PRECOMPUTE ML
#############################################

print("Computing ML...")

X=scaler.transform(data[features])

ml_probs=ml_model.predict_proba(X)[:,1]

print("ML range:",ml_probs.min(),ml_probs.max())


#############################################
# PRECOMPUTE LSTM FAST
#############################################

print("Computing LSTM ULTRA FAST...")

seq_len=60

scaled_prices=lstm_scaler.transform(
    prices.reshape(-1,1)
)

lstm_probs=np.zeros(len(data))

batch=[]

for i in range(seq_len,len(data)):

    batch.append(
        scaled_prices[i-seq_len:i]
    )

batch=np.array(batch)

pred=lstm_model.predict(batch,verbose=0)

lstm_probs[seq_len:]=pred.flatten()

print("LSTM range:",
lstm_probs.min(),
lstm_probs.max())



#############################################
# BACKTEST
#############################################

capital=100000

equity=[]
signals=[]

position=0


ema20=data['EMA20'].values
ema50=data['EMA50'].values


for i in range(seq_len,len(data)-1):

    ml_prob=ml_probs[i]
    lstm_prob=lstm_probs[i]

    final_score=0.5*ml_prob+0.5*lstm_prob


    ################################
    # EMA TREND FILTER
    ################################

    trend_up = ema20[i] > ema50[i]
    trend_down = ema20[i] < ema50[i]


    ################################
    # SIGNAL LOGIC
    ################################

    if position==0 and final_score>0.6 and trend_up:

        position=1
        signal=1

    elif position==1 and (final_score<0.5 or trend_down):

        position=0
        signal=-1

    else:

        signal=0


    signals.append(signal)


    ################################
    # RETURNS
    ################################

    capital*=1+position*returns[i+1]

    equity.append(capital)



#############################################
# METRICS
#############################################

equity=np.array(equity)

daily=pd.Series(equity).pct_change().dropna()

years=len(equity)/252

cagr=(equity[-1]/equity[0])**(1/years)-1

if daily.std()==0:
    sharpe=0
else:
    sharpe=np.sqrt(252)*daily.mean()/daily.std()

drawdown=(equity/np.maximum.accumulate(equity)-1)



print("\n===== PERFORMANCE =====\n")

print("Final Capital:",round(equity[-1],2))
print("CAGR:",round(cagr*100,2),"%")
print("Sharpe:",round(sharpe,2))
print("Max Drawdown:",round(drawdown.min()*100,2),"%")

print("Trades:",signals.count(1)+signals.count(-1))



#############################################
# EQUITY CURVE
#############################################

plt.figure(figsize=(10,5))

plt.plot(equity)

plt.title("Equity Curve")

plt.savefig("equity_curve.png")

print("Saved equity_curve.png")



#############################################
# DRAWDOWN
#############################################

plt.figure(figsize=(10,5))

plt.plot(drawdown)

plt.title("Drawdown Curve")

plt.savefig("drawdown.png")

print("Saved drawdown.png")



#############################################
# SIGNALS PLOT
#############################################

price_plot=prices[seq_len:len(equity)+seq_len]

buy_idx=[]
sell_idx=[]

for i,s in enumerate(signals):

    if s==1:
        buy_idx.append(i)

    elif s==-1:
        sell_idx.append(i)



plt.figure(figsize=(10,5))

plt.plot(price_plot,label="Price")

plt.scatter(
buy_idx,
price_plot[buy_idx],
marker="^",
s=60
)

plt.scatter(
sell_idx,
price_plot[sell_idx],
marker="v",
s=60
)

plt.title("Trading Signals")

plt.legend()

plt.savefig("signals.png")

print("Saved signals.png")


print("\nReport Generated Successfully\n")