import os, requests
from flask import Flask, request, jsonify
from auto_signal import check_auto_signal

app = Flask(__name__)
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHANNEL_ID = os.environ.get("CHANNEL_ID")  # @Bulsarxau atau -100xxx

def send_to_channel(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": CHANNEL_ID, "text": text}, timeout=15)

def get_price():
    url = "https://query1.finance.yahoo.com/v8/finance/chart/XAUUSD=X?interval=1m&range=1d"
    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15).json()
    closes = [c for c in r["chart"]["result"][0]["indicators"]["quote"][0]["close"] if c is not None]
    return closes[-1]

@app.route("/")
def home():
    return {"ok": True, "bot": "BulsarXau"}

@app.route("/price")
def price():
    try:
        return {"ok": True, "xauusd": round(get_price(), 2)}
    except Exception as e:
        return {"ok": False, "error": str(e)}

@app.route("/kirim")
def kirim():
    # Dipanggil dari Telegram: /kirim BUY 3657 SL 3640 TP1 3680 TP2 3700
    # Atau dari browser: /kirim?text=BUY 3657 SL 3640 TP1 3680 TP2 3700
    text = request.args.get("text", "")
    if not text:
        return {"ok": False, "msg": "Pakai: /kirim BUY 3657 SL 3640 TP1 3680 TP2 3700"}
    parts = text.upper().split()
    try:
        direction = parts[0]
        entry = parts[1]
        sl = parts[parts.index("SL")+1]
        tp1 = parts[parts.index("TP1")+1]
        tp2 = parts[parts.index("TP2")+1] if "TP2" in parts else "-"
        msg = f"📊 SIGNAL {direction}\n\nDirection: {direction}\nEntry: {entry}\nSL: {sl}\nTP1: {tp1}\nTP2: {tp2}\n\n#XAUUSD #BulsarXau"
        send_to_channel(msg)
        return {"ok": True, "sent": msg}
    except Exception as e:
        return {"ok": False, "error": str(e)}

@app.route("/auto-check")
def auto_check():
    sig = check_auto_signal()
    if not sig:
        return {"ok": True, "signal": None}
    # Anti-duplikat simpel: cek channel publik
    try:
        html = requests.get("https://t.me/s/Bulsarxau", timeout=10).text
        if str(sig['entry']) in html and sig['dir'] in html:
            return {"ok": True, "signal": "DUPLIKAT, SKIP"}
    except:
        pass
    msg = f"🤖 AUTO SIGNAL - {sig['dir']}\n\nDirection: {sig['dir']}\nEntry: {sig['entry']}\nSL: {sig['sl']}\nTP1: {sig['tp1']}\nTP2: {sig['tp2']}\nTP3: {sig['tp3']}\n\nAlasan: {sig['reason']}\nTF: M15 | SnR + SnD Radar v1.6"
    send_to_channel(msg)
    return {"ok": True, "signal": sig}

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.json or {}
    msg = data.get("message", {})
    text = msg.get("text", "")
    chat_id = msg.get("chat", {}).get("id")
    if text.startswith("/price"):
        p = round(get_price(), 2)
        requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", json={"chat_id": chat_id, "text": f"XAUUSD: {p}"})
    elif text.startswith("/kirim"):
        # /kirim BUY 3657 SL 3640 TP1 3680 TP2 3700
        q = text.replace("/kirim", "").strip()
        # Panggil fungsi kirim lewat internal
        import urllib.parse
        r = requests.get(f"{request.host_url}kirim?text={urllib.parse.quote(q)}", timeout=15)
        requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", json={"chat_id": chat_id, "text": "✅ Terkirim ke channel!"})
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run()
