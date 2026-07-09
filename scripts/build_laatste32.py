#!/usr/bin/env python3
"""Bouwt wk2026-laatste32.html uit data/odds-r32.json + data/laatste32.json.

Zelfde stijl als de groepsfase-invulhulp: klikbare bookie-scores, localStorage,
1X2-odds. Knock-out-specifiek: 90-minuten-regel + gelijkspel-strategie prominent,
topscorers-blok (4 picks) en per wedstrijd een analyse + gelijkspel-badge.
"""
import json, os, datetime, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return json.load(f)

odds = load('data/odds-r32.json')
L32 = load('data/laatste32.json')
fixtures = load('data/fixtures.json')

FLAG = {
 'Mexico':'🇲🇽','Zuid-Afrika':'🇿🇦','Zuid-Korea':'🇰🇷','Tsjechië':'🇨🇿','Canada':'🇨🇦',
 'Bosnië en Herzegovina':'🇧🇦','Bosnië-Herzegovina':'🇧🇦','Qatar':'🇶🇦','Zwitserland':'🇨🇭','Brazilië':'🇧🇷','Marokko':'🇲🇦',
 'Haïti':'🇭🇹','Schotland':'🏴󠁧󠁢󠁳󠁣󠁴󠁿','Verenigde Staten':'🇺🇸','VS':'🇺🇸','Paraguay':'🇵🇾','Australië':'🇦🇺',
 'Turkije':'🇹🇷','Duitsland':'🇩🇪','Curaçao':'🇨🇼','Ivoorkust':'🇨🇮','Ecuador':'🇪🇨',
 'Nederland':'🇳🇱','Japan':'🇯🇵','Zweden':'🇸🇪','Tunesië':'🇹🇳','België':'🇧🇪','Egypte':'🇪🇬',
 'Iran':'🇮🇷','Nieuw-Zeeland':'🇳🇿','Spanje':'🇪🇸','Kaapverdië':'🇨🇻','Saoedi-Arabië':'🇸🇦',
 'Uruguay':'🇺🇾','Frankrijk':'🇫🇷','Senegal':'🇸🇳','Irak':'🇮🇶','Noorwegen':'🇳🇴',
 'Argentinië':'🇦🇷','Algerije':'🇩🇿','Oostenrijk':'🇦🇹','Jordanië':'🇯🇴','Portugal':'🇵🇹',
 'DR Congo':'🇨🇩','Oezbekistan':'🇺🇿','Colombia':'🇨🇴','Engeland':'🏴󠁧󠁢󠁥󠁮󠁧󠁿','Kroatië':'🇭🇷',
 'Ghana':'🇬🇭','Panama':'🇵🇦'}

# codes uit fixtures + handmatige aliassen voor afwijkende namen in odds-r32
CODES = {}
for m in fixtures['matches']:
    CODES[m['home']] = m['home_code']; CODES[m['away']] = m['away_code']
CODES.setdefault('VS', 'VS'); CODES.setdefault('Bosnië-Herzegovina', 'BIH')

DATA = {
    'matches': odds['matches'],
    'previews': L32['previews'],
    'draws': L32['draws'],
    'topscorers': L32['topscorers'],
    'vi': L32.get('vi', {}),
    'vi_topscorers': L32.get('vi_topscorers', ''),
    'vi_tournament': L32.get('vi_tournament', ''),
    'flags': FLAG,
    'codes': CODES,
    'oddstijd': odds.get('fetched_at'),
    'gebouwd': datetime.datetime.now().strftime('%d-%m-%Y %H:%M'),
}

