#!/usr/bin/env python3
"""Bouwt wk2026-invulhulp.html uit data/*.json — herdraaibaar zodra nieuwe data binnenkomt."""
import json, os, glob, html, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load(path, default=None):
    p = os.path.join(ROOT, path)
    if os.path.exists(p):
        try:
            with open(p, encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f'!! {path}: {e}')
    return default

fixtures = load('data/fixtures.json')
odds = load('data/odds.json', {'matches': [], 'fetched_at': None})
vi = load('data/experts/vi-podcast.json', {'groups': {}, 'tournament': {}})
poules = {}
for p in sorted(glob.glob(os.path.join(ROOT, 'data/experts/poule-*.json'))):
    try:
        d = json.load(open(p, encoding='utf-8'))
        poules[d['group']] = d
    except Exception as e:
        print(f'!! {p}: {e}')

regels_md = ''
rp = os.path.join(ROOT, 'data/scorito-regels.md')
if os.path.exists(rp):
    regels_md = open(rp, encoding='utf-8').read()

FLAG = {
 'Mexico':'🇲🇽','Zuid-Afrika':'🇿🇦','Zuid-Korea':'🇰🇷','Tsjechië':'🇨🇿','Canada':'🇨🇦',
 'Bosnië en Herzegovina':'🇧🇦','Qatar':'🇶🇦','Zwitserland':'🇨🇭','Brazilië':'🇧🇷','Marokko':'🇲🇦',
 'Haïti':'🇭🇹','Schotland':'🏴󠁧󠁢󠁳󠁣󠁴󠁿','Verenigde Staten':'🇺🇸','Paraguay':'🇵🇾','Australië':'🇦🇺',
 'Turkije':'🇹🇷','Duitsland':'🇩🇪','Curaçao':'🇨🇼','Ivoorkust':'🇨🇮','Ecuador':'🇪🇨',
 'Nederland':'🇳🇱','Japan':'🇯🇵','Zweden':'🇸🇪','Tunesië':'🇹🇳','België':'🇧🇪','Egypte':'🇪🇬',
 'Iran':'🇮🇷','Nieuw-Zeeland':'🇳🇿','Spanje':'🇪🇸','Kaapverdië':'🇨🇻','Saoedi-Arabië':'🇸🇦',
 'Uruguay':'🇺🇾','Frankrijk':'🇫🇷','Senegal':'🇸🇳','Irak':'🇮🇶','Noorwegen':'🇳🇴',
 'Argentinië':'🇦🇷','Algerije':'🇩🇿','Oostenrijk':'🇦🇹','Jordanië':'🇯🇴','Portugal':'🇵🇹',
 'DR Congo':'🇨🇩','Oezbekistan':'🇺🇿','Colombia':'🇨🇴','Engeland':'🏴󠁧󠁢󠁥󠁮󠁧󠁿','Kroatië':'🇭🇷',
 'Ghana':'🇬🇭','Panama':'🇵🇦'}

# indexen voor snelle lookup in JS
odds_by_nr = {m['nr']: m for m in odds.get('matches', []) if m.get('nr')}
codes = {}
for m in fixtures['matches']:
    codes[m['home']] = m['home_code']; codes[m['away']] = m['away_code']

DATA = {
    'fixtures': fixtures,
    'odds_by_nr': odds_by_nr,
    'odds_meta': {'fetched_at': odds.get('fetched_at'), 'source': odds.get('source')},
    'vi': vi,
    'poules': poules,
    'flags': FLAG,
    'codes': codes,
    'regels_md': regels_md,
    'gebouwd': datetime.datetime.now().strftime('%d-%m-%Y %H:%M'),
}

