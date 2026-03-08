import yfinance as yf
import pandas as pd
import numpy as np

print("\n====== Macro Intelligence Engine ======\n")

assets = {

"NIFTY":"^NSEI",
"SP500":"^GSPC",
"NASDAQ":"^IXIC",
"GOLD":"GC=F",
"CRUDE":"CL=F",
"USDINR":"INR=X"

}

series_list = []

# Download macro data
for name,ticker in assets.items():

    print("Downloading",name)

    df = yf.download(ticker,start="2010-01-01",progress=False)

    df = df[['Close']]

    df.columns=[name]

    series_list.append(df)


# Merge data

df = pd.concat(series_list,axis=1)

df.dropna(inplace=True)


# Returns

returns = df.pct_change().dropna()


# Rolling correlations (convert to float)

corr_sp500 = float(
returns['NIFTY'].rolling(60).corr(
returns['SP500']
).iloc[-1]
)

corr_gold = float(
returns['NIFTY'].rolling(60).corr(
returns['GOLD']
).iloc[-1]
)


# Volatility (convert to float)

volatility = float(
returns['NIFTY'].rolling(30).std().iloc[-1]
)


# Macro Score

score = 0


if corr_sp500 > 0.5:
    score += 0.4


if corr_gold < 0:
    score += 0.3


if volatility < 0.015:
    score += 0.3



# Regime Detection

if score > 0.6:
    regime="RISK ON"

elif score < 0.4:
    regime="RISK OFF"

else:
    regime="NEUTRAL"



print("\nMacro Score:",round(score,2))

print("Macro Regime:",regime)


print("\nDetails\n")

print("Corr NIFTY-SP500:",round(corr_sp500,3))
print("Corr NIFTY-GOLD:",round(corr_gold,3))
print("Volatility:",round(volatility,4))