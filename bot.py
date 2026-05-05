import time
import yfinance as yf
from datetime import datetime
import requests

TOKEN = "PASTE_NEW_TOKEN_HERE"
CHAT_ID = "PASTE_CHAT_ID_HERE"

def send_telegram(msg):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    data = {"chat_id": CHAT_ID, "text": msg}
    requests.post(url, data=data)

last_signal = None

while True:

    now = datetime.now()
    if now.hour < 9 or (now.hour == 9 and now.minute < 15) or now.hour > 15:
        print("Market Closed ❌")
        time.sleep(60)
        continue

    data = yf.download("^NSEI", period="1d", interval="5m")

    price = float(data['Close'].iloc[-1])

    ema9 = data['Close'].ewm(span=9).mean().iloc[-1]
    ema21 = data['Close'].ewm(span=21).mean().iloc[-1]

    delta = data['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
    rs = gain / loss
    rsi = (100 - (100 / (1 + rs))).iloc[-1]

    if ema9 > ema21 and rsi > 50:
        signal = "BUY CALL"
        entry = price
        sl = ema21
        target = price + 20

    elif ema9 < ema21 and rsi < 50:
        signal = "BUY PUT"
        entry = price
        sl = ema21
        target = price - 20

    else:
        signal = "WAIT"
        entry = sl = target = None

    if signal != "WAIT":
        risk = abs(entry - sl)
        reward = abs(target - entry)

        if risk == 0:
            continue

        rr = reward / risk

        if rr < 1.5:
            print("Low RR Skip ❌")
            time.sleep(60)
            continue

    if signal == last_signal:
        print("Same Signal Skip 🔁")
        time.sleep(60)
        continue

    last_signal = signal

    message = f"""
🔥 NIFTY PRO SIGNAL

Price: {price}
Signal: {signal}

🎯 Entry: {entry}
🛑 SL: {sl}
💰 Target: {target}

📊 RSI: {round(rsi,2)}
"""

    if signal != "WAIT":
        send_telegram(message)
        print("Signal Sent ✅")
    else:
        print("No Trade ⏸️")

    time.sleep(300)
