"""Stage 1+2 — Run A 27 dec 2026. Daglijst uit de ESPN site-API, inzetvenster uit runwindow.

Zondag na Tweede Kerstdag: de Premier League speelt vier duels, de Belgische competitie een
volle ronde, Schotland en Portugal elk een. Fotmob geeft nog 403 (zesentwintigste dag), dus de
daglijst komt van ESPN en de prijskant van The Odds API.
"""
import json
from datetime import date

DAY = date(2026, 12, 27)
src = json.load(open("/tmp/claude-0/-home-user-football/62ceddeb-015e-5ec9-992a-ad08c9989622/scratchpad/ra_fixtures.json"))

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
json.dump(out, open("tmp-run/ra_dec27_runlist.json", "w"), indent=1, ensure_ascii=False)
print(f"{out['n_duels']} duels in {len(per_comp)} competities")
for c, rows in per_comp.items():
    print(f"  {c:30s} {len(rows)}")
