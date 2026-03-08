import yfinance as yf
import pandas as pd
import numpy as np
import joblib
import os
import sys
import matplotlib.pyplot as plt
from tensorflow.keras.models import load_model

print("\n======= NIFTYQUANT V3 (MACRO-AWARE ENGINE) =======\n")

#############################################
# PATH
#############################################

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

sys.path.append(BASE_DIR)

from features import create_features

#############################################
# LOAD MODELS
#############################################

ml_model = joblib.load(os.path.join(BASE_DIR,"models","best_model.pkl"))
scaler = joblib.load(os.path.join(BASE_DIR,"models","scaler.pkl"))
lstm_model = load_model(os.path.join(BASE_DIR,"models","lstm_model.h5"),compile=False)
lstm_scaler = joblib.load(os.path.join(BASE_DIR,"models","lstm_scaler.pkl"))

#############################################
# PARAMETERS
#############################################

seq_len = 60
initial_capital = 100000

stocks = [
"RELIANCE.NS","TCS.NS","HDFCBANK.NS","ICICIBANK.NS",
"INFY.NS","ITC.NS","SBIN.NS","LT.NS",
"AXISBANK.NS","BAJFINANCE.NS"
]

features = [
'RSI','EMA20','EMA50','SMA20',
'MACD','MACD_signal','BB_high',
'BB_low','Volatility'
]

#############################################
# LOAD DATA (CACHED)
#############################################

DATA_FOLDER=os.path.join(BASE_DIR,"cached_data")
os.makedirs(DATA_FOLDER,exist_ok=True)

stock_data={}
min_len=999999

for stock in stocks:

    file_path=os.path.join(DATA_FOLDER,f"{stock}.csv")

    if os.path.exists(file_path):
        df=pd.read_csv(file_path)
    else:
        df=yf.download(stock,start="2010-01-01",progress=False)
        df.reset_index(inplace=True)
        df.to_csv(file_path,index=False)

    temp=os.path.join(BASE_DIR,"data","temp.csv")
    df.to_csv(temp,index=False)

    data=create_features(temp)

    stock_data[stock]=data
    min_len=min(min_len,len(data))

print("Aligned length:",min_len)

#############################################
# PRECOMPUTE MODELS
#############################################

ml_probs_dict={}
lstm_probs_dict={}
returns_dict={}
ema20_dict={}
ema50_dict={}

for stock in stocks:

    data=stock_data[stock]

    X=scaler.transform(data[features])
    ml_probs_dict[stock]=ml_model.predict_proba(X)[:,1]

    prices=data['Close'].values.reshape(-1,1)
    scaled=lstm_scaler.transform(prices)

    seq=[]
    for i in range(seq_len,len(scaled)):
        seq.append(scaled[i-seq_len:i])

    seq=np.array(seq)
    preds=lstm_model.predict(seq,verbose=0)

    lstm_probs=np.zeros(len(data))
    lstm_probs[seq_len:]=preds.flatten()

    lstm_probs_dict[stock]=lstm_probs

    returns_dict[stock]=data['Return'].values
    ema20_dict[stock]=data['EMA20'].values
    ema50_dict[stock]=data['EMA50'].values

#############################################
# MACRO ENGINE
#############################################

print("Building Macro Engine...")

macro_assets={
"NIFTY":"^NSEI",
"SP500":"^GSPC",
"GOLD":"GC=F"
}

macro_series=[]

for name,ticker in macro_assets.items():
    df=yf.download(ticker,start="2010-01-01",progress=False)
    df=df[['Close']]
    df.columns=[name]
    macro_series.append(df)

macro_df=pd.concat(macro_series,axis=1).dropna()
macro_returns=macro_df.pct_change().dropna()

#############################################
# BACKTEST
#############################################

capital=initial_capital
equity=[]
trade_count=0
prev_positions={s:0 for s in stocks}

for i in range(seq_len,min_len-1):

    #################################
    # MACRO REGIME
    #################################

    macro_slice=macro_returns.iloc[:i]

    corr_sp500=float(
        macro_slice['NIFTY'].rolling(60)
        .corr(macro_slice['SP500']).iloc[-1]
    )

    corr_gold=float(
        macro_slice['NIFTY'].rolling(60)
        .corr(macro_slice['GOLD']).iloc[-1]
    )

    vol=float(
        macro_slice['NIFTY'].rolling(30)
        .std().iloc[-1]
    )

    macro_score=0

    if corr_sp500>0.5: macro_score+=0.4
    if corr_gold<0: macro_score+=0.3
    if vol<0.015: macro_score+=0.3

    if macro_score>0.6:
        exposure=1.0
    elif macro_score<0.4:
        exposure=0.3
    else:
        exposure=0.6

    #################################
    # PORTFOLIO
    #################################

    port_ret=0
    active=0

    for stock in stocks:

        ml_prob=ml_probs_dict[stock][i]
        lstm_prob=lstm_probs_dict[stock][i]

        final_score=0.5*ml_prob+0.5*lstm_prob

        ema20=ema20_dict[stock][i]
        ema50=ema50_dict[stock][i]

        trend_up=ema20>ema50

        position=0

        if final_score>0.55 and trend_up:

            confidence=abs(final_score-0.5)*2
            position=min(confidence,0.3)

        vol_stock=np.std(returns_dict[stock][i-20:i])

        if vol_stock>0:
            position*=0.01/vol_stock

        position*=exposure

        if position>0 and prev_positions[stock]==0:
            trade_count+=1

        if position==0 and prev_positions[stock]>0:
            trade_count+=1

        prev_positions[stock]=position

        ret=returns_dict[stock][i+1]

        port_ret+=position*ret

        if position>0:
            active+=1

    if active>0:
        port_ret/=active

    capital*=1+port_ret
    equity.append(capital)

#############################################
# METRICS
#############################################

equity=np.array(equity)
daily=pd.Series(equity).pct_change().dropna()
years=len(equity)/252

cagr=(equity[-1]/equity[0])**(1/years)-1

sharpe=0 if daily.std()==0 else np.sqrt(252)*daily.mean()/daily.std()

drawdown=(equity/np.maximum.accumulate(equity)-1)

#############################################
# RESULTS
#############################################

print("\n===== NIFTYQUANT V3 PERFORMANCE =====\n")

print("Final Capital:",round(equity[-1],2))
print("CAGR:",round(cagr*100,2),"%")
print("Sharpe:",round(sharpe,2))
print("Max Drawdown:",round(drawdown.min()*100,2),"%")
print("Total Trades:",trade_count)
print("Trades Per Year:",round(trade_count/years,1))

plt.figure(figsize=(10,5))
plt.plot(equity)
plt.title("NiftyQuant V3 Equity Curve")
plt.savefig("niftyquant_v3_equity.png")

print("\nSaved niftyquant_v3_equity.png")