TEMPLATE = r"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>⚽ WK 2026 — Scorito Invulhulp</title>
<style>
:root{--bg:#eef1f4;--card:#ffffff;--card2:#f2f4f6;--line:#dde3e9;--tx:#1d2a36;--mut:#64707c;
--or:#147b45;--or2:#0e6437;--ok:#147b45;--warn:#b45309;}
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
.uitleg{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 16px;font-size:.9rem;margin-bottom:14px}
.uitleg b{color:var(--or)}
details.regels{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 16px;font-size:.88rem;margin-bottom:22px}
details.regels pre{white-space:pre-wrap;font-family:inherit;color:var(--mut)}
section.groep{margin-bottom:34px}
.groephead{display:flex;align-items:baseline;gap:12px;margin:0 0 10px;border-bottom:2px solid var(--or2);padding-bottom:6px}
.groephead h2{font-size:1.3rem;margin:0}
.groephead .teams{color:var(--mut);font-size:.82rem}
.gflex{display:grid;grid-template-columns:1fr;gap:12px}
@media(min-width:760px){.gflex{grid-template-columns:minmax(0,1fr) 270px;align-items:start}}
.stand{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 12px;position:sticky;top:64px}
.stand h3{margin:0 0 6px;font-size:.95rem;color:var(--or)}
.stand table{width:100%;border-collapse:collapse;font-size:.85rem}
.stand td,.stand th{padding:3px 4px;text-align:right;border-bottom:1px solid var(--line)}
.stand td:first-child,.stand th:first-child{text-align:left}
.stand tr.q td{color:var(--ok)}
.stand tr.nr3 td{color:var(--warn)}
.stand .tiewarn{color:var(--warn);font-size:.75rem;margin-top:6px;display:none}
.stand .legenda{color:var(--mut);font-size:.72rem;margin-top:6px}
.matches{display:flex;flex-direction:column;gap:12px}
.kaart{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px;box-shadow:0 1px 3px rgba(16,42,67,.06)}
.kop{display:flex;align-items:center;justify-content:space-between;gap:8px}
.team{display:flex;align-items:center;gap:8px;font-weight:600;font-size:1.02rem;min-width:0}
.team .vlag{font-size:1.5rem}
.team .code{display:block;font-size:1.02rem}
.team .vol{display:block;color:var(--mut);font-weight:400;font-size:.72rem;white-space:nowrap}
.team.uit{flex-direction:row-reverse;text-align:right}
.tijd{color:var(--mut);font-size:.82rem;text-align:center;white-space:nowrap}
.scores{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 4px;align-items:center}
.sbtn{background:var(--card2);border:1.5px solid var(--line);color:var(--tx);border-radius:10px;padding:7px 13px;font-size:1rem;font-weight:700;cursor:pointer;display:flex;flex-direction:column;align-items:center;min-width:64px}
.sbtn small{font-weight:400;color:var(--mut);font-size:.72rem}
.sbtn:hover{border-color:var(--or)}
.sbtn.sel{border-color:var(--or);background:rgba(20,123,69,.10)}
.sbtn.sel small{color:var(--or)}
.sbtn .ster{font-size:.7rem;color:var(--or)}
.meer{background:none;border:none;color:var(--mut);cursor:pointer;font-size:.8rem;text-decoration:underline}
.eigen{display:flex;gap:6px;align-items:center}
.eigen input{width:64px;background:var(--card2);border:1.5px solid var(--line);color:var(--tx);border-radius:10px;padding:8px;font-size:.95rem;text-align:center}
.geenodds{color:var(--warn);font-size:.85rem;margin:10px 0 4px}
.toto{color:var(--mut);font-size:.84rem;margin:4px 0 0;background:var(--card2);border-radius:8px;padding:5px 10px;display:inline-block}
.toto b{color:var(--tx)}
.toto .w{color:var(--or);font-weight:700}
.vi{border-left:3px solid var(--or);background:rgba(20,123,69,.07);border-radius:0 10px 10px 0;padding:8px 12px;margin:10px 0 0;font-size:.88rem}
.vi .lbl{color:var(--or);font-weight:700;font-size:.78rem;letter-spacing:.4px}
.vi .vsp{font-weight:700}
.vi .q{color:var(--mut);font-style:italic;display:block;margin-top:2px}
.exp{margin-top:8px;font-size:.85rem}
.exp summary{cursor:pointer;color:var(--mut)}
.exp ul{margin:6px 0 2px;padding-left:18px}
.exp li{margin-bottom:4px}
.exp .bron{color:var(--or);font-weight:600}
.exp a{color:var(--mut);font-size:.75rem;text-decoration:none}
.exp .pred{font-weight:700;color:var(--tx)}
.landctx{color:var(--mut)}
.gfsum{background:var(--card);border:1px dashed var(--line);border-radius:10px;padding:8px 12px;margin-bottom:10px;font-size:.85rem;color:var(--mut)}
.gfsum b{color:var(--tx)}
.vipanel{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--or);border-radius:10px;padding:10px 14px;margin-bottom:10px;font-size:.9rem;box-shadow:0 1px 3px rgba(16,42,67,.06)}
.vipanel .lbl{color:var(--or);font-weight:700;font-size:.78rem;letter-spacing:.4px}
.vipanel .vstand{margin-top:4px}
.vipanel .vtxt{color:var(--mut);margin-top:4px}
footer{color:var(--mut);font-size:.78rem;margin-top:40px;border-top:1px solid var(--line);padding-top:12px}
.reset{background:none;border:1px solid var(--line);color:var(--mut);border-radius:8px;padding:4px 10px;cursor:pointer;font-size:.78rem}
.reset:hover{border-color:var(--warn);color:var(--warn)}
</style>
</head>
<body>
<header><div class="wrap">
<h1>⚽ WK 2026 Invulhulp <small>· odds: Unibet · experts: VI-podcast eerst · gebouwd __GEBOUWD__</small></h1>
<nav id="nav"></nav>
</div></header>
<div class="wrap">
<div class="uitleg">
<b>Zo werkt het:</b> per wedstrijd staan de meest waarschijnlijke uitslagen volgens Unibet (laagste odd = grootste kans, gemarkeerd met ★). De <b>groene selectie</b> is jouw keuze — klik een andere score (of vul zelf in) en de <b>poulestand rechts rekent live mee</b>. Keuzes worden lokaal bewaard. Vul daarna alles over in Scorito.
</div>
__REGELS__
<div id="app"></div>
<footer>
Odds: __ODDSBRON__ · opgehaald __ODDSTIJD__. Odds ×: hoe lager, hoe waarschijnlijker volgens de bookmaker.<br>
Expertbronnen per wedstrijd gelinkt. VI = Voetbal International liveshow (Bas van der Hoven &amp; Suleyman Öztürk).<br>
<button class="reset" onclick="if(confirm('Alle keuzes terugzetten naar bookie-favoriet?')){localStorage.removeItem('wk26sel');location.reload()}">↺ reset alle keuzes</button>
</footer>
</div>
<script>
const D = __DATA__;
const SEL = JSON.parse(localStorage.getItem('wk26sel')||'{}');
const $ = (h)=>{const t=document.createElement('template');t.innerHTML=h.trim();return t.content.firstChild};
const esc = (s)=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

