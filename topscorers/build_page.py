#!/usr/bin/env python3
"""Genereert topscorers.html (extra pagina naast wk2026-invulhulp.html)."""
import json, os, html, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VT = json.load(open(os.path.join(ROOT, "topscorers", "data", "value-table.json")))
P = VT["players"]
by_name = {p["naam"]: p for p in P}

# VI-signalen (uit transcripts/Suley-VI-Expert.txt via vi-signalen.md) — VI staat ALTIJD eerst
VI = {
    "V. van Dijk": ("Suleyman: “kan wel eens vijf goals gaan maken uit standaardsituaties”", "tip"),
    "T. Koopmeiners": ("VI ziet hem als dé standaardsituatie-nemer van Oranje", "plus"),
    "B. Fernandes": ("“Allerbeste PL-speler dit seizoen” · neemt pens én vrije trappen · VI zet Portugal in de finale", "tip"),
    "A. Hakimi": ("“Godsgeschenk dat hij fit is” — aanvallende back, in Scorito een vérdediger", "plus"),
    "F. Wirtz": ("“Van Wirtz en Musiala hangt het af” (Duitsland)", "plus"),
    "J. Musiala": ("“Van Wirtz en Musiala hangt het af” (Duitsland)", "plus"),
    "A. Bouaddi": ("“Eén van de allergrootste talenten ter wereld” — maar lage scoringsodds", "info"),
    "E. Haaland": ("Bas z’n topscorer-pick · Noorwegen = dark horse van beiden · “moet tegen Irak”", "tip"),
    "L. Messi": ("Suleyman z’n topscorer-pick van het toernooi", "tip"),
    "M. Depay": ("“Topscorer aller tijden — als hij fit is zie ik hem daar wel”", "plus"),
}

def rij(p, rank):
    vi = VI.get(p["naam"])
    vihtml = f'<div class="vi">\U0001F399️ VI: {html.escape(vi[0])}</div>' if vi else ""
    oddstr = " · ".join(f'<b>{m["odds"]:.2f}</b> <span class="mut">({html.escape(str(m["vs"]))})</span>' for m in sorted(p["matches"], key=lambda x: x["nr"]))
    return f'''<tr>
<td class="rk">{rank}</td>
<td><b>{html.escape(p["naam"])}</b> <span class="mut">{html.escape(p["land"])}</span>{vihtml}</td>
<td class="ev"><b>{p["ev_punten_groepsfase"]:.0f}</b></td>
<td>{p["p_scoort_minstens_1x"]*100:.0f}%</td>
<td class="odds">{oddstr}</td>
<td class="mut">{p["career_goals"]}/{p["career_caps"]}</td>
</tr>'''

def tabel(pos_filter, titel, n, punten):
    rows = [p for p in P if p["pos"] in pos_filter][:n]
    body = "\n".join(rij(p, i + 1) for i, p in enumerate(rows))
    return f'''<section id="{pos_filter[0].lower()}">
<h2>{titel} <span class="ptsbadge">{punten} pnt per goal</span></h2>
<table>
<thead><tr><th></th><th>Speler</th><th>EV*</th><th>P(scoort &ge;1&times;)</th><th>Unibet &laquo;Scoort&raquo;-odds per duel (tegenstander)</th><th>goals/caps</th></tr></thead>
<tbody>{body}</tbody>
</table>
</section>'''

def pick(naam, rol, waarom):
    p = by_name[naam]
    o = " · ".join(f'{m["odds"]:.2f}' for m in sorted(p["matches"], key=lambda x: x["nr"]))
    return f'''<div class="pick">
<div class="pickpos {p["pos"].lower()}">{p["pos"]}</div>
<div><b>{html.escape(naam)}</b> <span class="mut">{html.escape(p["land"])} · odds {o}</span><br>
<span class="reden">{waarom}</span></div>
<div class="pickev">{p["ev_punten_groepsfase"]:.0f}<small> EV</small></div>
</div>'''

