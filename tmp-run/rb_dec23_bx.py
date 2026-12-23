"""Tweede fixturebron voor Run B, 23 dec 2026 — BetExplorer over alle 17 competities.
BetExplorer geeft `is_today` + een labeltekst `when`, geen epoch. Deze stap zoekt duels
die The Odds API /events NIET had, en dekt de vijf competities zonder sportkey.
"""
import json, re
from datetime import date
from scripts import betexplorer, teamnames

DAY = date(2026, 12, 23)
rl = json.load(open("tmp-run/rb_dec23_runlist.json"))
TODAY_LBL = re.compile(r"^(today|23\.12\.)", re.I)

out, extra = {}, []
for naam in rl["runlist"]:
    url = betexplorer.KNOWN_LEAGUE_URLS.get(naam)
    if not url:
        out[naam] = {"url": None, "status": "geen slug", "rows": []}
        print(f"{naam:32s} GEEN SLUG"); continue
    try:
        ms = betexplorer.fetch_league_fixtures(url)
    except Exception as exc:
        out[naam] = {"url": url, "status": f"{type(exc).__name__}: {exc}", "rows": []}
        print(f"{naam:32s} {type(exc).__name__}: {exc}"); continue
    rows = [{"home": m.home, "away": m.away, "odds": list(m.odds), "books": m.bookmakers,
             "when": m.when, "is_today": m.is_today,
             "vandaag": bool(m.is_today or TODAY_LBL.match((m.when or "").strip()))} for m in ms]
    out[naam] = {"url": url, "status": "ok", "rows": rows}
    vd = [r for r in rows if r["vandaag"]]
    leeg = sum(1 for r in rows if not (r["when"] or "").strip())
    print(f"{naam:32s} {len(rows):3d} rijen, {len(vd)} met een label van vandaag"
          + (f"  (leeg tijdlabel: {leeg})" if leeg else ""))
    have = {(teamnames.norm(r["home"]), teamnames.norm(r["away"])) for r in rl["per_comp"].get(naam, [])}
    for r in vd:
        if (teamnames.norm(r["home"]), teamnames.norm(r["away"])) not in have:
            extra.append((naam, r["home"], r["away"], r["when"], r["odds"]))

json.dump(out, open("tmp-run/rb_dec23_bx.json", "w"), indent=1, ensure_ascii=False)
print("\nduels die BetExplorer vandaag heeft en /events NIET:")
print(json.dumps(extra, ensure_ascii=False, indent=1) if extra else "  geen — de twee bronnen zijn het eens")
