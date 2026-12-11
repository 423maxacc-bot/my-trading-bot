import os
import time
import threading
import requests
from flask import Flask
from binance.client import Client

app = Flask(__name__)

BINANCE_KEY = os.environ.get("BINANCE_API_KEY")
BINANCE_SECRET = os.environ.get("BINANCE_SECRET_KEY")
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

COINS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT", "ARBUSDT", "DOGEUSDT"]

def send_telegram(msg):
    if TELEGRAM_TOKEN and CHAT_ID:
        try:
            url = "https://" + "api.telegram.org/bot" + str(TELEGRAM_TOKEN) + "/sendMessage"
            requests.post(url, json={"chat_id": CHAT_ID, "text": msg}, timeout=10)
        except Exception:
            pass

def calc_ema(prices, period):
    k = 2 / (period + 1)
    ema = prices[0]
    for p in prices[1:]:
        ema = p * k + ema * (1 - k)
    return ema

def calc_rsi(prices, period=14):
    gains, losses = [], []
    for i in range(1, len(prices)):
        diff = prices[i] - prices[i - 1]
        gains.append(max(diff, 0))
        losses.append(max(-diff, 0))
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    if avg_loss == 0:
        return 100
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

def scan_market():
    send_telegram("🤖 V11 Auto-Scanner Bot Live Ho Gaya Hai! Ab har 5 minute baad market scan hogi aur signals yahan aayenge.")
    while True:
        try:
            client = Client(BINANCE_KEY, BINANCE_SECRET, testnet=True)
            for symbol in COINS:
                klines = client.get_klines(symbol=symbol, interval=Client.KLINE_INTERVAL_15MINUTE, limit=30)
                closes = [float(k[4]) for k in klines]
                highs = [float(k[2]) for k in klines]
                lows = [float(k[3]) for k in klines]
                vols = [float(k[5]) for k in klines]

                ema9 = calc_ema(closes[-20:], 9)
                ema21 = calc_ema(closes[-25:], 21)
                rsi = calc_rsi(closes, 14)
                vol_avg = sum(vols[-21:-1]) / 20
                vol_2x = vols[-1] > (vol_avg * 2)
                choch_up = closes[-1] > max(highs[-11:-1])
                choch_down = closes[-1] < min(lows[-11:-1])

                buy_vol = vols[-1] * (closes[-1] - lows[-1]) / (highs[-1] - lows[-1] + 0.00001)
                sell_vol = vols[-1] * (highs[-1] - closes[-1]) / (highs[-1] - lows[-1] + 0.00001)
                green_pct = (buy_vol / (buy_vol + sell_vol + 0.00001)) * 100

                if ema9 > ema21 and 40 <= rsi <= 65 and vol_2x and choch_up and green_pct >= 70:
                    send_telegram(f"🚀 V11 LONG SIGNAL\nCoin: {symbol}\nPrice: {closes[-1]}\nRSI: {round(rsi, 1)}")
                elif ema9 < ema21 and rsi < 70 and vol_2x and choch_down and green_pct <= 30:
                    send_telegram(f"🔻 V11 SHORT SIGNAL\nCoin: {symbol}\nPrice: {closes[-1]}\nRSI: {round(rsi, 1)}")
        except Exception as e:
            print("Error:", e)
        time.sleep(300)

@app.route("/", methods=["GET"])
def home():
    return "V11 Auto-Scanner Bot Live Chal Raha Hai!"

threading.Thread(target=scan_market, daemon=True).start()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
