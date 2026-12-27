#!/usr/bin/env python3
"""Run B 27 dec 2026 — bulkinkoop h2h,spreads,totals voor de ene actieve competitie."""
import json, sys
sys.path.insert(0, "/home/user/football")
from scripts import oddsapi

SCRATCH = "/tmp/claude-0/-home-user-football/94ff2c31-9f0e-58bc-855a-bd57518485d1/scratchpad"
COMPS = {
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