const groepen = Object.keys(D.fixtures.groups).sort();
const perGroep = {};
for (const m of D.fixtures.matches) (perGroep[m.group] ||= []).push(m);
for (const g of groepen) perGroep[g].sort((a,b)=>(a.date_nl+a.time_nl).localeCompare(b.date_nl+b.time_nl));

function gekozen(m){
  if (SEL[m.nr]) return SEL[m.nr];
  const o = D.odds_by_nr[m.nr];
  return o && o.correct_score && o.correct_score.length ? o.correct_score[0].score : null;
}
function zet(nr, score){ SEL[nr]=score; localStorage.setItem('wk26sel', JSON.stringify(SEL)); render(); }

function standVan(g){
  const t = {};
  for (const naam of D.fixtures.groups[g]) t[naam]={team:naam,p:0,pt:0,gf:0,ga:0};
  const h2h = {};
  for (const m of perGroep[g]){
    const sc = gekozen(m); if(!sc) continue;
    const [a,b] = sc.split('-').map(Number); if(isNaN(a)||isNaN(b)) continue;
    const H=t[m.home],A=t[m.away];
    H.p++;A.p++;H.gf+=a;H.ga+=b;A.gf+=b;A.ga+=a;
    if(a>b){H.pt+=3;(h2h[m.home]??={})[m.away]=3;(h2h[m.away]??={})[m.home]=0}
    else if(a<b){A.pt+=3;(h2h[m.away]??={})[m.home]=3;(h2h[m.home]??={})[m.away]=0}
    else {H.pt++;A.pt++;(h2h[m.home]??={})[m.away]=1;(h2h[m.away]??={})[m.home]=1}
  }
  const rows = Object.values(t);
  rows.sort((x,y)=> y.pt-x.pt || (y.gf-y.ga)-(x.gf-x.ga) || y.gf-x.gf ||
    ((h2h[y.team]||{})[x.team]??0)-((h2h[x.team]||{})[y.team]??0) || x.team.localeCompare(y.team));
  let tie=false;
  for(let i=0;i<rows.length-1;i++){const a=rows[i],b=rows[i+1];
    if(a.pt===b.pt && (a.gf-a.ga)===(b.gf-b.ga) && a.gf===b.gf) tie=true;}
  return {rows, tie};
}

function viVoorMatch(g, m){
  const vg = (D.vi.groups||{})[g]; if(!vg||!vg.matches) return null;
  return vg.matches.find(x=> (x.home===m.home&&x.away===m.away)||(x.home===m.away&&x.away===m.home)) || null;
}
function expVoorMatch(g, m){
  const pg = D.poules[g]; if(!pg||!pg.matches) return null;
  return pg.matches.find(x=> (x.home===m.home&&x.away===m.away)||(x.home===m.away&&x.away===m.home)) || null;
}

