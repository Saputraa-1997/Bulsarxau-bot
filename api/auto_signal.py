import requests
from auto_signal import check_auto_signal

@app.route("/auto-check")
def auto_check():
    sig = check_auto_signal()
    if not sig:
        return {"ok": True, "signal": None}

    # --- Anti-duplikat tanpa daftar apa-apa ---
    # Cek 20 pesan terakhir di channel publik
    try:
        html = requests.get("https://t.me/s/Bulsarxau", timeout=10).text
        # Kalau entry yang sama udah ada di channel, skip
        if str(sig['entry']) in html and sig['dir'] in html:
            return {"ok": True, "signal": "DUPLIKAT, SKIP"}
    except:
        pass # Kalau gagal cek, tetep kirim aja biar gak kelewat sinyal

    msg = f"🤖 AUTO SIGNAL - {sig['dir']}\n\nDirection: {sig['dir']}\nEntry: {sig['entry']}\nSL: {sig['sl']}\nTP1: {sig['tp1']}\nTP2: {sig['tp2']}\nTP3: {sig['tp3']}\n\nAlasan: {sig['reason']}\nTF: M15 | SnR + SnD Radar v1.6"
    send_to_channel(msg)
    return {"ok": True, "signal": sig}
