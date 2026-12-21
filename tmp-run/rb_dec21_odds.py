"""Stage 5 stap 3 — prijzen, Run B 21 dec 2026, MEETSTAND (§3).
Eén bulk-aanroep (h2h+spreads+totals, regio eu) per competitie met duels in het inzetvenster.
Niet beperkt tot wat de meetstand kan doorrekenen: prijsjacht (§3, regel 10) werkt op de prijzen
zelf, dus ook een duel zonder eigen kans heeft een prijs nodig.
De Roemeense SuperLiga heeft geen sportkey en valt daarmee buiten de prijsinkoop; dat duel heeft
alleen het BetExplorer-marktgemiddelde.
"""
import sys, json
sys.path.insert(0, ".")
from datetime import date
from scripts import oddsapi

DAY = date(2026, 12, 21)
rl = json.load(open("tmp-run/rb_dec21_runlist.json"))

MET_DUELS = [c for c, rows in rl["per_comp"].items() if rows]
print("competities met duels in het venster:", MET_DUELS)

cap = oddsapi.suggest_cap(6312, 3)
guard = oddsapi.CreditGuard(cap=cap)
print(f"plafond deze run: {cap} credits")

out, errs = {}, {}
for comp in MET_DUELS:
    sk = oddsapi.sport_key(comp)
    if not sk:
        errs[comp] = "geen sportkey"; print(f"{comp:30s} GEEN SPORTKEY"); continue
    if not guard.can_afford(3):
        errs[comp] = "creditplafond van de run bereikt"; continue
    try:
        resp = oddsapi.fetch_bulk(sk, ["h2h", "spreads", "totals"])
    except Exception as exc:
        errs[comp] = f"{type(exc).__name__}: {exc}"; print(f"{comp:30s} FOUT {errs[comp][:70]}"); continue
    guard.record(resp, comp)
    out[comp] = {"sport_key": sk, "events": resp.data}
    print(f"{comp:30s} {len(resp.data):3d} events, kosten {resp.cost}, over {resp.requests_remaining}")

print("\nguard.report():"); print(guard.report())
print("fouten:", errs or "geen")
json.dump({"per_comp": out, "errs": errs, "cap": cap},
          open("tmp-run/rb_dec21_odds.json", "w"), indent=1, ensure_ascii=False)
