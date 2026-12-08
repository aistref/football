"""Stage 5 stap 3 — prijzen, Run A 8 dec 2026. Eén bulk-aanroep (h2h+spreads+totals) per
competitie die de meetstand kán doorrekenen; 3 credits per competitie (§1a stap 0).
De UEFA Champions League wordt niet gekocht: de meetstand rekent die niet door (geen schoten), dus er is
geen selectie om een prijs op te zetten. Dat is 'bekeken met een reden', geen gat.
"""
import json
from datetime import date
from scripts import oddsapi

DAY = date(2026, 12, 8)
rl = json.load(open("tmp-run/ra_dec08_runlist.json"))
probs = json.load(open("tmp-run/ra_dec08_probs.json"))

MET_SCHOTEN = sorted({v["competition"] for v in probs.values() if v["xg_proxy"]})
print("competities met een schoten-xG-kans:", MET_SCHOTEN)

cap = oddsapi.suggest_cap(9327, 24)
guard = oddsapi.CreditGuard(cap=cap)
print(f"plafond deze run: {cap} credits · verdeling {oddsapi.split_budget(cap, len(MET_SCHOTEN))}")

out, errs = {}, {}
for comp in MET_SCHOTEN:
    sk = oddsapi.sport_key(comp)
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
json.dump({"per_comp": out, "errs": errs, "cap": cap,
           "niet_gekocht": {c: "niet opgevraagd — de meetstand rekent deze competitie niet door "
                               "(geen schoten bij football-data.co.uk)"
                            for c in rl["per_comp"] if rl["per_comp"][c] and c not in MET_SCHOTEN}},
          open("tmp-run/ra_dec08_odds.json", "w"), indent=1, ensure_ascii=False)
