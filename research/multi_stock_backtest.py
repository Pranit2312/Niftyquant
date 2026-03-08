import yfinance as yf
import pandas as pd
import numpy as np
import joblib
import os
import sys
import matplotlib.pyplot as plt

from tensorflow.keras.models import load_model

print("\n======= NIFTYQUANT V2 MULTI-STOCK ENGINE =======\n")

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
# PARAMETERS
#############################################

seq_len = 60
initial_capital = 100000

#############################################
# STOCK UNIVERSE
#############################################

stocks = [

"RELIANCE.NS",
"TCS.NS",
"HDFCBANK.NS",
"ICICIBANK.NS",
"INFY.NS",
"ITC.NS",
"SBIN.NS",
"LT.NS",
"AXISBANK.NS",
"BAJFINANCE.NS"

]

#############################################
# FEATURES
#############################################

features = [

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

#############################################
# LOAD CACHED DATA
#############################################

print("Loading cached market data...")

DATA_FOLDER = os.path.join(BASE_DIR,"cached_data")

os.makedirs(DATA_FOLDER,exist_ok=True)

stock_data={}
min_len=999999

for stock in stocks:

    file_path=os.path.join(DATA_FOLDER,f"{stock}.csv")

    if os.path.exists(file_path):

        print("Loading cached",stock)

        df=pd.read_csv(file_path)

    else:

        print("Downloading",stock)

        df=yf.download(stock,start="2010-01-01",progress=False)

        df.reset_index(inplace=True)

        df.to_csv(file_path,index=False)


    temp=os.path.join(BASE_DIR,"data","temp.csv")

    df.to_csv(temp,index=False)

    data=create_features(temp)

    stock_data[stock]=data

    min_len=min(min_len,len(data))


print("\nAligned length:",min_len)

#############################################
# PRECOMPUTE MODELS
#############################################

print("\nPrecomputing ML + LSTM...\n")

ml_probs_dict={}
lstm_probs_dict={}
returns_dict={}
ema20_dict={}
ema50_dict={}

for stock in stocks:

    print("Processing",stock)

    data=stock_data[stock]

    ################ ML ################

    X=scaler.transform(data[features])

    ml_probs=ml_model.predict_proba(X)[:,1]

    ml_probs_dict[stock]=ml_probs

    ################ LSTM ##############

    prices=data['Close'].values.reshape(-1,1)

    scaled=lstm_scaler.transform(prices)

    sequences=[]

    for i in range(seq_len,len(scaled)):
        sequences.append(scaled[i-seq_len:i])

    sequences=np.array(sequences)

    preds=lstm_model.predict(sequences,verbose=0)

    lstm_probs=np.zeros(len(data))

    lstm_probs[seq_len:]=preds.flatten()

    lstm_probs_dict[stock]=lstm_probs

    ################ STORE #############

    returns_dict[stock]=data['Return'].values

    ema20_dict[stock]=data['EMA20'].values

    ema50_dict[stock]=data['EMA50'].values


#############################################
# BACKTEST
#############################################

print("\nRunning Portfolio Backtest...\n")

capital=initial_capital

equity=[]

trade_count=0

prev_positions={}

for s in stocks:
    prev_positions[s]=0


for i in range(seq_len,min_len-1):

    portfolio_return=0
    active_positions=0

    for stock in stocks:

        ml_prob=ml_probs_dict[stock][i]
        lstm_prob=lstm_probs_dict[stock][i]

        final_score=0.5*ml_prob + 0.5*lstm_prob

        ema20=ema20_dict[stock][i]
        ema50=ema50_dict[stock][i]

        trend_up = ema20>ema50
        trend_down = ema20<ema50

        #################################
        # INSTITUTIONAL SIGNAL LOGIC
        #################################

        confidence = abs(final_score-0.5)*2

        position=0

        if final_score>0.55 and trend_up:

            position=confidence

        elif final_score<0.45 and trend_down:

            position=0

        #################################
        # POSITION LIMIT
        #################################

        position=min(position,0.3)

        #################################
        # VOLATILITY TARGETING
        #################################

        vol=np.std(
            returns_dict[stock][i-20:i]
        )

        if vol>0:
            position*=0.01/vol


        #################################
        # TRADE COUNT
        #################################

        if position>0 and prev_positions[stock]==0:
            trade_count+=1

        if position==0 and prev_positions[stock]>0:
            trade_count+=1

        prev_positions[stock]=position


        #################################
        # RETURN
        #################################

        ret=returns_dict[stock][i+1]

        portfolio_return+=position*ret

        if position>0:
            active_positions+=1


    if active_positions>0:
        portfolio_return/=active_positions


    capital*=1+portfolio_return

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


#############################################
# RESULTS
#############################################

print("\n===== PORTFOLIO PERFORMANCE =====\n")

print("Final Capital:",round(equity[-1],2))

print("CAGR:",round(cagr*100,2),"%")

print("Sharpe:",round(sharpe,2))

print("Max Drawdown:",round(drawdown.min()*100,2),"%")

print("Total Trades:",trade_count)

print("Trades Per Year:",round(trade_count/years,1))


#############################################
# PLOT
#############################################

plt.figure(figsize=(10,5))

plt.plot(equity)

plt.title("Portfolio Equity")

plt.savefig("portfolio_equity.png")

print("\nSaved portfolio_equity.png")