  from auto_signal import check_auto_signal
import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)
TOKEN = os.getenv("TELEGRAM_TOKEN")
CHANNEL = os.getenv("CHANNEL_ID", "@Bulsarxau")
VEMBIT_API_KEY = os.getenv("VEMBIT_API_KEY")
API = f"https://api.telegram.org/bot{TOKEN}"

def send(chat_id, text):
    requests.post(f"{API}/sendMessage", json={"chat_id": chat_id, "text": text}, timeout=10)

def get_price():
    try:
        r = requests.get("https://api.gold-api.com/price/XAU", timeout=10)
        price = float(r.json()["price"])
        return price, "Gold-API (Spot)"
    except:
        pass
    try:
        r = requests.get("https://data-asg.goldprice.org/dbXRates/USD", headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        price = float(r.json()["items"][0]["xauPrice"])
        return price, "GoldPrice.org (Spot)"
    except:
        pass
    try:
        r = requests.get("https://api.binance.com/api/v3/ticker/price?symbol=PAXGUSDT", timeout=10)
        price = float(r.json()["price"])
        return price, "Binance (PAXG)"
    except:
        return None, None

def get_vembit_account():
    if not VEMBIT_API_KEY:
        return None
    try:
        r = requests.get(
            "https://vembit.com/api/v1/account",
            headers={"Authorization": f"Bearer {VEMBIT_API_KEY}"},
            timeout=10
        )
        return r.json()
    except:
        return None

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
        send(chat_id, "📋 Perintah BulsarXau:\n/start - Mulai bot\n/price - Cek harga XAUUSD live\n/signal - Contoh format sinyal\n/kirim BUY 3657 SL 3640 TP 3680 - Kirim sinyal ke channel\n/test - Tes kirim ke channel")
    elif text == "/price":
        price, source = get_price()
        if price:
            send(chat_id, f"🥇 XAUUSD LIVE\n\nHarga: ${price:,.2f}\nSumber: {source}\n\nKetik /signal untuk lihat contoh sinyal.")
        else:
            send(chat_id, "❌ Gagal ambil harga, coba lagi 10 detik.")
    elif text == "/signal":
        send(chat_id, "🥇 XAUUSD - BulsarXau SIGNAL\n\nDirection: BUY\nEntry: 3657.0\nSL: 3640.0\nTP1: 3680.0\nTP2: 3700.0\n\n⚠️ Bukan ajakan beli/jual. Kelola risiko kamu.")
    elif text.startswith("/kirim"):
        # Format: /kirim BUY 3657 SL 3640 TP 3680
        try:
            parts = text.split()
            arah = parts[1].upper()
            entry = parts[2]
            sl = parts[4]
            tp = parts[6]
            pesan = f"🥇 XAUUSD - BulsarXau SIGNAL\n\nDirection: {arah}\nEntry: {entry}\nSL: {sl}\nTP1: {tp}\nTP2: {tp}\n\n⚠️ Bukan ajakan beli/jual. Kelola risiko kamu."
            send(CHANNEL, pesan)
            send(chat_id, "✅ Sinyal terkirim ke channel @Bulsarxau!")
        except:
            send(chat_id, "❌ Format salah!\nContoh yang benar:\n/kirim BUY 3657 SL 3640 TP 3680")
    elif text == "/test":
        send(CHANNEL, "✅ Tes Bot BulsarXau BERHASIL connect ke channel @Bulsarxau!")
        send(chat_id, "Terkirim ke channel, cek @Bulsarxau!")
    return jsonify({"ok": True})

@app.route("/alert", methods=["POST"])
def alert():
    data = request.get_json(force=True, silent=True) or {}
    text = data.get("message", str(data))
    send(CHANNEL, f"🥇 XAUUSD - BulsarXau SIGNAL\n\n{text}\n\n⚠️ Bukan ajakan beli/jual. Kelola risiko kamu.")
    return jsonify({"ok": True})

@app.route("/check-vembit")
def check_vembit():
    data = get_vembit_account()
    if not data:
        return jsonify({"ok": False})
    positions = data.get("openPositions", []) or []
    if not positions:
        return jsonify({"ok": True, "msg": "Tidak ada posisi, tidak kirim"})
    for p in positions:
        symbol = p.get("symbol", "XAUUSD")
        side = p.get("side", "")
        entry = p.get("entryPrice", p.get("entry", ""))
        send(CHANNEL, f"🥇 {symbol} - BulsarXau SIGNAL\n\nDirection: {side}\nEntry: {entry}\n\n⚠️ Bukan ajakan beli/jual. Kelola risiko kamu.")
    return jsonify({"ok": True, "positions": len(positions)})

if __name__ == "__main__":
    app.run()
