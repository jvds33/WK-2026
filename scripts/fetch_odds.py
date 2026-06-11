#!/usr/bin/env python3
"""Haal Unibet NL (Kambi) odds op voor alle 72 WK 2026-groepswedstrijden.

Output: data/odds.json
- correct_score: top 8 'Correcte Score'-uitkomsten, oplopend op odds
- x12: 'Reguliere Speeltijd' (1X2)

Herbruikbaar: gewoon opnieuw draaien om te verversen.
  python3 scripts/fetch_odds.py
"""
import json
import sys
import time
import unicodedata
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

BASE = "https://eu-offering-api.kambicdn.com/offering/v2018/ubnl"
PARAMS = "lang=nl_NL&market=NL"
LIST_URL = f"{BASE}/listView/football/world_cup_2026/all/all/matches.json?{PARAMS}&useCombined=true"
EVENT_URL = f"{BASE}/betoffer/event/{{event_id}}.json?{PARAMS}"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Accept": "application/json",
}

PROJECT = Path(__file__).resolve().parent.parent
FIXTURES = PROJECT / "data" / "fixtures.json"
OUTPUT = PROJECT / "data" / "odds.json"

# Kambi-naam -> fixtures.json-naam (alleen waar normalisatie niet volstaat)
ALIASES = {
    "vs": "verenigde staten",
    "bosnieherzegovina": "bosnie en herzegovina",
}

CS_LABEL = "Correcte Score"          # juiste uitslag, volledige wedstrijd
X12_LABEL = "Reguliere Speeltijd"    # 1X2 full time (niet de 'Vroege Uitbetaling'-variant)
MAX_CS = 8
SLEEP = 0.3


def norm(name: str) -> str:
    """lowercase, accenten weg, koppeltekens/punten weg -> vergelijkbare sleutel."""
    s = unicodedata.normalize("NFKD", name)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower().replace("-", " ").replace(".", " ")
    s = " ".join(s.split())
    key = s.replace(" ", "")
    if key in ALIASES:
        return ALIASES[key].replace(" ", "")
    return key


def fetch_json(url: str, retries: int = 3):
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.load(resp)
        except Exception as e:  # noqa: BLE001 - retry alles, rapporteer laatste fout
            last = e
            time.sleep(1.0 + attempt)
    raise RuntimeError(f"fetch failed: {url}: {last}")


def nl_date(utc_iso: str) -> str:
    """Kambi 'start' (UTC, ...Z) -> datum in NL (juni = CEST, UTC+2)."""
    dt = datetime.strptime(utc_iso, "%Y-%m-%dT%H:%M:%SZ")
    return (dt + timedelta(hours=2)).strftime("%Y-%m-%d")


def extract_offers(event_id: int):
    """Return (correct_score_list, x12_dict, notes)."""
    data = fetch_json(EVENT_URL.format(event_id=event_id))
    cs, x12 = None, None
    notes = []
    for bo in data.get("betOffers", []):
        label = bo.get("criterion", {}).get("label", "")
        if label == CS_LABEL and cs is None:
            rows = []
            for oc in bo.get("outcomes", []):
                if oc.get("status") != "OPEN" or not oc.get("odds"):
                    continue
                hs, aw = oc.get("homeScore"), oc.get("awayScore")
                score = f"{hs}-{aw}" if hs is not None and aw is not None else oc.get("label", "?")
                rows.append({"score": score, "odds": round(oc["odds"] / 1000.0, 2)})
            rows.sort(key=lambda r: (r["odds"], r["score"]))
            cs = rows[:MAX_CS]
        elif label == X12_LABEL and x12 is None:
            d = {}
            for oc in bo.get("outcomes", []):
                t = {"OT_ONE": "1", "OT_CROSS": "X", "OT_TWO": "2"}.get(oc.get("type"))
                if t and oc.get("odds"):
                    d[t] = round(oc["odds"] / 1000.0, 2)
            if len(d) == 3:
                x12 = d
            else:
                notes.append(f"x12 onvolledig ({len(d)}/3)")
    if cs is None:
        notes.append(f"geen '{CS_LABEL}'-markt")
    elif not cs:
        notes.append(f"'{CS_LABEL}'-markt zonder open outcomes")
    if x12 is None:
        notes.append(f"geen '{X12_LABEL}'-markt")
    return cs, x12, notes


def main() -> int:
    fixtures = json.loads(FIXTURES.read_text())["matches"]

    print("Ophalen wedstrijdenlijst...", file=sys.stderr)
    listing = fetch_json(LIST_URL)
    events = {}
    for item in listing.get("events", []):
        ev = item.get("event", item)
        key = (norm(ev["homeName"]), norm(ev["awayName"]))
        events[key] = ev
    print(f"  {len(events)} Kambi-events", file=sys.stderr)

    out_matches = []
    missing = []
    for fx in sorted(fixtures, key=lambda f: f["nr"]):
        key = (norm(fx["home"]), norm(fx["away"]))
        ev = events.get(key)
        if ev is None:
            missing.append(f"nr {fx['nr']} {fx['home']} - {fx['away']} ({fx['date_nl']}): geen Kambi-event gevonden")
            continue
        ev_date = nl_date(ev["start"])
        if ev_date != fx["date_nl"]:
            missing.append(f"nr {fx['nr']} {fx['home']} - {fx['away']}: datum wijkt af "
                           f"(fixtures {fx['date_nl']} vs Kambi {ev_date}) — toch meegenomen")
        print(f"  nr {fx['nr']:>2} {fx['home']} - {fx['away']} (event {ev['id']})", file=sys.stderr)
        try:
            cs, x12, notes = extract_offers(ev["id"])
        except RuntimeError as e:
            missing.append(f"nr {fx['nr']} {fx['home']} - {fx['away']}: fetch mislukt: {e}")
            continue
        for n in notes:
            missing.append(f"nr {fx['nr']} {fx['home']} - {fx['away']}: {n}")
        out_matches.append({
            "nr": fx["nr"],
            "home": fx["home"],
            "away": fx["away"],
            "date_nl": fx["date_nl"],
            "event_id": ev["id"],
            "correct_score": cs or [],
            "x12": x12,
        })
        time.sleep(SLEEP)

    result = {
        "fetched_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "source": "unibet.nl (Kambi)",
        "matches": out_matches,
        "missing": missing,
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=1))
    print(f"Geschreven: {OUTPUT} ({len(out_matches)}/72 wedstrijden, {len(missing)} meldingen)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
