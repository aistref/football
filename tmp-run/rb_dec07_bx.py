"""Tweede fixturebron (BetExplorer) + het gratis 1X2-marktgemiddelde — Run B 7 dec 2026.

Twee rollen, en de eerste is deze run belangrijker dan ooit:
 1. bevestigen van de daglijst van The Odds API /events (een lege /events-lijst is niet van een
    lege kalender te onderscheiden — §3 Stage 1);
 2. de ENIGE fixturebron voor de vijf competities zonder sportkey (CZE, CRO, HUN, ROU, KKD).
BetExplorer geeft `is_today` + een labeltekst `when`, geen epoch — zie ra_dec07_bx2.py van Run A.
"""
import json, re
from datetime import date
from scripts import betexplorer, teamnames

DAY = date(2026, 12, 7)
rl = json.load(open("tmp-run/rb_dec07_runlist.json"))
TODAY_LBL = re.compile(r"^(today|07\.12\.)", re.I)

out, extra = {}, []
for naam in rl["mee"]:
    url = betexplorer.KNOWN_LEAGUE_URLS.get(naam)
    if not url:
        out[naam] = {"url": None, "status": "geen slug", "rows": []}
        print(f"{naam:32s} GEEN SLUG"); continue
    try:
        ms = betexplorer.fetch_league_fixtures(url)
    except Exception as exc:
        out[naam] = {"url": url, "status": f"{type(exc).__name__}: {exc}", "rows": []}
        print(f"{naam:32s} FOUT {type(exc).__name__}: {str(exc)[:60]}"); continue
    rows = [{"home": m.home, "away": m.away, "odds": list(m.odds), "books": m.bookmakers,
             "when": m.when, "is_today": m.is_today,
             "vandaag": bool(m.is_today or TODAY_LBL.match((m.when or "").strip()))} for m in ms]
    out[naam] = {"url": url, "status": "ok", "rows": rows}
    vd = [r for r in rows if r["vandaag"]]
    print(f"{naam:32s} {len(rows):3d} rijen, {len(vd)} met een label van vandaag")
    have = {(teamnames.norm(r["home"]), teamnames.norm(r["away"])) for r in rl["per_comp"].get(naam, [])}
    for r in vd:
        if (teamnames.norm(r["home"]), teamnames.norm(r["away"])) not in have:
            extra.append((naam, r["home"], r["away"], r["when"], r["odds"]))

json.dump(out, open("tmp-run/rb_dec07_bx.json", "w"), indent=1, ensure_ascii=False)
print("\nduels die BetExplorer vandaag heeft en /events NIET:")
for e in extra: print("   ", e)
if not extra: print("    geen — de twee bronnen zijn het eens")

print("\n--- bevestiging per duel uit /events ---")
n_ok = n_tot = 0
for naam, rows in rl["per_comp"].items():
    bx = [b for b in out.get(naam, {}).get("rows", []) if b["vandaag"]]
    for r in rows:
        n_tot += 1
        h, a = teamnames.norm(r["home"]), teamnames.norm(r["away"])
        hit = next((b for b in bx if teamnames.norm(b["home"]) == h and teamnames.norm(b["away"]) == a), None)
        n_ok += hit is not None
        print(f"  {r['kickoff_nl']}  {naam[:24]:24s} {r['home']} – {r['away']}: "
              + (f"BX 1X2 {hit['odds']} ({hit['books']} boeken)" if hit else "NIET bij BetExplorer"))
print(f"bevestigd door een tweede bron: {n_ok} van {n_tot}")
