"""Stage 1 — één wedstrijdlijst uit twee bronnen, Run B 18 dec 2026.
The Odds API /events dekt twaalf van de zeventien competities; BetExplorer dekt ook de vijf
zonder sportkey (CZE, CRO, HUN, ROU, KKD). De vereniging is de daglijst van deze run.
"""
import json
from datetime import date
from scripts import teamnames

rl = json.load(open("tmp-run/rb_dec18_runlist.json"))
bx = json.load(open("tmp-run/rb_dec18_bx.json"))

COMPS = list(rl["per_comp"].keys())
merged = {}
for comp in COMPS:
    oa = rl["per_comp"].get(comp, [])
    bb = bx["per_comp"].get(comp, [])
    rows = []
    gebruikt_bx = set()
    for r in oa:
        hit = None
        for i, b in enumerate(bb):
            if i in gebruikt_bx:
                continue
            if b["kickoff_nl"] == r["kickoff_nl"]:
                hit = i; break
        if hit is not None:
            gebruikt_bx.add(hit)
            b = bb[hit]
            rows.append({**r, "bronnen": ["oddsapi_events", "betexplorer"],
                         "bx_home": b["home"], "bx_away": b["away"],
                         "bx_odds": b["odds"], "bx_bookmakers": b["bookmakers"]})
        else:
            rows.append({**r, "bronnen": ["oddsapi_events"]})
    for i, b in enumerate(bb):
        if i in gebruikt_bx:
            continue
        rows.append({"event_id": None, "home": b["home"], "away": b["away"],
                     "kickoff_nl": b["kickoff_nl"], "kickoff_utc": None,
                     "sport_key": None, "playable": True,
                     "al_afgetrapt_bij_deze_run": False,
                     "fixture_source": "betexplorer", "bronnen": ["betexplorer"],
                     "bx_home": b["home"], "bx_away": b["away"],
                     "bx_odds": b["odds"], "bx_bookmakers": b["bookmakers"]})
    rows.sort(key=lambda r: r["kickoff_nl"])
    merged[comp] = rows

tot = sum(len(v) for v in merged.values())
for comp, rows in merged.items():
    if rows:
        print(f"{comp:32s} {len(rows):2d}")
        for r in rows:
            print(f"    {r['kickoff_nl']}  {r['home']} – {r['away']}   bronnen={'+'.join(r['bronnen'])}")
print("\nTOTAAL duels in het inzetvenster (vereniging):", tot)
print("bevestigd door twee bronnen:",
      sum(1 for v in merged.values() for r in v if len(r["bronnen"]) == 2))
print("alleen BetExplorer:", sum(1 for v in merged.values() for r in v if r["bronnen"] == ["betexplorer"]))
print("alleen The Odds API:", sum(1 for v in merged.values() for r in v if r["bronnen"] == ["oddsapi_events"]))
json.dump(merged, open("tmp-run/rb_dec18_matches.json", "w"), indent=1, ensure_ascii=False)