TEMPLATE = r"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>⚽ WK 2026 — Laatste 32 (Scorito)</title>
<style>
:root{--bg:#eef1f4;--card:#ffffff;--card2:#f2f4f6;--line:#dde3e9;--tx:#1d2a36;--mut:#64707c;
--or:#147b45;--or2:#0e6437;--ok:#147b45;--warn:#b45309;--draw:#7c3aed;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--tx);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;line-height:1.45}
.wrap{max-width:880px;margin:0 auto;padding:0 14px 80px}
header{position:sticky;top:0;z-index:50;background:#147b45;border-bottom:3px solid #0e6437;padding:10px 0;margin-bottom:14px;box-shadow:0 2px 8px rgba(0,0,0,.15)}
header .wrap{padding:0 14px}
h1{font-size:1.25rem;margin:0 0 8px;color:#fff}
h1 small{color:#bfe3cf;font-weight:400;font-size:.8rem}
nav{display:flex;flex-wrap:wrap;gap:6px}
nav a{color:#fff;text-decoration:none;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.3);border-radius:14px;padding:2px 11px;font-size:.85rem}
nav a:hover{background:rgba(255,255,255,.28);border-color:#fff}
.banner{background:#fff;border:1px solid var(--line);border-left:5px solid var(--draw);border-radius:10px;padding:13px 16px;margin-bottom:14px;font-size:.92rem}
.banner h2{margin:0 0 6px;font-size:1.05rem;color:var(--draw)}
.banner b{color:var(--tx)}
.banner .pill{display:inline-block;background:rgba(124,58,237,.10);color:var(--draw);border-radius:8px;padding:2px 8px;font-weight:700;font-size:.82rem;margin:2px 4px 2px 0}
.strat{background:rgba(20,123,69,.07);border-left:5px solid var(--or);border-radius:0 10px 10px 0;padding:11px 15px;margin-bottom:14px;font-size:.9rem}
.strat b{color:var(--or)}
details.box{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 16px;font-size:.88rem;margin-bottom:14px}
details.box summary{cursor:pointer;font-weight:600;color:var(--tx)}
details.box table{width:100%;border-collapse:collapse;font-size:.85rem;margin-top:8px}
details.box td,details.box th{padding:4px 6px;border-bottom:1px solid var(--line);text-align:left}
details.box td.r,details.box th.r{text-align:right}
.ts{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin-bottom:22px;box-shadow:0 1px 3px rgba(16,42,67,.06)}
.ts h2{margin:0 0 4px;font-size:1.1rem;color:var(--or)}
.ts .sub{color:var(--mut);font-size:.85rem;margin-bottom:10px}
.ts .picks{display:grid;grid-template-columns:1fr;gap:8px;margin-bottom:10px}
@media(min-width:620px){.ts .picks{grid-template-columns:1fr 1fr}}
.pick{border:1.5px solid var(--or);background:rgba(20,123,69,.07);border-radius:10px;padding:9px 12px}
.pick .nm{font-weight:700}
.pick .pos{display:inline-block;font-size:.7rem;font-weight:700;border-radius:6px;padding:1px 6px;margin-left:6px;vertical-align:middle}
.pos-MID{background:#dbeafe;color:#1e40af}.pos-VER{background:#dcfce7;color:#166534}.pos-AAN{background:#fef3c7;color:#92400e}
.pick .meta{color:var(--mut);font-size:.8rem;margin-top:2px}
.pick .why{font-size:.83rem;margin-top:4px}
.tstable td.val{font-weight:700;color:var(--or)}
.goalsblock{background:var(--card2);border:1px solid var(--line);border-radius:10px;padding:11px 13px;margin-bottom:12px}
.goalsblock .gh{font-weight:700;font-size:.92rem;margin-bottom:2px}
.goalsblock .gh span{font-weight:400;color:var(--mut);font-size:.78rem}
.goalsblock .gnote{color:var(--mut);font-size:.8rem;margin-bottom:9px}
.goalrow{display:flex;align-items:center;gap:8px;font-size:.84rem;padding:3px 0}
.goalrow .gm{flex:0 0 44%;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.goalrow .gbarwrap{flex:1;height:9px;background:#e5e9ee;border-radius:5px;overflow:hidden}
.goalrow .gbar{display:block;height:100%;border-radius:5px}
.goalrow .gval{flex:0 0 auto;color:var(--mut);font-size:.76rem;white-space:nowrap;width:74px;text-align:right}
.goalrow.tier-hoog .gbar{background:#147b45}
.goalrow.tier-hoog .gm{font-weight:700;color:var(--or2)}
.goalrow.tier-gem .gbar{background:#b45309}
.goalrow.tier-laag .gbar{background:#9aa6b2}
.goalrow.tier-laag .gm{color:var(--mut)}
.matches{display:flex;flex-direction:column;gap:12px}
.kaart{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px;box-shadow:0 1px 3px rgba(16,42,67,.06)}
.kop{display:flex;align-items:center;justify-content:space-between;gap:8px}
.team{display:flex;align-items:center;gap:8px;font-weight:600;font-size:1.02rem;min-width:0}
.team .vlag{font-size:1.5rem}
.team .code{display:block;font-size:1.02rem}
.team .vol{display:block;color:var(--mut);font-weight:400;font-size:.72rem;white-space:nowrap}
.team.uit{flex-direction:row-reverse;text-align:right}
.tijd{color:var(--mut);font-size:.82rem;text-align:center;white-space:nowrap}
.badge{display:inline-block;font-size:.72rem;font-weight:700;border-radius:8px;padding:2px 8px;margin-top:2px}
.badge-hoog{background:rgba(124,58,237,.13);color:var(--draw)}
.badge-gemiddeld{background:#fef3c7;color:#92400e}
.badge-laag{background:#e5e7eb;color:#4b5563}
.scores{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 4px;align-items:center}
.sbtn{background:var(--card2);border:1.5px solid var(--line);color:var(--tx);border-radius:10px;padding:7px 13px;font-size:1rem;font-weight:700;cursor:pointer;display:flex;flex-direction:column;align-items:center;min-width:64px}
.sbtn small{font-weight:400;color:var(--mut);font-size:.72rem}
.sbtn:hover{border-color:var(--or)}
.sbtn.sel{border-color:var(--or);background:rgba(20,123,69,.10)}
.sbtn.sel small{color:var(--or)}
.sbtn.draw.sel{border-color:var(--draw);background:rgba(124,58,237,.10)}
.sbtn .ster{font-size:.7rem;color:var(--or)}
.sbtn.draw .ster{color:var(--draw)}
.meer{background:none;border:none;color:var(--mut);cursor:pointer;font-size:.8rem;text-decoration:underline}
.eigen{display:flex;gap:6px;align-items:center}
.eigen input{width:64px;background:var(--card2);border:1.5px solid var(--line);color:var(--tx);border-radius:10px;padding:8px;font-size:.95rem;text-align:center}
.toto{color:var(--mut);font-size:.84rem;margin:4px 0 0;background:var(--card2);border-radius:8px;padding:5px 10px;display:inline-block}
.toto b{color:var(--tx)}
.toto .w{color:var(--or);font-weight:700}
.toto .wd{color:var(--draw);font-weight:700}
.analyse{margin-top:10px;font-size:.9rem}
.analyse .lead{font-weight:600}
.vi{border-left:3px solid var(--or);background:rgba(20,123,69,.07);border-radius:0 10px 10px 0;padding:9px 12px;margin-top:11px;font-size:.88rem}
.vi.visplit{border-left-color:var(--draw);background:rgba(124,58,237,.07)}
.vi .lbl{color:var(--or);font-weight:700;font-size:.74rem;letter-spacing:.4px;display:block}
.vi.visplit .lbl{color:var(--draw)}
.vi .vpick{font-weight:700;display:block;margin:3px 0 2px}
.vi .vsc{font-weight:400;color:var(--mut)}
.vi .vtxt{display:block;color:var(--tx)}
.bless{color:var(--warn);font-size:.83rem;margin-top:6px}
.tscand{margin-top:8px;font-size:.84rem;border-top:1px dashed var(--line);padding-top:7px}
.tscand .lbl{color:var(--or);font-weight:700;font-size:.74rem;letter-spacing:.3px}
.tscand ul{margin:4px 0 0;padding-left:18px}
.tscand li{margin-bottom:3px}
.tscand .p{display:inline-block;font-size:.66rem;font-weight:700;border-radius:5px;padding:0 5px;margin-right:4px}
footer{color:var(--mut);font-size:.78rem;margin-top:40px;border-top:1px solid var(--line);padding-top:12px}
.reset{background:none;border:1px solid var(--line);color:var(--mut);border-radius:8px;padding:4px 10px;cursor:pointer;font-size:.78rem}
.reset:hover{border-color:var(--warn);color:var(--warn)}
</style>
</head>
<body>
<header><div class="wrap">
<h1>⚽ WK 2026 · Laatste 32 <small>· odds: Unibet (90-min/fulltime) · gebouwd __GEBOUWD__</small></h1>
<nav id="nav"></nav>
</div></header>
<div class="wrap">

<div class="banner">
<h2>⏱️ Let op: je voorspelt de stand ná 90 minuten</h2>
In de knock-out telt de stand na <b>reguliere speeltijd (90 min)</b> — niet na verlenging of penalty's.
Een wedstrijd kan dus <b>gelijk eindigen na 90 min</b> en tóch een winnaar krijgen na verlenging; voor de punten telt jouw 90-min-uitslag.
<div style="margin-top:8px">
<span class="pill">~1 op 3 WK-knock-outduels staat gelijk na 90 min</span>
<span class="pill">gelijkspel = +EV bij toss-up-duels</span>
</div>
De getoonde Unibet correct-score- én 1X2-odds zijn al <b>fulltime (90 min)</b>, dus het gelijkspel zit er gewoon in. De ★-score is de bookie-favoriet.
</div>

<div class="strat">
<b>Jouw strategie deze ronde (je staat 5e — dicht bij de top):</b> speel <b>lage variantie</b>. Volg de
waarschijnlijkste uitslag en pak bewust een <b>gelijkspel waar de bookie die zélf favoriet maakt</b>
(NED–MAR, CIV–NOR, BEL–SEN, AUS–EGY) — dat is geen gok maar de +EV-zet. Bij topscorers: kies de
<b>veilige middenvelders op grote favorieten</b>, niet de 4×-verdediger-lotjes.
</div>

<div class="ts" id="topscorers"></div>

<details class="box" id="drawbox"></details>

__VITOERNOOI__
<h2 style="font-size:1.15rem;margin:6px 0 10px">📋 De 16 wedstrijden <small style="font-weight:400;color:var(--mut);font-size:.8rem">· 🎙️ = VI-podcast (weegt het zwaarst) · paars = Suley &amp; Bas oneens</small></h2>
<div class="matches" id="app"></div>

<footer>
Odds: Unibet (Kambi), opgehaald __ODDSTIJD__ — markten "Correcte Score" en "Reguliere Speeltijd" = fulltime/90 min.<br>
Analyse per wedstrijd: bookmaker-odds + actuele research (vorm, blessures, set-piece-/penaltynemers, 28 juni 2026).<br>
Topscorer-regel Scorito: verdediger <b>4×</b> · middenvelder <b>2×</b> · aanvaller <b>1×</b> punten per doelpunt.<br>
<button class="reset" onclick="if(confirm('Alle keuzes terugzetten naar bookie-favoriet?')){localStorage.removeItem('wk26r32sel');location.reload()}">↺ reset alle keuzes</button>
</footer>
</div>
<script>
const D = __DATA__;
const SEL = JSON.parse(localStorage.getItem('wk26r32sel')||'{}');
const $ = (h)=>{const t=document.createElement('template');t.innerHTML=h.trim();return t.content.firstChild};
const esc = (s)=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const code = (t)=>D.codes[t]||t.slice(0,3).toUpperCase();
const isDraw = (sc)=>{const [a,b]=String(sc).split('-').map(Number);return a===b;};

function gekozen(m){
  if (SEL[m.nr]) return SEL[m.nr];
  return m.correct_score && m.correct_score.length ? m.correct_score[0].score : null;
}
function zet(nr, score){ SEL[nr]=score; localStorage.setItem('wk26r32sel', JSON.stringify(SEL)); render(); }

function kaart(m){
  const keuze = gekozen(m);
  const pv = D.previews[m.nr] || {};
  const k = $(`<div class="kaart" id="m${m.nr}"></div>`);
  k.append($(`<div class="kop">
    <div class="team"><span class="vlag">${D.flags[m.home]||'⚽'}</span><span><span class="code">${esc(code(m.home))}</span><span class="vol">${esc(m.home)}</span></span></div>
    <div class="tijd">${esc(m.day_nl)}<br>${esc(m.time_nl)} uur${pv.gelijk?`<br><span class="badge badge-${esc(pv.gelijk)}">gelijk-kans: ${esc(pv.gelijk)}</span>`:''}</div>
    <div class="team uit"><span class="vlag">${D.flags[m.away]||'⚽'}</span><span><span class="code">${esc(code(m.away))}</span><span class="vol">${esc(m.away)}</span></span></div>
  </div>`));

  const sc = $(`<div class="scores"></div>`);
  const open = k.dataset.open==='1';
  const max = open ? 10 : 4;
  (m.correct_score||[]).slice(0,max).forEach((cs,i)=>{
    const dr = isDraw(cs.score);
    const b = $(`<button class="sbtn ${dr?'draw':''} ${cs.score===keuze?'sel':''}">${i===0?'<span class="ster">★</span>':''}${dr?'🤝 ':''}${esc(cs.score)}<small>${cs.odds.toFixed(2)}×</small></button>`);
    b.onclick = ()=>zet(m.nr, cs.score);
    sc.append(b);
  });
  if ((m.correct_score||[]).length>4){
    const meer = $(`<button class="meer">${open?'minder':'meer scores'}</button>`);
    meer.onclick = ()=>{k.dataset.open = open?'0':'1'; render();};
    sc.append(meer);
  }
  const eigen = $(`<span class="eigen"><input placeholder="1-1" value="${keuze&&!(m.correct_score||[]).slice(0,10).some(c=>c.score===keuze)?esc(keuze):''}"><button class="meer">zet</button></span>`);
  eigen.querySelector('button').onclick = ()=>{
    const v = eigen.querySelector('input').value.trim();
    if(/^\d{1,2}-\d{1,2}$/.test(v)) zet(m.nr, v); else alert('Formaat: 1-1');
  };
  eigen.querySelector('input').onkeydown = (e)=>{if(e.key==='Enter')eigen.querySelector('button').click()};
  sc.append(eigen);
  k.append(sc);

  if (m.x12){
    const fav = Math.min(m.x12['1'], m.x12['X'], m.x12['2']);
    const c1 = m.x12['1']===fav?'w':'', cx = m.x12['X']===fav?'wd':'', c2 = m.x12['2']===fav?'w':'';
    k.append($(`<div class="toto">winst-odds (90 min): <span class="${c1}"><b>${esc(code(m.home))}</b> ${m.x12['1']}×</span> · <span class="${cx}"><b>🤝 gelijk</b> ${m.x12['X']}×</span> · <span class="${c2}"><b>${esc(code(m.away))}</b> ${m.x12['2']}×</span></div>`));
  }

  const vi = D.vi[m.nr];
  if (vi){
    k.append($(`<div class="vi ${vi.split?'visplit':''}">
      <span class="lbl">🎙️ VI · RONDJE WK — SULEY &amp; BAS</span>
      <span class="vpick">${esc(vi.pick)}${vi.score?` <span class="vsc">(${esc(vi.score)})</span>`:''}</span>
      <span class="vtxt">${esc(vi.tekst)}</span></div>`));
  }
  if (pv.analyse){
    k.append($(`<div class="analyse"><span class="lead">Advies 90 min: ${esc(pv.uitslag||'')}</span> — ${esc(pv.analyse)}</div>`));
  }
  if (pv.gelijk_txt){
    k.append($(`<div class="analyse" style="color:var(--draw);font-size:.85rem"><b>Gelijkspel-kans ${esc(pv.gelijk||'')}:</b> ${esc(pv.gelijk_txt)}</div>`));
  }
  if (pv.bless){
    k.append($(`<div class="bless">⚕️ ${esc(pv.bless)}</div>`));
  }
  if (pv.ts && pv.ts.length){
    const items = pv.ts.map(t=>`<li><span class="p pos-${esc(t[1].split('/')[0])}">${esc(t[1])}</span><b>${esc(t[0])}</b> — ${esc(t[2])}</li>`).join('');
    k.append($(`<div class="tscand"><span class="lbl">TOPSCORER-KANDIDATEN</span><ul>${items}</ul></div>`));
  }
  return k;
}

function renderTopscorers(){
  const ts = D.topscorers; const el = document.getElementById('topscorers');
  const advies = ts.advies;
  const byName = {}; ts.ranking.forEach(r=>byName[r[0]]=r);
  const picks = advies.map(nm=>{const r=byName[nm]; const pos=r[1].split('/')[0];
    return `<div class="pick"><span class="nm">${esc(r[0])}</span><span class="pos pos-${esc(pos)}">${esc(r[1])}</span>
      <div class="meta">${esc(r[2])} · anytime ${r[3]}× · value ${r[4]}</div>
      <div class="why">${esc(r[5])}</div></div>`;}).join('');
  const rows = ts.ranking.map((r,i)=>{const pos=r[1].split('/')[0]; const adv=advies.includes(r[0]);
    return `<tr${adv?' style="background:rgba(20,123,69,.06)"':''}><td class="r">${i+1}</td><td><span class="p pos-${esc(pos)}" style="font-size:.66rem;font-weight:700;border-radius:5px;padding:0 5px">${esc(r[1])}</span> ${adv?'✅ ':''}<b>${esc(r[0])}</b></td><td>${esc(r[2])}</td><td class="r">${r[3]}×</td><td class="r val">${r[4]}</td></tr>`;}).join('');
  const pickMatches = new Set(advies.map(nm=>byName[nm] && byName[nm][2]));
  const goals = (ts.goals||[]).map(g=>{
    const w = Math.round(((g.p3||0)-30)/(65-30)*100);
    const has = pickMatches.has(g.match);
    return `<div class="goalrow tier-${esc(g.tier)}"><span class="gm">${has?'🎯 ':''}${esc(g.match)}</span>
      <span class="gbarwrap"><span class="gbar" style="width:${Math.max(8,Math.min(100,w))}%"></span></span>
      <span class="gval">~${g.line} · ${g.p3}%</span></div>`;}).join('');
  el.innerHTML = `<h2>🎯 Topscorers — kies er 4</h2>
    <div class="sub">Value = positiemultiplier (VER 4× / MID 2× / AAN 1×) × scoringskans (Unibet anytime-odds). Hoog = meeste verwachte punten.</div>
    <div class="picks">${picks}</div>
    <div style="font-size:.85rem;color:var(--mut);margin-bottom:10px"><b style="color:var(--or)">Advies (veilig, lage variantie):</b> ${esc(ts.advies_txt||'')}</div>
    ${D.vi_topscorers?`<div class="vi" style="margin:0 0 12px"><span class="lbl">🎙️ VI · RONDJE WK — TOPSCORER-TIPS</span><span class="vtxt">${esc(D.vi_topscorers)}</span></div>`:''}
    <div class="goalsblock">
      <div class="gh">⚽ Waar verwacht de bookie de meeste doelpunten? <span>(verwacht totaal · kans op 3+ goals)</span></div>
      <div class="gnote">Kies je scorers bij voorkeur uit de bovenste (groene) duels — daar valt meer te scoren. 🎯 = een wedstrijd waar een adviespick in speelt.</div>
      ${goals}
    </div>
    <details class="box" style="margin:0"><summary>volledige value-ranking (top ${ts.ranking.length})</summary>
      <table><tr><th class="r">#</th><th>speler</th><th>wedstrijd</th><th class="r">anytime</th><th class="r">value</th></tr>${rows}</table>
    </details>`;
}

function renderDraws(){
  const d = D.draws; const el = document.getElementById('drawbox');
  const rows = d.per_toernooi.map(t=>`<tr><td>${esc(t[0])}</td><td class="r">${t[1]}/${t[2]}</td><td class="r">${t[3]}%</td></tr>`).join('');
  el.innerHTML = `<summary>📊 Hoe vaak staat een WK-knock-outduel gelijk na 90 min? (~${d.geaggregeerd_pct}%)</summary>
    <p style="margin:8px 0">${esc(d.kern)}</p>
    <table><tr><th>toernooi</th><th class="r">gelijk na 90'</th><th class="r">%</th></tr>${rows}</table>
    <p style="margin:10px 0 0"><b>Strategie:</b> ${esc(d.strategie)}</p>`;
}

function render(){
  const app = document.getElementById('app');
  const openState = {};
  document.querySelectorAll('.kaart').forEach(el=>{openState[el.id]=el.dataset.open;});
  app.innerHTML='';
  for (const m of D.matches){
    const c = kaart(m);
    if(openState['m'+m.nr]) c.dataset.open=openState['m'+m.nr];
    app.append(c);
  }
  const nav = document.getElementById('nav');
  if (!nav.childElementCount){
    nav.append($(`<a href="#topscorers">🎯 Topscorers</a>`));
    D.matches.forEach(m=>nav.append($(`<a href="#m${m.nr}">${esc(code(m.home))}-${esc(code(m.away))}</a>`)));
  }
}
renderTopscorers();
renderDraws();
render();
</script>
</body>
</html>"""

vitoernooi_html = ''
if DATA['vi_tournament']:
    vitoernooi_html = ('<div class="vi" style="margin:0 0 14px"><span class="lbl">🎙️ VI · RONDJE WK — EINDVOORSPELLING</span>'
                       '<span class="vtxt">' + html.escape(DATA['vi_tournament']) + '</span></div>')

page = (TEMPLATE
        .replace('__DATA__', json.dumps(DATA, ensure_ascii=False))
        .replace('__GEBOUWD__', DATA['gebouwd'])
        .replace('__VITOERNOOI__', vitoernooi_html)
        .replace('__ODDSTIJD__', str(DATA['oddstijd'] or '—')))

out = os.path.join(ROOT, 'wk2026-laatste32.html')
open(out, 'w', encoding='utf-8').write(page)
print(f'OK: {out}')
print(f'   wedstrijden: {len(odds["matches"])} | previews: {len(L32["previews"])} | topscorer-ranking: {len(L32["topscorers"]["ranking"])}')
