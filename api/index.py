import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)
TOKEN = os.getenv("TELEGRAM_TOKEN")
CHANNEL = os.getenv("CHANNEL_ID", "@Bulsarxau")
VEMBIT_KEY = os.getenv("VEMBIT_API_KEY")
API = f"https://api.telegram.org/bot{TOKEN}"

def send(chat_id, text):
    requests.post(f"{API}/sendMessage", json={"chat_id": chat_id, "text": text})

def get_price():
    try:
        r = requests.get("https://api.gold-api.com/price/XAU", timeout=10)
        return float(r.json()["price"]), "Gold-API (Spot)"
    except:
        pass
    try:
        r = requests.get("https://data-asg.goldprice.org/dbXRates/USD", headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        return float(r.json()["items"][0]["xauPrice"]), "GoldPrice.org (Spot)"
    except:
        pass
    try:
        r = requests.get("https://api.binance.com/api/v3/ticker/price?symbol=PAXGUSDT", timeout=10)
        return float(r.json()["price"]), "Binance (PAXG)"
    except:
        return None, None

def get_vembit():
    if not VEMBIT_KEY:
        return None
    try:
        r = requests.get("https://vembit.com/api/v1/account", headers={"Authorization": f"Bearer {VEMBIT_KEY}"}, timeout=10)
        return r.json()
    except:
        return None

@app.route("/")
def home():
    return "BulsarXau Bot Online!"

@app.route("/check-vembit")
def check_vembit():
    data = get_vembit()
    if not data:
        return jsonify({"ok": False, "error": "Gagal konek Vembit, cek API Key"})
    # Kirim hasil cek ke channel buat tes
    send(CHANNEL, f"🔍 Cek Vembit Berhasil\n\nData: {str(data)[:500]}")
    return jsonify({"ok": True, "data": data})

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json()
    if not data or "message" not in data:
        return jsonify({"ok": True})
    msg = data["message"]
    chat_id = msg["chat"]["id"]
    text = msg.get("text", "")
    if text == "/start":
        send(chat_id, "👋 Selamat datang di BulsarXau!\nKetik /help untuk lihat perintah.")
    elif text == "/help":
        send(chat_id, "📋 /price - Cek harga\n/kirim BUY 3657 SL 3640 TP 3680 - Kirim sinyal ke channel\n/check - Cek Vembit\n/test - Tes ke channel")
    elif text == "/price":
        price, source = get_price()
        if price:
            send(chat_id, f"🥇 XAUUSD LIVE\nHarga: ${price:,.2f}\nSumber: {source}")
        else:
            send(chat_id, "❌ Gagal ambil harga, coba lagi 10 detik.")
    elif text.startswith("/kirim "):
        isi = text.replace("/kirim ", "")
        send(CHANNEL, f"🥇 XAUUSD - BulsarXau SIGNAL\n\n{isi}\n\n⚠️ Bukan ajakan beli/jual. Kelola risiko kamu.")
        send(chat_id, "✅ Sinyal terkirim ke channel!")
    elif text == "/check":
        data2 = get_vembit()
        send(chat_id, f"Vembit: {str(data2)[:500]}")
    elif text == "/test":
        send(CHANNEL, "✅ Tes Bot BulsarXau BERHASIL!")
        send(chat_id, "Terkirim ke channel, cek @Bulsarxau!")
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run()
