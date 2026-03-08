from flask import Flask, request, jsonify
from flask_cors import CORS

import yfinance as yf
import pandas as pd
import joblib
import json
import os
import sys

sys.path.append("..")

from features import create_features

app = Flask(__name__)
CORS(app)


# ========================
# Load ML Model
# ========================

model = joblib.load("../models/best_model.pkl")
scaler = joblib.load("../models/scaler.pkl")

features_list = [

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


# ========================
# USER DATABASE FILE
# ========================

USER_FILE = "users.json"

if not os.path.exists(USER_FILE):
    with open(USER_FILE,"w") as f:
        json.dump([],f)


# ========================
# SIGNUP API
# ========================

@app.route("/signup", methods=["POST"])
def signup():

    data = request.json

    email = data["email"]
    password = data["password"]

    with open(USER_FILE,"r") as f:
        users=json.load(f)

    # Check existing user
    for u in users:
        if u["email"]==email:
            return jsonify({"status":"exists"})

    users.append({

        "email":email,
        "password":password

    })

    with open(USER_FILE,"w") as f:
        json.dump(users,f)

    return jsonify({"status":"success"})


# ========================
# LOGIN API
# ========================

@app.route("/login", methods=["POST"])
def login():

    data=request.json

    email=data["email"]
    password=data["password"]

    with open(USER_FILE,"r") as f:
        users=json.load(f)

    for u in users:

        if u["email"]==email and u["password"]==password:

            return jsonify({"status":"success"})

    return jsonify({"status":"fail"})


# ========================
# Predict Signal API
# ========================

@app.route("/predict", methods=["POST"])
def predict():

    stock = request.json["stock"]

    try:

        df = yf.download(stock,start="2015-01-01")

        df.reset_index(inplace=True)

        df.to_csv("../data/temp.csv",index=False)

        data = create_features("../data/temp.csv")

        X = data[features_list]

        latest = scaler.transform(X.iloc[-1:])

        price = data['Close'].iloc[-1]

        prob = model.predict_proba(latest)[0][1]

        if prob > 0.6:
            signal="BUY"

        elif prob < 0.4:
            signal="SELL"

        else:
            signal="HOLD"

        return jsonify({

        "stock":stock,
        "price":round(price,2),
        "probability":round(prob,3),
        "signal":signal

        })


    except Exception as e:

        return jsonify({"error":str(e)})


# ========================
# Portfolio API
# ========================

@app.route("/portfolio")
def portfolio():

    stocks=[

    "RELIANCE.NS",
    "TCS.NS",
    "INFY.NS",
    "HDFCBANK.NS",
    "ICICIBANK.NS"

    ]

    results=[]

    for stock in stocks:

        df=yf.download(stock,start="2015-01-01")

        df.reset_index(inplace=True)

        df.to_csv("../data/temp.csv",index=False)

        data=create_features("../data/temp.csv")

        X=data[features_list]

        latest=scaler.transform(X.iloc[-1:])

        price=data['Close'].iloc[-1]

        prob=model.predict_proba(latest)[0][1]

        if prob>0.6:
            signal="BUY"

        elif prob<0.4:
            signal="SELL"

        else:
            signal="HOLD"

        results.append({

        "stock":stock,
        "price":round(price,2),
        "probability":round(prob,3),
        "signal":signal

        })

    return jsonify(results)


# ========================

if __name__=="__main__":

    app.run(host="127.0.0.1",port=5050,debug=True)