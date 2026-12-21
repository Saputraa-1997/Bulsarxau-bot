from http.server import BaseHTTPRequestHandler
import json, os, urllib.request

BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
CHANNEL_ID = os.environ.get("CHANNEL_ID", "")

def send_msg(chat_id, text):
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        data = json.dumps({"chat_id": chat_id, "text": text, "parse_mode": "HTML"}).encode()
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=10)
    except Exception as e:
        print("send error:", e)

def get_candles(interval="15m", range_="5d"):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/XAUUSD=X?interval={interval}&range={range_}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        data = json.loads(r.read().decode())
    res = data["chart"]["result"][0]
    q = res["indicators"]["quote"][0]
    candles = []
    for i, t in enumerate(res["timestamp"]):
        if q["close"][i] is None: continue
        candles.append({"open": q["open"][i], "high": q["high"][i], "low": q["low"][i], "close": q["close"][i]})
    return candles

def atr(candles, period=14):
    trs = []
    for i in range(1, len(candles)):
        h, l, pc = candles[i]["high"], candles[i]["low"], candles[i-1]["close"]
        trs.append(max(h-l, abs(h-pc), abs(l-pc)))
    return sum(trs[-period:]) / period if len(trs) >= period else 5.0

def ema(candles, period=50):
    closes = [c["close"] for c in candles]
    k = 2 / (period + 1)
    e = closes[0]
    for c in closes[1:]:
        e = c * k + e * (1 - k)
    return e

def check_auto_signal():
    try:
        m15 = get_candles("15m", "5d")
        h1 = get_candles("60m", "5d")
        if len(m15) < 5 or len(h1) < 5: return None
        last = m15[-2]
        bias = "Bull" if h1[-1]["close"] > ema(h1, 50) else "Bear"
        a = atr(m15)
        # SnR sederhana: high/low 20 candle terakhir
        hi = max(c["high"] for c in m15[-21:-1])
        lo = min(c["low"] for c in m15[-21:-1])
        # Rejection / Engulfing
        bull_rej = last["close"] > last["open"] and (last["low"] <= lo + a*0.2)
        bear_rej = last["close"] < last["open"] and (last["high"] >= hi - a*0.2)
        bull_eng = last["close"] > last["open"] and last["close"] > m15[-3]["open"] and last["open"] < m15[-3]["close"]
        bear_eng = last["close"] < last["open"] and last["close"] < m15[-3]["open"] and last["open"] > m15[-3]["close"]
        price = last["close"]
        if bias == "Bull" and (bull_rej or bull_eng):
            sl = price - a*1.5
            return f"🟢 BUY XAUUSD\nEntry: {price:.2f}\nSL: {sl:.2f}\nTP1: {price+a*1.5:.2f}\nTP2: {price+a*3:.2f}\nTP3: {price+a*4.5:.2f}\nSnR/SnD + Rejection/Engulf + Bias H1 Bull"
        if bias == "Bear" and (bear_rej or bear_eng):
            sl = price + a*1.5
            return f"🔴 SELL XAUUSD\nEntry: {price:.2f}\nSL: {sl:.2f}\nTP1: {price-a*1.5:.2f}\nTP2: {price-a*3:.2f}\nTP3: {price-a*4.5:.2f}\nSnR/SnD + Rejection/Engulf + Bias H1 Bear"
        return None
    except Exception as e:
        print("signal error:", e)
        return None

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(b"Bot Aktif - XauBulsar")

    def do_POST(self):
        try:
            length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(length)
            update = json.loads(body)
            msg = update.get("message", {})
            chat_id = msg.get("chat", {}).get("id")
            text = msg.get("text", "")
            if chat_id and text == "/start":
                send_msg(chat_id, "Bot XauBulsar Aktif ✅\n/start - cek bot\n/signal - cek sinyal sekarang\n/price - harga XAUUSD sekarang")
            elif chat_id and text == "/help":
                send_msg(chat_id, "Perintah:\n/start\n/signal\n/price")
            elif chat_id and text == "/price":
                c = get_candles("15m", "1d")
                send_msg(chat_id, f"XAUUSD sekarang: {c[-1]['close']:.2f}")
            elif chat_id and text == "/signal":
                s = check_auto_signal()
                send_msg(chat_id, s if s else "Belum ada setup valid M15 saat ini. Tunggu sinyal auto tiap 5 menit.")
            elif chat_id and text == "/test":
                send_msg(chat_id, "TES BOT NYAMBUNG ✅")
        except Exception as e:
            print("post error:", e)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")
