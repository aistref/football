"""Stage 1+2 — Run B 26 dec 2026. Daglijst uit de ESPN site-API, inzetvenster uit runwindow.

Tweede Kerstdag: de Engelse League One en League Two spelen hun volledige Boxing Day-ronde en de
Serie B opent zijn speelronde met één duel. De twaalf overige competities van de runlijst liggen in
winterstop of hebben hun kalenderjaarseizoen afgesloten. Fotmob geeft 403 (vijfentwintigste dag),
dus de daglijst komt van ESPN, The Odds API /events en BetExplorer.
"""
import json
from datetime import date

SCRATCH = "/tmp/claude-0/-home-user-football/6148e34b-3981-5727-a2c7-e8e12c3d7b0b/scratchpad"
DAY = date(2026, 12, 26)
src = json.load(open(f"{SCRATCH}/rb_fixtures.json"))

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
json.dump(out, open("tmp-run/rb_dec26_runlist.json", "w"), indent=1, ensure_ascii=False)
print(f"{out['n_duels']} duels in {len(per_comp)} competities")
for c, rows in per_comp.items():
    print(f"  {c:30s} {len(rows)}")
