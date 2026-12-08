"""Run B 8 dec 2026 — prijzen: bulk voor Serie B (3 credits), BetExplorer-1X2 voor de KKD."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from scripts import oddsapi

guard = oddsapi.CreditGuard(cap=12)
resp = oddsapi.fetch_bulk("soccer_italy_serie_b", ["h2h","spreads","totals"])
guard.record(resp, "Serie B bulk h2h+spreads+totals")
print(guard.report())
json.dump(resp.data, open(os.path.join(os.path.dirname(__file__),'b1208_seriebe_odds.json'),'w'), indent=1)
for e in resp.data:
    print(e["commence_time"], e["home_team"], "-", e["away_team"], f"{len(e.get('bookmakers',[]))} boeken")
