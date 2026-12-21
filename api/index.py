from http.server import BaseHTTPRequestHandler
import json, urllib.request, os

BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
CHANNEL_ID = os.environ.get("CHANNEL_ID", "")

def get_price():
    try:
        url = "https://api.binance.com/api/v3/ticker/24hr?symbol=XAUUSDT"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            d = json.loads(r.read().decode())
            return float(d["lastPrice"])
    except:
        return None

def send_telegram(msg):
    if not BOT_TOKEN or not CHANNEL_ID:
        return
    try:
        data = json.dumps({"chat_id": CHANNEL_ID, "text": msg, "parse_mode": "HTML"}).encode()
        req = urllib.request.Request(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", data=data, headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=10)
    except:
        pass

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/auto-check"):
            price = get_price()
            msg = {"ok": True, "price": price}
            if price:
                # disini nanti logika sinyal kamu, untuk sekarang tes kirim aja
                pass
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(msg).encode())
        else:
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"ok": True, "bot": "BulsarXau"}).encode())
