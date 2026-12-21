"""Tweede fixturebron — Run B 21 dec 2026. BetExplorer geeft `is_today` + een labeltekst `when`,
geen epoch. Deze stap zoekt duels die The Odds API /events NIET had: vijf competities van deze
runlijst hebben helemaal geen sportkey (CZE, CRO, HUN, ROU, KKD), dus daar is dit de enige bron.
"""
import sys, json, re
sys.path.insert(0, ".")
from datetime import date
from scripts import betexplorer, teamnames

DAY = date(2026, 12, 21)
rl = json.load(open("tmp-run/rb_dec21_runlist.json"))
ALIAS = {
    "Czech First League (CZE)": "Czech First League (CZE)",
    "Série A (BRA)": "Série A (BRA)",
}
TODAY_LBL = re.compile(r"^(today|21\.12\.)", re.I)

out, extra = {}, []
for naam in rl["mee"]:
    url = betexplorer.KNOWN_LEAGUE_URLS.get(ALIAS.get(naam, naam)) or betexplorer.KNOWN_LEAGUE_URLS.get(naam)
    if not url:
        out[naam] = {"url": None, "status": "geen slug", "rows": []}
        print(f"{naam:32s} GEEN SLUG")
        continue
    try:
        ms = betexplorer.fetch_league_fixtures(url)
    except Exception as exc:
        out[naam] = {"url": url, "status": f"{type(exc).__name__}: {exc}", "rows": []}
        print(f"{naam:32s} FOUT {type(exc).__name__}: {str(exc)[:60]}")
        continue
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
            extra.append({"competition": naam, "home": r["home"], "away": r["away"],
                          "when": r["when"], "odds": r["odds"], "books": r["books"]})

json.dump(out, open("tmp-run/rb_dec21_bx.json", "w"), indent=1, ensure_ascii=False)
print("\nduels die BetExplorer vandaag heeft en /events NIET:")
if extra:
    for e in extra:
        print(f"  {e['competition']:30s} {e['home']} – {e['away']}  [{e['when']}]  {e['odds']} ({e['books']} boeken)")
else:
    print("  geen — de twee bronnen zijn het eens")
json.dump(extra, open("tmp-run/rb_dec21_bx_extra.json", "w"), indent=1, ensure_ascii=False)
