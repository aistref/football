"""Tweede fixturebron (§3 Stage 1: probeer meerdere bronnen). Voor de vijf competities zonder
sportkey is BetExplorer de ENIGE bron — zowel voor de fixtures als voor 1X2 (§1a).
"""
import json, re
from datetime import date
from scripts import betexplorer, teamnames

DAY = date(2026, 12, 12)
rl = json.load(open("tmp-run/rb_dec12_runlist.json"))
TODAY_LBL = re.compile(r"^(today|12\.12\.)", re.I)

out, extra = {}, []
for naam in rl["runlist"]:
    url = betexplorer.KNOWN_LEAGUE_URLS.get(naam)
    if not url:
        out[naam] = {"url": None, "status": "geen slug", "rows": []}
        print(f"{naam:34s} GEEN SLUG")
        continue
    try:
        ms = betexplorer.fetch_league_fixtures(url)
    except Exception as exc:
        out[naam] = {"url": url, "status": f"{type(exc).__name__}: {exc}", "rows": []}
        print(f"{naam:34s} {type(exc).__name__}: {exc}")
        continue
    rows = [{"home": m.home, "away": m.away, "odds": list(m.odds), "books": m.bookmakers,
             "when": m.when, "is_today": m.is_today,
             "vandaag": bool(m.is_today or TODAY_LBL.match((m.when or "").strip()))} for m in ms]
    out[naam] = {"url": url, "status": "ok", "rows": rows}
    vd = [r for r in rows if r["vandaag"]]
    print(f"{naam:34s} {len(rows):3d} rijen, {len(vd)} met een label van vandaag")
    have = {(teamnames.norm(r["home"]), teamnames.norm(r["away"])) for r in rl["per_comp"].get(naam, [])}
    for r in vd:
        if (teamnames.norm(r["home"]), teamnames.norm(r["away"])) not in have:
            extra.append((naam, r["home"], r["away"], r["when"], r["odds"]))

json.dump(out, open("tmp-run/rb_dec12_bx.json", "w"), indent=1, ensure_ascii=False)
print("\nduels die BetExplorer vandaag heeft en /events NIET:")
for e in extra:
    print("  ", e)
if not extra:
    print("   geen — de twee bronnen zijn het eens")
