import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)
TOKEN = os.getenv("TELEGRAM_TOKEN")
API = f"https://api.telegram.org/bot{TOKEN}"

def send(chat_id, text):
    requests.post(f"{API}/sendMessage", json={"chat_id": chat_id, "text": text})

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
        send(chat_id, "📋 Perintah BulsarXau:\n/start - Mulai bot\n/signal - Contoh format sinyal XAUUSD\n/test - Tes kirim ke channel")
    elif text == "/signal":
        send(chat_id, "🥇 XAUUSD - BulsarXau SIGNAL\n\nDirection: BUY\nEntry: 3731.0\nSL: 3718.0\nTP1: 3760.0\nTP2: 3780.0\n\n⚠️ Bukan ajakan beli/jual. Kelola risiko kamu.")
    elif text == "/test":
        send("@Bulsarxau", "✅ Tes Bot BulsarXau BERHASIL connect ke channel @Bulsarxau!")
        send(chat_id, "Terkirim ke channel, cek @Bulsarxau!")
    
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run()
