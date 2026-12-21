import os, requests, hashlib
from auto_signal import check_auto_signal

UPSTASH_URL = os.environ.get("UPSTASH_REDIS_REST_URL")
UPSTASH_TOKEN = os.environ.get("UPSTASH_REDIS_REST_TOKEN")

def is_duplicate(sig):
    # Kunci unik: BUY_3657.12_2026-12-22 (dir + entry + tanggal)
    # Jadi kalau entry sama di hari yang sama, dianggap duplikat
    from datetime import datetime
    today = datetime.now().strftime("%Y-%m-%d")
    key = f"last_signal:{today}:{sig['dir']}:{sig['entry']}"
    # Cek di Redis, apa udah pernah dikirim?
    r = requests.get(f"{UPSTASH_URL}/get/{key}",
        headers={"Authorization": f"Bearer {UPSTASH_TOKEN}"}, timeout=10)
    if r.json().get("result"):
        return True # Udah pernah kirim, SKIP
    # Belum pernah, simpan + kasih expired 3 jam (10800 detik)
    requests.get(f"{UPSTASH_URL}/set/{key}/1?ex=10800",
        headers={"Authorization": f"Bearer {UPSTASH_TOKEN}"}, timeout=10)
    return False

@app.route("/auto-check")
def auto_check():
    sig = check_auto_signal()
    if not sig:
        return {"ok": True, "signal": None}

    if is_duplicate(sig):
        return {"ok": True, "signal": "DUPLIKAT, SKIP"}

    msg = f"🤖 AUTO SIGNAL - {sig['dir']}\n\nDirection: {sig['dir']}\nEntry: {sig['entry']}\nSL: {sig['sl']}\nTP1: {sig['tp1']}\nTP2: {sig['tp2']}\nTP3: {sig['tp3']}\n\nAlasan: {sig['reason']}\nTF: M15 | SnR + SnD Radar v1.6"
    send_to_channel(msg)
    return {"ok": True, "signal": sig}