adviezen = (
    pick("J. Kimmich", "VER", "Hoogste EV van het hele veld. Verdediger (64/goal) met aanvallersodds: 2.70 tegen Curaçao — standaardsituaties &amp; mogelijk penalty's bij een monsterscore.")
    + pick("A. Grimaldo", "VER", "Vrijetrappenspecialist van Spanje, verdediger in Scorito. Drie haalbare duels, nergens boven 5.80.")
    + pick("K. Havertz", "MID", "Speelt in werkelijkheid spits, maar staat als míddenvelder (32/goal) in Scorito. 1.55 tegen Curaçao is de laagste scoringsodd van een niet-aanvaller op het hele WK.")
    + pick("F. Wirtz", "MID", "Vrijwel dezelfde EV als Havertz; samen dek je Duitslands open-spel-goals breed af, Kimmich pakt de standaardsituaties. VI: “van Wirtz en Musiala hangt het af.”")
    + pick("K. De Bruyne", "MID", "Spreiding buiten Duitsland: stabiel 2.55–2.90 in alle drie de duels (Egypte e.a.), penaltynemer België.")
    + pick("D. Alaba", "VER", "Derde verdediger erbij nu het kan: vrije trappen én corners bij Oostenrijk, opener tegen Jordanië voor 3.70.")
)
swaps = (
    pick("V. van Dijk", "VER", "&#x1F399;&#xFE0F; D&eacute; VI-tip: “kan wel eens vijf goals maken uit standaardsituaties.” Odds (8.5–9.5) zijn fors, maar één kopgoal = 64 punten. Ruil voor De Bruyne als je VI zwaar weegt.")
    + pick("B. Fernandes", "MID", "&#x1F399;&#xFE0F; VI-lyrisch + penaltynemer Portugal (tegen DR Congo kans op een strafschop). Veiligere MID-swap voor Havertz/Wirtz als je Duitsland-stapeling wilt vermijden.")
    + pick("A. Hakimi", "VER", "&#x1F399;&#xFE0F; “Godsgeschenk dat hij fit is” — aanvallende back die in Scorito als verdediger telt. Marokko-duels tegen Haïti/Schotland zijn haalbaar.")
    + pick("D. Dumfries", "VER", "EK-2024-goalmachine van Oranje; 7.00–7.50 per duel maar wél 64 punten per treffer en vaste basisspeler.")
)

