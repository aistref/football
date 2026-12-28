#!/usr/bin/env python3
"""Run A 28 dec 2026 — bulkinkoop h2h,spreads,totals voor de enige actieve competitie.

split_budget bindt vandaag niet: één inkoopbare competitie, plafond ruim (6024 over). Marktbalans
is daarmee geslaagd met de kleinst mogelijke teller en de grootst mogelijke marge tegelijk: de ene
competitie met duels krijgt in dezelfde aanroep een doelpuntenmarkt (totals) én drie
uitkomstmarkten (h2h, plus de 0.0- en ±0.5-lijn uit spreads). Eén van één.
"""
import json, sys
sys.path.insert(0, "/home/user/football")
from scripts import oddsapi

COMPS = {"Primeira Liga (POR)": "soccer_portugal_primeira_liga"}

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

with open("/tmp/claude-0/-home-user-football/94fdc430-6af4-53c4-ae3b-c070b07828c4/scratchpad/ra_odds.json", "w") as f:
    json.dump({"events": out, "meta": meta}, f, ensure_ascii=False)
print("\nmeta:", json.dumps(meta, ensure_ascii=False))
