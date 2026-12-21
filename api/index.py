from http.server import BaseHTTPRequestHandler
import json, urllib.request, os

BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
CHANNEL_ID = os.environ.get("CHANNEL_ID", "")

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
        e = c * k + e * (1-k)
    return e

def check_auto_signal():
    m15 = get_candles("15m", "5d")
    h1 = get_candles("60m", "1mo")
    if len(m15) < 100: return None
    a = atr(m15, 14)
    last = m15[-1]; prev = m15[-2]
    close, open_ = last["close"], last["open"]
    body = abs(close - open_)
    rng = last["high"] - last["low"]
    upWick = last["high"] - max(open_, close)
    loWick = min(open_, close) - last["low"]
    h1_ema = ema(h1, 50)
    biasBull = h1[-1]["close"] > h1_ema
    biasBear = h1[-1]["close"] < h1_ema

    snr_zones = []
    for i in range(5, len(m15)-5):
        h = m15[i]["high"]; l = m15[i]["low"]
        is_ph = h == max(c["high"] for c in m15[i-5:i+6])
        is_pl = l == min(c["low"] for c in m15[i-5:i+6])
        if is_ph: snr_zones.append((h, max(m15[i]["open"], m15[i]["close"]), -1))
        if is_pl: snr_zones.append((min(m15[i]["open"], m15[i]["close"]), l, 1))
    snr_zones = snr_zones[-8:]

    snd_zones = []
    for i in range(3, len(m15)-1):
        base = m15[i-1]
        if abs(base["close"] - base["open"]) <= a * 0.6:
            imp = m15[i]
            if abs(imp["close"] - imp["open"]) >= a * 1.5:
                if imp["close"] > imp["open"]:
                    snd_zones.append((max(base["open"], base["close"]), base["low"], 1))
                else:
                    snd_zones.append((base["high"], min(base["open"], base["close"]), -1))
    snd_zones = snd_zones[-8:]

    buy_zone = None; sell_zone = None
    for top, bot, d in snr_zones + snd_zones:
        if d == 1 and last["low"] <= top and last["high"] >= bot: buy_zone = (top, bot)
        if d == -1 and last["low"] <= top and last["high"] >= bot: sell_zone = (top, bot)

    rejBull = close > open_ and rng >= a*0.5 and loWick >= rng*0.4
    rejBear = close < open_ and rng >= a*0.5 and upWick >= rng*0.4
    engBull = prev["close"] < prev["open"] and close > open_ and close > prev["open"] and body >= a*0.5
    engBear = prev["close"] > prev["open"] and close < open_ and close < prev["open"] and body >= a*0.5
    trigBuy = rejBull or engBull
    trigSell = rejBear or engBear

    if buy_zone and trigBuy and biasBull:
        sl = buy_zone[1] - a * 0.15
        risk = close - sl
        if a*0.5 <= risk <= a*3.0:
            return {"dir": "BUY", "entry": round(close,2), "sl": round(sl,2), "tp1": round(close + risk*1,2), "tp2": round(close + risk*2,2), "tp3": round(close + risk*3,2), "reason": "SnR/SnD + " + ("Rejection" if rejBull else "Engulf") + " + Bias H1 Bull"}
    if sell_zone and trigSell and biasBear:
        sl = sell_zone[0] + a * 0.15
        risk = sl - close
        if a*0.5 <= risk <= a*3.0:
            return {"dir": "SELL", "entry": round(close,2), "sl": round(sl,2), "tp1": round(close - risk*1,2), "tp2": round(close - risk*2,2), "tp3": round(close - risk*3,2), "reason": "SnR/SnD + " + ("Rejection" if rejBear else "Engulf") + " + Bias H1 Bear"}
    return None

def send_telegram(msg):
    if not BOT_TOKEN or not CHANNEL_ID:
        return
    try:
        data = json.dumps({"chat_id": CHANNEL_ID, "text": msg, "parse_mode": "HTML"}).encode()
        req = urllib.request.Request(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", data=data, headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=10)
    except Exception as e:
        print("send error", e)

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/auto-check"):
            try:
                sig = check_auto_signal()
                if sig:
                    emoji = "🟢" if sig["dir"] == "BUY" else "🔴"
                    text = f"{emoji} <b>{sig['dir']} XAUUSD</b>\nEntry: {sig['entry']}\nSL: {sig['sl']}\nTP1: {sig['tp1']}\nTP2: {sig['tp2']}\nTP3: {sig['tp3']}\n\n{sig['reason']}"
                    send_telegram(text)
                    out = {"ok": True, "signal": sig}
                else:
                    out = {"ok": True, "signal": None}
            except Exception as e:
                out = {"ok": False, "error": str(e)}
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(out).encode())
        else:
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"ok": True, "bot": "BulsarXau"}).encode())
