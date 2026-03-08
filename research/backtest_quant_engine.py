import yfinance as yf
import pandas as pd
import numpy as np
import joblib
import os
import sys

from tensorflow.keras.models import load_model

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(BASE_DIR)

from features import create_features

print("\n======= FAST QUANT BACKTEST ENGINE =======\n")


##################################
# LOAD MODELS
##################################

ml_model = joblib.load(BASE_DIR+"/models/best_model.pkl")

scaler = joblib.load(BASE_DIR+"/models/scaler.pkl")

lstm_model = load_model(
BASE_DIR+"/models/lstm_model.h5",
compile=False
)


##################################
# DOWNLOAD DATA
##################################

print("Downloading Stock Data...")

stock="RELIANCE.NS"

df=yf.download(stock,start="2010-01-01",progress=False)

df.reset_index(inplace=True)

df.to_csv(BASE_DIR+"/data/temp.csv",index=False)

data=create_features(BASE_DIR+"/data/temp.csv")


returns=data['Return'].values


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


##################################
# PRECOMPUTE ML PROBABILITIES
##################################

print("Precomputing ML...")

X=scaler.transform(data[features])

ml_probs=ml_model.predict_proba(X)[:,1]


##################################
# PRECOMPUTE LSTM
##################################

print("Precomputing LSTM FAST...")

close=data['Close'].values

sequences=[]

for i in range(60,len(close)):

    seq=close[i-60:i]

    seq=(seq-seq.min())/(seq.max()-seq.min()+1e-9)

    sequences.append(seq)


sequences=np.array(sequences)

sequences=sequences.reshape(len(sequences),60,1)


predictions=lstm_model.predict(sequences,verbose=0)


lstm_probs=np.zeros(len(data))

lstm_probs[60:]=predictions[:,0]



##################################
# MACRO DATA ONCE
##################################

print("Precomputing Macro...")

assets={

"NIFTY":"^NSEI",
"SP500":"^GSPC",
"GOLD":"GC=F"

}

series=[]

for name,ticker in assets.items():

    dfm=yf.download(ticker,start="2010-01-01",progress=False)

    dfm=dfm[['Close']]

    dfm.columns=[name]

    series.append(dfm)


macro_df=pd.concat(series,axis=1)

macro_df.dropna(inplace=True)

macro_returns=macro_df.pct_change().dropna()


corr_sp500_series=macro_returns['NIFTY'].rolling(60)\
.corr(macro_returns['SP500'])

corr_gold_series=macro_returns['NIFTY'].rolling(60)\
.corr(macro_returns['GOLD'])

vol_series=macro_returns['NIFTY'].rolling(30).std()



macro_score_series=(
(corr_sp500_series>0.5)*0.4+
(corr_gold_series<0)*0.3+
(vol_series<0.015)*0.3
)

macro_score_series.fillna(0,inplace=True)



##################################
# BACKTEST
##################################

print("Running Backtest...\n")

capital=100000

equity=[]

for i in range(200,len(data)-1):


    ml_prob=ml_probs[i]

    lstm_prob=lstm_probs[i]

    macro_score=float(
macro_score_series.iloc[min(i,len(macro_score_series)-1)]
)


    score=0.4*ml_prob+0.4*lstm_prob+0.2*macro_score


    trend=data['EMA20'].iloc[i]>data['EMA50'].iloc[i]

    vol=data['Volatility'].iloc[i]


    position=0


    if score>0.5 and trend and vol<0.03:

        position=min((score-0.5)*2,1)



    ret=returns[i+1]

    capital*=1+position*ret


    equity.append(capital)



##################################
# METRICS
##################################

equity=np.array(equity)

daily=pd.Series(equity).pct_change().dropna()

years=len(equity)/252

cagr=(equity[-1]/equity[0])**(1/years)-1

sharpe=np.sqrt(252)*daily.mean()/daily.std()

dd=(equity/np.maximum.accumulate(equity)-1).min()


print("Final Capital:",round(capital,2))

print("CAGR:",round(cagr*100,2),"%")

print("Sharpe:",round(sharpe,2))

print("Max Drawdown:",round(dd*100,2),"%")