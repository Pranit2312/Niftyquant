import streamlit as st
import pandas as pd
import os
import plotly.express as px
import json

st.set_page_config(
    page_title="NiftyQuant Dashboard",
    layout="wide"
)

st.title("📊 NiftyQuant Live Trading Dashboard")

# -----------------------------
# FILE PATHS
# -----------------------------

capital_file = os.path.join("logs", "capital.csv")
trade_file = os.path.join("logs", "trades.csv")
positions_file = os.path.join("storage", "positions.json")


# -----------------------------
# CAPITAL CURVE
# -----------------------------

st.subheader("💰 Capital Curve")

if os.path.exists(capital_file):

    cap = pd.read_csv(capital_file)

    fig = px.line(
        cap,
        x="date",
        y="capital",
        title="Portfolio Equity Curve"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.metric(
        "Current Capital",
        f"{cap['capital'].iloc[-1]:,.2f}"
    )

else:

    st.warning("No capital data available")


# -----------------------------
# OPEN POSITIONS
# -----------------------------

st.subheader("📈 Open Positions")

if os.path.exists(positions_file):

    with open(positions_file) as f:
        positions = json.load(f)

    if positions:

        pos_df = pd.DataFrame(positions).T

        st.dataframe(pos_df)

    else:

        st.info("No open positions")

else:

    st.warning("positions.json not found")


# -----------------------------
# TRADE HISTORY
# -----------------------------

st.subheader("📜 Trade History")

if os.path.exists(trade_file):

    trades = pd.read_csv(trade_file)

    st.dataframe(trades.tail(20))

    pnl = trades["return"].sum()

    st.metric("Total Trade Return", round(pnl,4))

else:

    st.warning("No trade history")


# -----------------------------
# SYSTEM STATUS
# -----------------------------

st.subheader("⚙️ System Status")

col1, col2, col3 = st.columns(3)

col1.metric("System", "Running")
col2.metric("Mode", "Auto Trading")
col3.metric("Broker", "Paper")


st.success("NiftyQuant Engine Active 🚀")