function kaart(g, m){
  const o = D.odds_by_nr[m.nr];
  const keuze = gekozen(m);
  const k = $(`<div class="kaart" id="m${m.nr}"></div>`);
  k.append($(`<div class="kop">
    <div class="team"><span class="vlag">${D.flags[m.home]||'⚽'}</span><span><span class="code">${esc(m.home_code)}</span><span class="vol">${esc(m.home)}</span></span></div>
    <div class="tijd">${esc(m.day_nl)}<br>${esc(m.time_nl)} uur</div>
    <div class="team uit"><span class="vlag">${D.flags[m.away]||'⚽'}</span><span><span class="code">${esc(m.away_code)}</span><span class="vol">${esc(m.away)}</span></span></div>
  </div>`));
  const sc = $(`<div class="scores"></div>`);
  if (o && o.correct_score && o.correct_score.length){
    const max = k.dataset.open==='1' ? 8 : 3;
    o.correct_score.slice(0, max).forEach((cs,i)=>{
      const b = $(`<button class="sbtn ${cs.score===keuze?'sel':''}">${i===0?'<span class="ster">★ favoriet</span>':''}${esc(cs.score)}<small>${cs.odds.toFixed(2)}×</small></button>`);
      b.onclick = ()=>zet(m.nr, cs.score);
      sc.append(b);
    });
    if (o.correct_score.length>3){
      const meer = $(`<button class="meer">${k.dataset.open==='1'?'minder':'meer scores'}</button>`);
      meer.onclick = ()=>{k.dataset.open = k.dataset.open==='1'?'0':'1'; render();};
      sc.append(meer);
    }
  } else {
    sc.append($(`<div class="geenodds">⚠ nog geen Unibet-odds — kies zelf een score</div>`));
  }
  const eigen = $(`<span class="eigen"><input placeholder="2-1" value="${keuze&&o&&o.correct_score&&!o.correct_score.slice(0,8).some(c=>c.score===keuze)?esc(keuze):''}"><button class="meer">zet</button></span>`);
  eigen.querySelector('button').onclick = ()=>{
    const v = eigen.querySelector('input').value.trim();
    if(/^\d{1,2}-\d{1,2}$/.test(v)) zet(m.nr, v); else alert('Formaat: 2-1');
  };
  eigen.querySelector('input').onkeydown = (e)=>{if(e.key==='Enter')eigen.querySelector('button').click()};
  sc.append(eigen);
  k.append(sc);
  if (o && o.x12){
    const fav = Math.min(o.x12['1'], o.x12['X'], o.x12['2']);
    const cl = (v)=> v===fav ? 'w' : '';
    k.append($(`<div class="toto">winst-odds: <span class="${cl(o.x12['1'])}"><b>${esc(m.home_code)}</b> ${o.x12['1']}×</span> · <span class="${cl(o.x12['X'])}"><b>gelijk</b> ${o.x12['X']}×</span> · <span class="${cl(o.x12['2'])}"><b>${esc(m.away_code)}</b> ${o.x12['2']}×</span> <span style="opacity:.65">(exacte uitslag = 1,5× toto-punten)</span></div>`));
  }

  const vim = viVoorMatch(g, m);
  if (vim){
    k.append($(`<div class="vi"><span class="lbl">VI · SULEY &amp; BAS</span> — <span class="vsp">${esc(vim.voorspelling||'')}</span>
      ${(vim.quotes||[]).map(q=>`<span class="q">"${esc(q.quote)}" — ${esc(q.wie)}</span>`).join('')}</div>`));
  }

  const em = expVoorMatch(g, m);
  const pg = D.poules[g];
  let inner = '';
  if (em && em.expert_notes && em.expert_notes.length){
    inner += '<ul>'+em.expert_notes.map(n=>`<li><span class="bron">${esc(n.source)}</span>: ${n.prediction?`<span class="pred">${esc(n.prediction)}</span> — `:''}${esc(n.note||'')} ${n.url?`<a href="${esc(n.url)}" target="_blank">[bron]</a>`:''}</li>`).join('')+'</ul>';
  }
  if (pg && pg.countries){
    const ctx = [m.home, m.away].filter(t=>pg.countries[t]).map(t=>`<li class="landctx"><b>${esc(t)}:</b> ${esc(pg.countries[t].samenvatting||'')}</li>`).join('');
    if (ctx) inner += '<ul>'+ctx+'</ul>';
  }
  if (inner){
    const n = (em&&em.expert_notes)?em.expert_notes.length:0;
    k.append($(`<details class="exp" ${k.dataset.expOpen==='1'?'open':''}><summary>overige experts &amp; context (${n})</summary>${inner}</details>`));
  }
  return k;
}

