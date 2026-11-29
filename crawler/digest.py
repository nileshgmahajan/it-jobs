"""Roj sakali Telegram var: gelya 24 tasat aalelya Fresher jobs cha summary.
Variable DIGEST_LEVELS (default: fresher). Udaharan: fresher,junior"""
import datetime as dt, json, os, pathlib, sys
import requests

D = pathlib.Path(__file__).resolve().parent.parent / "data"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

def load(name):
    try: return json.load(open(D / name, encoding="utf-8")).get("jobs", [])
    except Exception: return []

def when(j): return dt.datetime.fromisoformat(j["posted"] or j["first_seen"])

def build(jobs, now, levels):
    rec = sorted([j for j in jobs if j.get("level") in levels and now - when(j) < dt.timedelta(hours=24)], key=when, reverse=True)
    prev = [j for j in jobs if j.get("level") in levels and dt.timedelta(hours=24) <= now - when(j) < dt.timedelta(hours=48)]
    by = {}
    for j in rec: by[j["type"]] = by.get(j["type"], 0) + 1
    head = f"🎓 {'/'.join(levels).title()} jobs, gelya 24 tasat: {len(rec)} (kal: {len(prev)})"
    if by: head += "\n" + " · ".join(f"{k}: {v}" for k, v in by.items())
    if not rec: return [head + "\nAaj navin job sapadli nahi."]
    lines = [f"• {j['title']}\n  {j['company']} · {j['location'] or '-'} · {when(j).astimezone(IST).strftime('%d %b, %I:%M %p')}\n  {j['url']}" for j in rec[:40]]
    if len(rec) > 40: lines.append(f"+{len(rec)-40} ajun, site var paha.")
    msgs, cur = [], head + "\n\n"
    for l in lines:
        if len(cur) + len(l) > 3500: msgs.append(cur); cur = ""
        cur += l + "\n\n"
    return msgs + [cur]

def send(tok, chat, text):
    r = requests.post(f"https://api.telegram.org/bot{tok}/sendMessage", timeout=15,
                      json={"chat_id": chat, "text": text, "disable_web_page_preview": True})
    print("telegram:", r.status_code, r.text[:200])
    return r.ok

def main():
    levels = [x.strip().lower() for x in (os.environ.get("DIGEST_LEVELS") or "fresher").split(",") if x.strip()]
    msgs = build(load("jobs.json") + load("jobs_web.json"), dt.datetime.now(dt.timezone.utc), levels)
    tok, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    for m in msgs: print(m)
    if not tok or not chat:
        sys.exit("ERROR: GitHub Secrets sapdat nahit. TELEGRAM_BOT_TOKEN ani TELEGRAM_CHAT_ID tapasa "
                 f"(token: {'ahe' if tok else 'NAHI'}, chat id: {'ahe' if chat else 'NAHI'}).")
    ok = all([send(tok, chat, m) for m in msgs])
    if not ok:
        sys.exit("ERROR: Telegram ne message swikarla nahi. Varchi 'telegram:' oli vacha: 401 = token chukicha, "
                 "400 chat not found = chat id chukicha kinva bot la Start dabla nahi.")

if __name__ == "__main__":
    main()
