#!/usr/bin/env python3
"""Haal per groepswedstrijd de Unibet/Kambi 'Scoort'-markt op (anytime doelpuntenmaker).
Input:  data/odds.json (event_id per wedstrijd, gemaakt door de invulhulp-sessie)
Output: topscorers/data/scorer-odds.json
"""
import json, time, urllib.request, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ODDS = os.path.join(ROOT, "data", "odds.json")
OUT = os.path.join(ROOT, "topscorers", "data", "scorer-odds.json")

with open(ODDS) as f:
    matches = json.load(f)["matches"]

def fetch(eid):
    url = f"https://eu-offering-api.kambicdn.com/offering/v2018/ub/betoffer/event/{eid}.json?lang=nl_NL&market=NL"
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
        "Origin": "https://www.unibet.nl",
    })
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)

rows, missing = [], []
for m in matches:
    eid = m.get("event_id")
    label = f"{m.get('home')} - {m.get('away')}"
    try:
        data = fetch(eid)
    except Exception as e:
        try:
            time.sleep(1.5)
            data = fetch(eid)
        except Exception as e2:
            missing.append({"match": label, "reason": str(e2)[:80]})
            continue
    offers = [b for b in data.get("betOffers", []) if b.get("criterion", {}).get("label") == "Scoort"]
    n = 0
    for b in offers:
        for o in b.get("outcomes", []):
            if o.get("participant") and o.get("odds"):
                rows.append({
                    "nr": m.get("nr"),
                    "home": m.get("home"),
                    "away": m.get("away"),
                    "date": m.get("date_nl"),
                    "player": o["participant"],
                    "odds": o["odds"] / 1000.0,
                    "status": o.get("status"),
                })
                n += 1
    if n == 0:
        missing.append({"match": label, "reason": "geen Scoort-markt"})
    print(f"[{m.get('nr'):>2}] {label}: {n} spelers", flush=True)
    time.sleep(0.25)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    json.dump({"fetched_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
               "source": "unibet.nl (Kambi) markt 'Scoort'",
               "rows": rows, "missing": missing}, f, ensure_ascii=False, indent=1)

print(f"\nKLAAR: {len(rows)} speler-odds, {len(missing)} wedstrijden zonder markt -> {OUT}")
for x in missing:
    print("  ontbreekt:", x["match"], "—", x["reason"])
