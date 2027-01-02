#!/usr/bin/env python3
"""Run A 2 jan 2027 — bulkinkoop h2h,spreads,totals voor de zes actieve competities.

Plafond: suggest_cap(19949, 30) = 332, split_budget(332, 6) = (6, 6) — ruim genoeg voor alle
zes de competities in de bulk (3 credits per competitie = 18). Geen rotatie nodig: wie de bulk
krijgt, heeft zijn doelpuntenmarkt al binnen (§1a stap 0/1).
"""
import json, sys
sys.path.insert(0, "/home/user/football")
from scripts import oddsapi
from scripts.oddsapi import CreditGuard, suggest_cap, split_budget

COMPS = {
    "Premier League (ENG)": "soccer_epl",
    "Serie A (ITA)": "soccer_italy_serie_a",
    "La Liga (ESP)": "soccer_spain_la_liga",
    "Ligue 1 (FRA)": "soccer_france_ligue_one",
    "Scottish Premiership (SCO)": "soccer_spl",
    "Primeira Liga (POR)": "soccer_portugal_primeira_liga",
}

cap = suggest_cap(19949, 30)
n_spreads, n_totals = split_budget(cap, len(COMPS))
guard = CreditGuard(cap=cap)
print(f"plafond {cap}, split_budget -> spreads {n_spreads} / totals {n_totals}")

out, meta = {}, {}
for naam, key in COMPS.items():
    if not guard.can_afford(3):
        meta[naam] = {"fout": "creditplafond van de run bereikt"}
        print(f"{naam:30s} OVERGESLAGEN — plafond bereikt")
        continue
    try:
        r = oddsapi.fetch_bulk(key, ["h2h", "spreads", "totals"], regions="eu")
        guard.record(r, naam)
        out[naam] = r.data
        meta[naam] = {"events": len(r.data), "remaining": r.requests_remaining,
                      "used": r.requests_used, "markten": ["h2h", "spreads", "totals"]}
        print(f"{naam:30s} {len(r.data):3d} events   rest {r.requests_remaining}")
    except Exception as e:
        meta[naam] = {"fout": f"{type(e).__name__}: {e}"}
        print(f"{naam:30s} FOUT {type(e).__name__}: {e}")

with open("/home/user/football/tmp-run/ra_jan02_odds.json", "w") as f:
    json.dump({"events": out, "meta": meta, "guard": guard.report()}, f, ensure_ascii=False)
print("\nguard:", guard.report())