function render(){
  const app = document.getElementById('app');
  const open = {};   // bewaar open/dicht status
  document.querySelectorAll('.kaart').forEach(el=>{open[el.id]={o:el.dataset.open, e:el.querySelector('.exp')?.open?'1':'0'}});
  app.innerHTML='';
  for (const g of groepen){
    const sec = $(`<section class="groep" id="groep${g}"></section>`);
    sec.append($(`<div class="groephead"><h2>Groep ${g}</h2><span class="teams">${D.fixtures.groups[g].map(t=>(D.flags[t]||'')+' '+t).join(' · ')}</span></div>`));
    const pg = D.poules[g], vg=(D.vi.groups||{})[g];
    const flex = $(`<div class="gflex"></div>`);
    const links = $(`<div></div>`);
    if (vg && (vg.samenvatting || vg.eindstand_voorspelling)){
      links.append($(`<div class="vipanel"><span class="lbl">VI · SULEY &amp; BAS OVER GROEP ${g}</span>
        ${vg.eindstand_voorspelling?`<div class="vstand"><b>VI verwacht:</b> ${vg.eindstand_voorspelling.map(esc).join(' → ')}</div>`:''}
        ${vg.samenvatting?`<div class="vtxt">${esc(vg.samenvatting)}</div>`:''}</div>`));
    }
    let gf='';
    if (pg && pg.group_forecast && pg.group_forecast.volgorde) gf += `<b>Overige experts:</b> ${pg.group_forecast.volgorde.map(esc).join(' → ')} <span>(${esc((pg.group_forecast.bronnen||[]).length?new URL(pg.group_forecast.bronnen[0]).hostname.replace('www.',''):'')})</span>`;
    if (gf) links.append($(`<div class="gfsum">${gf}</div>`));
    const mats = $(`<div class="matches"></div>`);
    for (const m of perGroep[g]){
      const c = kaart(g, m);
      if(open['m'+m.nr]){c.dataset.open=open['m'+m.nr].o; if(open['m'+m.nr].e==='1'){const d=c.querySelector('.exp'); if(d)d.open=true;}}
      mats.append(c);
    }
    links.append(mats);
    flex.append(links);
    const {rows, tie} = standVan(g);
    const st = $(`<div class="stand"><h3>Eindstand groep ${g} <small>(jouw keuzes)</small></h3>
      <table><tr><th>#</th><th style="text-align:left">team</th><th>ptn</th><th>+/-</th><th>dpt</th></tr>
      ${rows.map((r,i)=>`<tr class="${i<2?'q':i===2?'nr3':''}"><td>${i+1}</td><td>${D.flags[r.team]||''} ${esc(r.team)}</td><td>${r.pt}</td><td>${r.gf-r.ga>0?'+':''}${r.gf-r.ga}</td><td>${r.gf}</td></tr>`).join('')}</table>
      <div class="tiewarn" style="display:${tie?'block':'none'}">⚠ teams volledig gelijk — volgorde kan in Scorito anders uitpakken</div>
      <div class="legenda">groen = door (top 2) · geel = mogelijk door als beste nr. 3</div></div>`);
    flex.append(st);
    sec.append(flex);
    app.append(sec);
  }
  // her-render bewaart open-states via dataset hierboven
  const nav = document.getElementById('nav');
  if (!nav.childElementCount) groepen.forEach(g=>nav.append($(`<a href="#groep${g}">${g}</a>`)));
}
render();
</script>
</body>
</html>"""

regels_html = ''
if regels_md:
    regels_html = ('<details class="regels"><summary><b>Scorito-puntentelling</b> (klik voor regels)</summary><pre>'
                   + html.escape(regels_md) + '</pre></details>')

page = (TEMPLATE
        .replace('__DATA__', json.dumps(DATA, ensure_ascii=False))
        .replace('__GEBOUWD__', DATA['gebouwd'])
        .replace('__REGELS__', regels_html)
        .replace('__ODDSBRON__', html.escape(str(odds.get('source') or 'nog niet opgehaald')))
        .replace('__ODDSTIJD__', html.escape(str(odds.get('fetched_at') or '—'))))

out = os.path.join(ROOT, 'wk2026-invulhulp.html')
open(out, 'w', encoding='utf-8').write(page)
ms = len(fixtures['matches'])
mo = len(odds_by_nr)
print(f'OK: {out}')
print(f'   wedstrijden: {ms} | met odds: {mo} | VI-groepen: {len([g for g,v in (vi.get("groups") or {}).items() if v.get("besproken")])} | poule-research: {sorted(poules.keys())}')
