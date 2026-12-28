"""Stage 1+2 — Run A 28 dec 2026. Daglijst uit de ESPN site-API, inzetvenster uit runwindow.

Maandag: alleen de Primeira Liga speelt binnen het inzetvenster, met drie duels. De Engelse
rondes (3 in de Premier League, 12 in de Championship) staan op 29 december in de avond en
vallen dus buiten [08:00 NL 28 dec, 08:00 NL 29 dec) — die horen bij de run van morgen.
Fotmob geeft nog 403 (zevenentwintigste dag), dus de daglijst komt van ESPN en de prijskant
van The Odds API.
"""
import json
from datetime import date

DAY = date(2026, 12, 28)
src = json.load(open("/tmp/claude-0/-home-user-football/94fdc430-6af4-53c4-ae3b-c070b07828c4/scratchpad/ra_fixtures.json"))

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
json.dump(out, open("tmp-run/ra_dec28_runlist.json", "w"), indent=1, ensure_ascii=False)
print(f"{out['n_duels']} duels in {len(per_comp)} competities")
for c, rows in per_comp.items():
    print(f"  {c:30s} {len(rows)}")
