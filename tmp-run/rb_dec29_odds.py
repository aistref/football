#!/usr/bin/env python3
"""Run B 29 dec 2026 — bulkinkoop h2h,spreads,totals voor de twee actieve competities."""
import json, sys
sys.path.insert(0, "/home/user/football")
from scripts import oddsapi

COMPS = {
    "English League One (ENG)": "soccer_england_league1",
    "English League Two (ENG)": "soccer_england_league2",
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

with open("/home/user/football/tmp-run/rb_dec29_odds.json", "w") as f:
    json.dump({"events": out, "meta": meta}, f, ensure_ascii=False)
print("\nmeta:", json.dumps(meta, ensure_ascii=False))
