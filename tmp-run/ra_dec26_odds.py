#!/usr/bin/env python3
"""Run A 26 dec 2026 — bulkinkoop h2h,spreads,totals voor de vier actieve competities."""
import json, sys
from datetime import date
sys.path.insert(0, "/home/user/football")
from scripts import oddsapi

COMPS = {
    "Premier League (ENG)": "soccer_epl",
    "Championship (ENG)": "soccer_efl_champ",
    "Scottish Premiership (SCO)": "soccer_spl",
    "Belgian Pro League (BEL)": "soccer_belgium_first_div",
}

out, meta = {}, {}
for naam, key in COMPS.items():
    try:
        r = oddsapi.fetch_bulk(key, ["h2h", "spreads", "totals"], regions="eu")
        out[naam] = r.data
        meta[naam] = {"events": len(r.data), "remaining": r.requests_remaining, "used": r.requests_used}
        print(f"{naam:30s} {len(r.data):3d} events   rest {r.requests_remaining}")
    except Exception as e:
        meta[naam] = {"fout": f"{type(e).__name__}: {e}"}
        print(f"{naam:30s} FOUT {type(e).__name__}: {e}")

with open("/tmp/claude-0/-home-user-football/9394433b-a346-550d-a873-77ff3b64b0fa/scratchpad/ra_odds.json", "w") as f:
    json.dump({"events": out, "meta": meta}, f, ensure_ascii=False)
print("\nmeta:", json.dumps(meta, ensure_ascii=False))
