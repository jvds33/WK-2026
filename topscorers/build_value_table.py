#!/usr/bin/env python3
"""Combineer Scorito-spelerspool (positie!) met Unibet 'Scoort'-odds per groepswedstrijd
tot een value-tabel voor de 4 topscorer-picks (groepsfase).

EV-model per speler: som over zijn groepswedstrijden van P(scoort die wedstrijd) ≈ 1/odds,
maal Scorito-punten per goal voor zijn linie (VER 64 / MID 32 / AAN 16, keeper 64 aangenomen).
(Onderschat dubbeltreffers licht; consistent genoeg om op te ranken.)
"""
import json, os, unicodedata, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "topscorers", "data")

PTS = {1: 64, 2: 64, 4: 32, 8: 16}  # keeper 64 (afgeleid: telt als verdediger)
POSNAAM = {1: "KEE", 2: "VER", 4: "MID", 8: "AAN"}

def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode()
    return s.lower().replace("-", " ").replace("'", "").strip()

players = json.load(open(os.path.join(D, "players-301.json")))["Content"]
teams = {t["Id"]: t["Name"] for t in json.load(open(os.path.join(D, "teams-301.json")))["Content"]}
odds = json.load(open(os.path.join(D, "scorer-odds.json")))

# alias: odds.json-teamnamen (andere sessie) -> Scorito-teamnamen
ALIAS = {"vs": "verenigde staten", "zuid korea": "zuid-korea", "bosnie herzegovina": "bosnie en herzegovina"}
team_by_norm = {norm(v): k for k, v in teams.items()}
def team_id(name):
    n = norm(name)
    n = ALIAS.get(n, n)
    if n in team_by_norm:
        return team_by_norm[n]
    for tn, tid in team_by_norm.items():  # substring-fallback
        if n in tn or tn in n:
            return tid
    return None

# spelers per team, index op achternaam-tokens
by_team = {}
for p in players:
    by_team.setdefault(p["TeamId"], []).append(p)

def match_player(participant, tid_home, tid_away):
    """Kambi 'Voornaam Achternaam' -> Scorito-speler binnen de 2 teams van de wedstrijd."""
    toks = norm(participant).split()
    if not toks:
        return None
    cands, fulls = [], []
    joined = " ".join(toks)
    for tid in (tid_home, tid_away):
        for p in by_team.get(tid, []):
            last = norm(f"{p.get('InfixLastName') or ''} {p['LastName']}".strip())
            lastpl = norm(p["LastName"])
            full = norm(f"{p['FirstName']} {last}")
            if joined == full:
                fulls.append(p)
            if joined == full or joined.endswith(" " + last) or joined.endswith(" " + lastpl) or joined == last or joined == lastpl:
                cands.append(p)
    if len(fulls) == 1:  # exacte volledige naam wint altijd
        return fulls[0]
    if len(cands) == 1:
        return cands[0]
    if len(cands) > 1:  # zelfde achternaam: alleen bij kloppende voorletter
        for p in cands:
            if norm(p["FirstName"])[:1] == toks[0][:1]:
                return p
        return None  # ambigu: liever niet matchen dan fout matchen
    return None

agg, unmatched = {}, {}
for r in odds["rows"]:
    th, ta = team_id(r["home"]), team_id(r["away"])
    p = match_player(r["player"], th, ta)
    if not p:
        unmatched[r["player"]] = f'{r["home"]}-{r["away"]}'
        continue
    e = agg.setdefault(p["PlayerId"], {
        "naam": p["ShortName"], "land": teams.get(p["TeamId"], "?"),
        "pos": POSNAAM.get(p["Position"], "?"), "pts_per_goal": PTS.get(p["Position"], 16),
        "career_goals": p["CareerGoals"], "career_caps": p["CareerCaps"],
        "matches": [],
    })
    for m in e["matches"]:  # max 1 entry per wedstrijd (laagste odds wint)
        if m["nr"] == r["nr"]:
            if r["odds"] < m["odds"]:
                m["odds"] = r["odds"]
            break
    else:
        e["matches"].append({"vs": r["away"] if p["TeamId"] == th else r["home"],
                             "nr": r["nr"], "date": r["date"], "odds": r["odds"]})

out = []
for pid, e in agg.items():
    probs = [min(1.0 / m["odds"], 0.95) for m in e["matches"]]
    exp_scoring = sum(probs)
    p_any = 1.0
    for q in probs:
        p_any *= (1 - q)
    e["n_matches_met_odds"] = len(probs)
    e["p_scoort_minstens_1x"] = round(1 - p_any, 3)
    e["verwachte_scoringswedstrijden"] = round(exp_scoring, 3)
    e["ev_punten_groepsfase"] = round(exp_scoring * e["pts_per_goal"], 1)
    e["player_id"] = pid
    out.append(e)

out.sort(key=lambda x: -x["ev_punten_groepsfase"])
res = {"generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "model": "EV = som(1/odds per wedstrijd) x punten per goal",
       "players": out, "unmatched_kambi_names": unmatched}
json.dump(res, open(os.path.join(D, "value-table.json"), "w"), ensure_ascii=False, indent=1)

print(f"value-table.json: {len(out)} spelers, {len(unmatched)} niet gematcht\n")
print(f"{'EV':>6}  {'pos':<4}{'speler':<24}{'land':<16}{'P(>=1)':>7}  odds per wedstrijd")
for e in out[:30]:
    o = ", ".join(f"{m['odds']:.2f}" for m in e["matches"])
    print(f"{e['ev_punten_groepsfase']:>6}  {e['pos']:<4}{e['naam']:<24}{e['land']:<16}{e['p_scoort_minstens_1x']:>7}  {o}")
print("\nTop VER:")
for e in [x for x in out if x["pos"] in ("VER", "KEE")][:12]:
    o = ", ".join(f"{m['odds']:.2f}" for m in e["matches"])
    print(f"{e['ev_punten_groepsfase']:>6}  {e['naam']:<24}{e['land']:<16}{o}")
print("\nTop MID:")
for e in [x for x in out if x["pos"] == "MID"][:12]:
    o = ", ".join(f"{m['odds']:.2f}" for m in e["matches"])
    print(f"{e['ev_punten_groepsfase']:>6}  {e['naam']:<24}{e['land']:<16}{o}")
