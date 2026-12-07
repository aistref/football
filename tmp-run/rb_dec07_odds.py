"""Stage 5 stap 3 — prijzen, Run B 7 dec 2026. Eén bulk-aanroep (h2h+spreads+totals) per
competitie die de meetstand kán doorrekenen; 3 credits per competitie (§1a stap 0).
CRO, ROU en KKD worden niet gekocht: de meetstand heeft daar geen schoten-xG-kans, dus er is
geen selectie om een prijs op te zetten — en drie van die vier hebben bovendien geen sportkey.
Dat is 'bekeken met een reden', geen gat.
"""
import json
from datetime import date
from scripts import oddsapi

DAY = date(2026, 12, 7)
dl = json.load(open("tmp-run/rb_dec07_daylist.json"))
probs = json.load(open("tmp-run/rb_dec07_probs.json"))

MET_SCHOTEN = sorted({v["competition"] for v in probs.values() if v["xg_proxy"]})
print("competities met een schoten-xG-kans:", MET_SCHOTEN)

cap = oddsapi.suggest_cap(9333, 25)
guard = oddsapi.CreditGuard(cap=cap)
print(f"plafond deze run: {cap} credits · verdeling {oddsapi.split_budget(cap, len(MET_SCHOTEN))}")

out, errs = {}, {}
for comp in MET_SCHOTEN:
    sk = oddsapi.sport_key(comp)
    if not sk:
        errs[comp] = "geen sportkey bij The Odds API"; print(f"{comp:30s} GEEN SPORTKEY"); continue
    if not guard.can_afford(3):
        errs[comp] = "creditplafond van de run bereikt"; continue
    try:
        resp = oddsapi.fetch_bulk(sk, ["h2h", "spreads", "totals"])
    except Exception as exc:
        errs[comp] = f"{type(exc).__name__}: {exc}"
        print(f"{comp:30s} FOUT {errs[comp][:70]}"); continue
    guard.record(resp, comp)
    out[comp] = {"sport_key": sk, "events": resp.data}
    print(f"{comp:30s} {len(resp.data):3d} events, kosten {resp.cost}, over {resp.requests_remaining}")

print("\nguard.report():"); print(guard.report())
print("fouten:", errs or "geen")
niet = {}
for c, rows in dl["per_comp"].items():
    if rows and c not in MET_SCHOTEN:
        niet[c] = ("niet opgevraagd — de meetstand rekent deze competitie niet door "
                   + ("(football-data.co.uk dekt hem niet)" if c in ("Croatian HNL (CRO)", "Keuken Kampioen Divisie (NED)")
                      else "(extra-bestand bij football-data.co.uk, dus geen schoten)")
                   + ("; bovendien geen sportkey bij The Odds API"
                      if not oddsapi.sport_key(c) else ""))
json.dump({"per_comp": out, "errs": errs, "cap": cap, "niet_gekocht": niet},
          open("tmp-run/rb_dec07_odds.json", "w"), indent=1, ensure_ascii=False)
for c, r in niet.items(): print("  NIET GEKOCHT", c, "—", r)
