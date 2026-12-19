import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)
TOKEN = os.getenv("TELEGRAM_TOKEN")
API = f"https://api.telegram.org/bot{TOKEN}"

def send(chat_id, text):
    requests.post(f"{API}/sendMessage", json={"chat_id": chat_id, "text": text})

def get_price():
    # 1. GoldPrice.org - Spot XAUUSD (paling mirip OANDA)
    try:
        r = requests.get("https://data-asg.goldprice.org/dbXRates/USD", timeout=10)
        price = float(r.json()["items"][0]["xauPrice"])
        return price, "GoldPrice.org (Spot)"
    except:
        pass
    # 2. Yahoo XAUUSD Spot
    try:
        r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/XAUUSD=X", headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        price = r.json()["chart"]["result"][0]["meta"]["regularMarketPrice"]
        return price, "Yahoo (XAUUSD Spot)"
    except:
        pass
    # 3. Binance PAXG
    try:
        r = requests.get("https://api.binance.com/api/v3/ticker/price?symbol=PAXGUSDT", timeout=10)
        price = float(r.json()["price"])
        return price, "Binance (PAXG)"
    except:
        return None, None

@app.route("/")
def home():
    return "BulsarXau Bot Online!"

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json()
    if not data or "message" not in data:
        return jsonify({"ok": True})
    
    msg = data["message"]
    chat_id = msg["chat"]["id"]
    text = msg.get("text", "")

    if text == "/start":
        send(chat_id, "👋 Selamat datang di BulsarXau!\n\nBot sinyal XAUUSD resmi dari BulsarXau.\nKetik /help untuk lihat perintah.")
    elif text == "/help":
        send(chat_id, "📋 Perintah BulsarXau:\n/start - Mulai bot\n/price - Cek harga XAUUSD live\n/signal - Contoh format sinyal XAUUSD\n/test - Tes kirim ke channel")
    elif text == "/price":
        price, source = get_price()
        if price:
            send(chat_id, f"🥇 XAUUSD LIVE\n\nHarga: ${price:,.2f}\nSumber: {source}\n\nKetik /signal untuk lihat contoh sinyal.")
        else:
            send(chat_id, "❌ Gagal ambil harga, coba lagi 10 detik.")
    elif text == "/signal":
        send(chat_id, "🥇 XAUUSD - BulsarXau SIGNAL\n\nDirection: BUY\nEntry: 3731.0\nSL: 3718.0\nTP1: 3760.0\nTP2: 3780.0\n\n⚠️ Bukan ajakan beli/jual. Kelola risiko kamu.")
    elif text == "/test":
        send("@Bulsarxau", "✅ Tes Bot BulsarXau BERHASIL connect ke channel @Bulsarxau!")
        send(chat_id, "Terkirim ke channel, cek @Bulsarxau!")
    
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run()y
