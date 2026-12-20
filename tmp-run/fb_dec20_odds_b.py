"""Prijzen voor de Run B-duels van vandaag. Eén bulk-aanroep (h2h+spreads+totals, regio eu) per
competitie met duels in het venster — zes aanroepen à 3 credits.

LET OP: Run B koopt deze prijzen straks zelf opnieuw. Dat is 18 credits dubbel; bij 6479 over en
een maandplafond van 20.000 is dat verwaarloosbaar, maar het hoort genoemd te worden.
"""
import json
from scripts import oddsapi

rl = json.load(open("tmp-run/fb_dec20_runlist_b.json"))
MET_DUELS = [c for c, rows in rl["per_comp"].items() if rows]
print("competities met duels:", MET_DUELS)

guard = oddsapi.CreditGuard(cap=60)
out, errs = {}, {}
for comp in MET_DUELS:
    sk = oddsapi.sport_key(comp)
    if not guard.can_afford(3):
        errs[comp] = "plafond bereikt"; continue
    try:
        resp = oddsapi.fetch_bulk(sk, ["h2h", "spreads", "totals"])
    except Exception as exc:
        errs[comp] = f"{type(exc).__name__}: {exc}"
        print(f"{comp:32s} FOUT {errs[comp][:60]}"); continue
    guard.record(resp, comp)
    out[comp] = {"sport_key": sk, "events": resp.data}
    print(f"{comp:32s} {len(resp.data):3d} events, kosten {resp.cost}, over {resp.requests_remaining}")

print("\n" + guard.report())
print("fouten:", errs or "geen")
json.dump({"per_comp": out, "errs": errs}, open("tmp-run/fb_dec20_odds_b.json", "w"),
          indent=1, ensure_ascii=False)
