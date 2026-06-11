# Scorito WK 2026 — Invulhulp groepsfase

**Datum:** 11 juni 2026 · **Deadline: vanavond 21:00** (openingswedstrijd Mexico – Zuid-Afrika)
**Doel:** vóór ~20:15 een HTML-overzichtspagina waarmee Jesse alle 72 groepswedstrijden + poulestanden in Scorito kan invullen.

## Wat de pagina per wedstrijd toont

1. **Top 3 meest waarschijnlijke scores** volgens Unibet (juiste-uitslag-markt, laagste odds eerst), incl. de odds zelf
2. **Expertsamenvatting** — **altijd eerst: de VI-podcast** (transcripten in `transcripts/`, weegt het zwaarst), daarna pas de overige experts (AD, NOS, ESPN, BBC e.a.) over deze wedstrijd of de betrokken landen
3. **Klikbare scorekeuze** — standaard staat de laagste-odd-score geselecteerd; kies je een andere, dan rekent de pagina de eindstand van de poule live opnieuw uit

Per poule: alle 6 wedstrijden + de berekende eindstand op basis van jouw (aangeklikte) keuzes.

**Indeling zoals Scorito:** per poule een blok ("Groep A" t/m "Groep L"), daarbinnen de wedstrijden **gesorteerd op datum/tijd** met dag + NL-tijd zichtbaar per wedstrijdkaart (zoals "do 11 jun, 21:00 uur") en de Scorito-landcodes (MEX, ZAF, ZKO, …) naast de volledige namen — zo loopt het invullen kaart-voor-kaart synchroon met Scorito.

## Stappenplan

| # | Stap | Tijd | Verificatie |
|---|------|------|-------------|
| 1 | Speelschema: alle 72 wedstrijden (poule, datum, NL-tijd) → `data/fixtures.json` | ~15 min | 72 wedstrijden, 12 poules × 6 |
| 2 | Unibet-odds via Kambi JSON-API → `data/odds.json` (top 3 scores/wedstrijd) | ~45 min | elke wedstrijd 3 scores met odds |
| 3 | Experts: eerst VI-podcasttranscript(en) uit `transcripts/` verwerken, dan 6 parallelle research-agents (elk 2 poules), per wedstrijd → `data/experts/` | ~60–75 min | per wedstrijd minimaal landenanalyse; VI staat overal bovenaan |
| 4 | HTML bouwen: één zelfstandig bestand `wk2026-invulhulp.html` | ~30 min | opent lokaal, standberekening klopt |
| 5 | Topscoorders | ná vanavond | aparte sessie |

Stap 2 en 3 draaien parallel.

## Technische keuzes

- **Odds-bron, optie A (gekozen):** Unibet draait op het Kambi-platform; de site haalt odds uit een publieke JSON-API (`*.kambicdn.com`). Direct uitlezen met een script = exact dezelfde data als unibet.nl, alle 72 markten in minuten.
- **Optie B (fallback):** unibet.nl via Chrome-browser pagina voor pagina uitlezen. Traag, alleen als A faalt.
- **Optie C (noodscenario):** odds-aggregator (Oddspedia e.d.). Minder exact "Unibet".
- **HTML:** één bestand, vanilla JS, geen build-tooling. Standberekening: 3 ptn winst / 1 gelijk, doelsaldo, doelpunten — FIFA-regels voor onderlinge resultaten als tiebreaker benaderen we; bij gelijke stand toont de pagina dit als "let op".
- **Experts:** de VI-podcast (transcripten in `transcripts/`) is de primaire bron en staat per wedstrijd altijd als eerste, duidelijk gelabeld; online gevonden experts komen daarna. Waar per wedstrijd niets te vinden is (kleine landen), terugvallen op analyse per land — conform afspraak.

## Risico's

- **Kambi-API geblokkeerd/anders dan verwacht** → ~20 min verlies, dan optie B.
- **Dunne expertdata** bij kleine wedstrijden (bijv. Haïti–Schotland) — onvermijdelijk.
- **Scorito-puntentelling** (toto vs. exacte uitslag) zoeken we tijdens stap 3 op en tonen we bovenaan de pagina, zodat de keuzestrategie (veilige 1-0 vs. waarschijnlijke 2-1) onderbouwd is.

## Buiten scope (nu)

- Topscoorders (stap 5, na vanavond — deadline daarvoor checken we dan)
- Knock-outfase-voorspellingen
- Automatisch invullen van Scorito zelf (Jesse vult handmatig in)
