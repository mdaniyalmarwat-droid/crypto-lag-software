import streamlit as st
import ccxt
import pandas as pd
import numpy as np

exchange = ccxt.binance()

st.title("BTC Lag Trading System")

# ---------------------------
# Helper Functions
# ---------------------------

def get_timestamp(date_str):
    date_str = date_str.strip().replace("(", "").replace(")", "")
    return exchange.parse8601(date_str.replace(" ", "T") + ":00Z")

def fetch_data(symbol, timeframe, start, end):
    since = get_timestamp(start)
    end_ts = get_timestamp(end)

    all_candles = []

    while since < end_ts:
        candles = exchange.fetch_ohlcv(symbol, timeframe, since=since, limit=1000)
        if not candles:
            break
        all_candles.extend(candles)
        since = candles[-1][0] + 1

    df = pd.DataFrame(all_candles, columns=["ts","open","high","low","close","volume"])
    df = df[df["ts"] <= end_ts]
    df["return"] = df["close"].pct_change()
    return df

# ---------------------------
# BTC SECTION
# ---------------------------

st.header("Step 1: BTC Move")

btc_timeframe = st.selectbox("BTC Timeframe", ["5m", "15m", "1h"])
btc_start = st.text_input("BTC Start Time (YYYY-MM-DD HH:MM)")
btc_end = st.text_input("BTC End Time (YYYY-MM-DD HH:MM)")

if st.button("Analyze BTC"):

    btc = fetch_data("BTC/USDT", btc_timeframe, btc_start, btc_end)

    btc_return = (btc["close"].iloc[-1] - btc["close"].iloc[0]) / btc["close"].iloc[0]

    if btc_return > 0.01:
        st.success("BTC made a STRONG bullish impulse.")
    elif btc_return < -0.01:
        st.error("BTC made a STRONG bearish impulse.")
    else:
        st.warning("BTC move is weak. No strong impulse detected.")

# ---------------------------
# ALT SECTION
# ---------------------------

st.header("Step 2: ALT Lag Analysis")

alt_symbol = st.text_input("ALT Symbol (example: ARB/USDT)")
alt_timeframe = st.selectbox("ALT Timeframe", ["5m", "15m", "1h"])
alt_start = st.text_input("ALT Start Time (same as BTC)")
alt_end = st.text_input("ALT End Time (same as BTC)")

if st.button("Analyze ALT"):

    btc = fetch_data("BTC/USDT", alt_timeframe, alt_start, alt_end)
    alt = fetch_data(alt_symbol, alt_timeframe, alt_start, alt_end)

    btc_return = (btc["close"].iloc[-1] - btc["close"].iloc[0]) / btc["close"].iloc[0]
    alt_return = (alt["close"].iloc[-1] - alt["close"].iloc[0]) / alt["close"].iloc[0]

    alt_vol = alt["return"].std()
    S = (alt_return - btc_return) / alt_vol

    if btc_return > 0:
        direction = "bullish"
    else:
        direction = "bearish"

    if S < -1:
        decision = "High probability catch-up trade."
    elif -1 <= S < -0.5:
        decision = "Moderate lag. Possible trade."
    elif -0.5 <= S <= 0.5:
        decision = "No clear edge. Skip."
    elif 0.5 < S <= 1:
        decision = "Already moved. Weak setup."
    else:
        decision = "Overextended. Avoid."

    st.subheader("Result")
    st.write(f"BTC direction: {direction}")
    st.write(decision)

