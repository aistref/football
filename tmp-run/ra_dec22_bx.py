"""Tweede fixturebron, correct gelezen: BetExplorer geeft `is_today` + een labeltekst `when`,
geen epoch. Deze stap zoekt duels die The Odds API /events NIET had — dat is de hele reden
dat er een tweede bron is (par. 3 Stage 1: probeer meerdere bronnen).
"""
import json, re
from datetime import date
from scripts import betexplorer, teamnames

DAY = date(2026, 12, 22)
rl = json.load(open("tmp-run/ra_dec22_runlist.json"))
ALIAS = {"Super Lig (TUR)": "Süper Lig (TUR)", "Primeira Liga (POR)": "Liga Portugal (POR)"}
TODAY_LBL = re.compile(r"^(today|22\.12\.)", re.I)

out, extra = {}, []
for naam in rl["mee"]:
    url = betexplorer.KNOWN_LEAGUE_URLS.get(ALIAS.get(naam, naam)) or betexplorer.KNOWN_LEAGUE_URLS.get(naam)
    if not url:
        out[naam] = {"url": None, "status": "geen slug", "rows": []}; continue
    try:
        ms = betexplorer.fetch_league_fixtures(url)
    except Exception as exc:
        out[naam] = {"url": url, "status": f"{type(exc).__name__}: {exc}", "rows": []}; continue
    rows = [{"home": m.home, "away": m.away, "odds": list(m.odds), "books": m.bookmakers,
             "when": m.when, "is_today": m.is_today,
             "vandaag": bool(m.is_today or TODAY_LBL.match((m.when or "").strip()))} for m in ms]
    out[naam] = {"url": url, "status": "ok", "rows": rows}
    vd = [r for r in rows if r["vandaag"]]
    print(f"{naam:30s} {len(rows):3d} rijen, {len(vd)} met een label van vandaag"
          + (f"  leeg tijdlabel: {sum(1 for r in rows if not (r['when'] or '').strip())}" if any(not (r['when'] or '').strip() for r in rows) else ""))
    # staat er een duel van vandaag dat /events niet had?
    have = {(teamnames.norm(r["home"]), teamnames.norm(r["away"])) for r in rl["per_comp"].get(naam, [])}
    for r in vd:
        if (teamnames.norm(r["home"]), teamnames.norm(r["away"])) not in have:
            extra.append((naam, r["home"], r["away"], r["when"], r["odds"]))

json.dump(out, open("tmp-run/ra_dec22_bx.json", "w"), indent=1, ensure_ascii=False)
print("\nduels die BetExplorer vandaag heeft en /events NIET:",
      extra if extra else "geen — de twee bronnen zijn het eens")
