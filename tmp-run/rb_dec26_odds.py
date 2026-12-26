#!/usr/bin/env python3
"""Run B 26 dec 2026 — bulkinkoop h2h,spreads,totals voor de drie actieve competities."""
import json, sys
sys.path.insert(0, "/home/user/football")
from scripts import oddsapi

SCRATCH = "/tmp/claude-0/-home-user-football/6148e34b-3981-5727-a2c7-e8e12c3d7b0b/scratchpad"
COMPS = {
    "English League One (ENG)": "soccer_england_league1",
    "English League Two (ENG)": "soccer_england_league2",
    "Serie B (ITA)": "soccer_italy_serie_b",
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

with open(f"{SCRATCH}/rb_odds.json", "w") as f:
    json.dump({"events": out, "meta": meta}, f, ensure_ascii=False)
print("\nmeta:", json.dumps(meta, ensure_ascii=False))
