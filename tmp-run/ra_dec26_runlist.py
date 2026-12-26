"""Stage 1+2 — Run A 26 dec 2026. Daglijst uit de ESPN site-API, inzetvenster uit runwindow.

Tweede Kerstdag: de Engelse en Schotse competities spelen hun Boxing Day-ronde. Fotmob geeft nog
steeds 403 (vijfentwintigste dag), dus de daglijst komt van ESPN en de prijskant van The Odds API;
die twee zijn onafhankelijk en tellen hier als de tweede bron van par. 1 poort 5.
"""
import json
from datetime import date

DAY = date(2026, 12, 26)
src = json.load(open("/tmp/claude-0/-home-user-football/9394433b-a346-550d-a873-77ff3b64b0fa/scratchpad/ra_fixtures.json"))

per_comp = {}
for m in src["rows"]:
    per_comp.setdefault(m["competition"], []).append({
        "home": m["home"], "away": m["away"], "kickoff_utc": m["kickoff_utc"],
        "kickoff_nl": m["kickoff_nl"], "playable": m["playable"], "espn_id": m["espn_id"],
    })
for rows in per_comp.values():
    rows.sort(key=lambda r: r["kickoff_utc"])

out = {"day": DAY.isoformat(), "per_comp": per_comp,
       "leeg": src["leeg"], "fouten": src["fouten"],
       "n_duels": sum(len(v) for v in per_comp.values())}
json.dump(out, open("tmp-run/ra_dec26_runlist.json", "w"), indent=1, ensure_ascii=False)
print(f"{out['n_duels']} duels in {len(per_comp)} competities")
for c, rows in per_comp.items():
    print(f"  {c:30s} {len(rows)}")