html_out = f'''<!DOCTYPE html>
<html lang="nl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>WK 2026 · Topscorers-hulp (groepsfase)</title>
<style>
:root{{--bg:#eef1f4;--card:#ffffff;--line:#dde3e9;--tx:#1d2a36;--mut:#64707c;--or:#147b45;--warn:#b45309}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--tx);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;line-height:1.45}}
header{{background:#147b45;color:#fff;padding:.8rem 1.2rem;position:sticky;top:0;z-index:5;display:flex;gap:1rem;align-items:baseline;flex-wrap:wrap}}
header h1{{font-size:1.05rem;margin:0}}
header a{{color:#d7f5e4;font-size:.85rem;text-decoration:none;background:rgba(255,255,255,.14);padding:.15rem .55rem;border-radius:4px}}
.deadline{{margin-left:auto;font-size:.85rem;background:rgba(255,255,255,.14);padding:.15rem .55rem;border-radius:4px}}
main{{max-width:1020px;margin:1rem auto 4rem;padding:0 1rem}}
.kaart{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:1rem 1.2rem;margin-bottom:1rem}}
.kaart h2{{margin:.1rem 0 .6rem;font-size:1.02rem}}
.regels{{display:flex;gap:.6rem;flex-wrap:wrap}}
.regel{{border:1px solid var(--line);border-radius:8px;padding:.5rem .8rem;font-size:.9rem;background:#f8faf9}}
.regel b{{font-size:1.25rem;display:block}}
.vibox{{border-left:4px solid #147b45;background:#f2f9f5}}
.vibox li{{margin:.3rem 0}}
.picks{{display:grid;grid-template-columns:1fr;gap:.5rem}}
.pick{{display:flex;gap:.8rem;align-items:center;border:1px solid var(--line);border-radius:8px;padding:.55rem .8rem;background:#fff}}
.pickpos{{font-weight:700;font-size:.8rem;padding:.35rem .5rem;border-radius:6px;color:#fff;min-width:46px;text-align:center}}
.pickpos.ver,.pickpos.kee{{background:#147b45}}.pickpos.mid{{background:#1d6fa5}}.pickpos.aan{{background:#b45309}}
.pickev{{margin-left:auto;font-size:1.3rem;font-weight:700;color:#147b45;white-space:nowrap}}
.pickev small{{font-size:.65rem;color:var(--mut)}}
.reden{{font-size:.86rem;color:var(--mut)}}
table{{width:100%;border-collapse:collapse;font-size:.88rem;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}}
th{{background:#f3f6f4;text-align:left;padding:.45rem .6rem;font-size:.78rem;text-transform:uppercase;letter-spacing:.03em;color:var(--mut)}}
td{{border-top:1px solid var(--line);padding:.5rem .6rem;vertical-align:top}}
.rk{{color:var(--mut);width:1.6rem}}
.ev b{{color:#147b45;font-size:1.05rem}}
.mut{{color:var(--mut);font-size:.84em}}
.odds{{font-size:.86rem}}
.vi{{font-size:.8rem;color:#0c5c33;background:#e7f4ec;border-radius:5px;padding:.15rem .4rem;margin-top:.25rem;display:inline-block}}
.ptsbadge{{font-size:.72rem;background:#147b45;color:#fff;border-radius:4px;padding:.15rem .5rem;vertical-align:middle}}
section h2{{margin:1.4rem 0 .5rem}}
.voetnoot{{font-size:.8rem;color:var(--mut)}}
.warn{{color:var(--warn)}}
nav.mini{{position:sticky;top:3.05rem;z-index:4;background:var(--bg);padding:.4rem 0;display:flex;gap:.5rem;font-size:.85rem}}
nav.mini a{{background:#fff;border:1px solid var(--line);border-radius:99px;padding:.2rem .8rem;text-decoration:none;color:var(--tx)}}
</style></head><body>
<header><h1>⚽ WK 2026 · Topscorers-hulp <span style="font-weight:400">— groepsfase</span></h1>
<a href="wk2026-invulhulp.html">← naar de invulhulp (uitslagen)</a>
<span class="deadline">⏰ deadline 21:00 — kies <b>6</b> topscorers</span></header>
<main>

<div class="kaart">
<h2>De regels (officiële Scorito-blog, gecheckt tegen EK-2024-data)</h2>
<div class="regels">
<div class="regel"><b style="color:#147b45">64</b>verdediger (en keeper*) per goal</div>
<div class="regel"><b style="color:#1d6fa5">32</b>middenvelder per goal</div>
<div class="regel"><b style="color:#b45309">16</b>aanvaller per goal</div>
<div class="regel"><b>6</b>picks voor de groepsfase <span class="mut">(in de app geverifieerd; blog zei 4)</span></div>
<div class="regel"><b>↻</b>elke knock-outronde kies je opnieuw (punten lopen op)</div>
</div>
<p class="voetnoot" style="margin-bottom:0">één verdedigersgoal = 4 aanvallersgoals · de positie ín Scorito telt, niet waar iemand écht speelt — dáár zit de winst. *keeper=64 is afgeleid, niet officieel bevestigd.</p>
</div>

<div class="kaart vibox">
<h2>🎙️ Eerst: wat zegt de VI-podcast (Bas van der Hoven &amp; Suleyman Öztürk)</h2>
<ul style="margin:.2rem 0 .4rem;padding-left:1.2rem">
<li><b>Topscorer-picks:</b> Suleyman → <b>Messi</b> · Bas → <b>Haaland</b> (“Noorwegen moet tegen Irak”)</li>
<li><b>Van Dijk:</b> “kan wel eens <b>vijf goals</b> gaan maken uit standaardsituaties” — verdediger, 64 per goal!</li>
<li><b>Bruno Fernandes:</b> “allerbeste PL-speler dit seizoen”, pens + vrije trappen, VI zet Portugal in de finale</li>
<li><b>Hakimi:</b> “godsgeschenk dat hij fit is” · <b>Wirtz/Musiala:</b> “daar hangt Duitsland van af” · <b>Koopmeiners:</b> dé dode-spelman van Oranje</li>
<li><b>Teams:</b> dark horse = Noorwegen (beiden) · tegenvallers = Frankrijk (Suley) &amp; Brazilië (Bas)</li>
</ul>
<p class="voetnoot" style="margin:0">Bron: jouw transcript van de VI-liveshow · volledige uitwerking in <code>topscorers/vi-signalen.md</code></p>
</div>

<div class="kaart">
<h2>✅ Advies: deze 6 (≈248 verwachte punten, 4 landen)</h2>
<div class="picks">{adviezen}</div>
<p class="voetnoot warn">⚠️ Bewuste keuze: 3× Duitsland (Kimmich/Havertz/Wirtz). Hoogste EV, maar als Duitsland na 2 duels door is dreigt rotatie in duel 3 — en hun goals overlappen deels. Wil je dat niet, of weeg je VI zwaarder: ruil Wirtz en/of Alaba tegen één van deze vier.</p>
<h2 style="margin-top:1rem">🔄 Ruil-kandidaten (VI-zwaar of minder Duitsland)</h2>
<div class="picks">{swaps}</div>
</div>

<nav class="mini"><a href="#v">Verdedigers</a><a href="#m">Middenvelders</a><a href="#a">Aanvallers</a></nav>

{tabel(("VER","KEE"), "Verdedigers — de goudmijn", 15, 64)}
{tabel(("MID",), "Middenvelders", 15, 32)}
{tabel(("AAN",), "Aanvallers — ter vergelijking (zelden de moeite)", 8, 16)}

<div class="kaart voetnoot" style="margin-top:1.2rem">
<b>Hoe gerekend?</b> *EV = som over de 3 groepsduels van P(speler scoort die wedstrijd) × punten per goal voor zijn Scorito-linie. P(scoort) ≈ 1/Unibet-odds («Scoort»-markt, alle 72 wedstrijden opgehaald om {html.escape(VT["generated_at"][11:16])} uur). Dubbele treffers tellen niet mee in het model (onderschat uitblinkers licht); bookmakersmarge zit in álle odds en verstoort de onderlinge ranking nauwelijks.<br>
<b>Beperkingen:</b> ±160 Kambi-namen niet automatisch gekoppeld (vrijwel allemaal aanvallers; relevantste misser: S. Al-Dawsari, MID Saoedi-Arabië, beste odd 3.10 ≈ EV ±25). Posities = Scorito’s eigen indeling (spelerslijst markt 301). Check basisplaatsen vlak voor de deadline.<br>
<b>Bronnen:</b> Unibet/Kambi «Scoort»-markt · Scorito spelerspool-API · officiële Scorito-blog (regels) · VI-podcasttranscript.
</div>
</main></body></html>'''

out = os.path.join(ROOT, "topscorers.html")
open(out, "w").write(html_out)
print(f"geschreven: {out} ({os.path.getsize(out)} bytes)")
