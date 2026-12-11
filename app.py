import os
import requests
from flask import Flask, request
from binance.client import Client

app = Flask(__name__)

BINANCE_KEY = os.environ.get("BINANCE_API_KEY")
BINANCE_SECRET = os.environ.get("BINANCE_SECRET_KEY")
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

def send_telegram(msg):
    if TELEGRAM_TOKEN and CHAT_ID:
        url = f"https://telegram.org{TELEGRAM_TOKEN}/sendMessage"
        requests.post(url, json={"chat_id": CHAT_ID, "text": msg})

@app.route("/", methods=["GET"])
def home():
    return "Bot chal raha hai!"

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.json or {}
    signal = data.get("signal", "SIGNAL")
    symbol = data.get("symbol", "BTCUSDT")
    
    try:
        client = Client(BINANCE_KEY, BINANCE_SECRET, testnet=True)
        if "LONG" in signal.upper():
            client.create_order(symbol=symbol, side="BUY", type="MARKET", quantity=0.001)
            send_telegram(f"🚀 LONG Trade Lag Gayi: {symbol}")
        elif "SHORT" in signal.upper():
            client.create_order(symbol=symbol, side="SELL", type="MARKET", quantity=0.001)
            send_telegram(f"🔻 SHORT Trade Lag Gayi: {symbol}")
    except Exception as e:
        send_telegram(f"⚠️ Error: {str(e)}")
        
    return {"status": "ok"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
