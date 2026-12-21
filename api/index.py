from http.server import BaseHTTPRequestHandler
import json, os, urllib.request

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHANNEL_ID = os.environ.get("CHANNEL_ID")

def send_msg(chat_id, text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = json.dumps({"chat_id": chat_id, "text": text}).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req)

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(b"Bot Aktif - XauBulsar")

    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(length)
        try:
            update = json.loads(body)
            msg = update.get("message", {})
            chat_id = msg.get("chat", {}).get("id")
            text = msg.get("text", "")
            if text == "/start":
                send_msg(chat_id, "Bot XauBulsar Aktif ✅\nKirim /signal untuk cek sinyal manual")
            elif text == "/signal":
                send_msg(chat_id, "Cek sinyal manual - tunggu sebentar...")
        except Exception as e:
            print(e)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")
