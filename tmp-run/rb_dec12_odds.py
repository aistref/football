"""Stage 5 stap 3 — prijzen, Run B 12 dec 2026. Eén bulk-aanroep (h2h+spreads+totals) per
competitie die de meetstand kán doorrekenen; 3 credits per competitie (§1a stap 0).
Zeven competities worden niet gekocht: de meetstand rekent ze niet door (geen schoten of helemaal
niet gedekt door football-data.co.uk), dus er is geen selectie om een prijs op te zetten. Dat is
"bekeken met een reden", geen gat.
"""
import json
from datetime import date
from scripts import oddsapi

DAY = date(2026, 12, 12)
rl = json.load(open("tmp-run/rb_dec12_runlist.json"))
probs = json.load(open("tmp-run/rb_dec12_probs.json"))

MET_SCHOTEN = sorted({v["competition"] for v in probs.values() if v["xg_proxy"]})

# 12 dec 2026 (Run B): elk duel met een schoten-xG-kans staat ook bij The Odds API /events (39 van
# 39, bevestigd door beide fixturebronnen), dus er is geen terugvalroute via BetExplorer nodig.
# De vijf competities zonder sportkey (CZE, CRO, HUN, ROU, KKD) zijn ook niet door te rekenen, dus
# daar valt niets te kopen; SUI, AUT en MLS hebben geen schoten in de extra bestanden.
ZONDER_EVENT = {}
MET_SCHOTEN = [c for c in MET_SCHOTEN if c not in ZONDER_EVENT]
print("competities met een schoten-xG-kans:", MET_SCHOTEN)

cap = oddsapi.suggest_cap(9236, 19)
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
           "niet_gekocht": {**{c: "niet opgevraagd — de meetstand rekent deze competitie niet door "
                                  "(geen schoten bij football-data.co.uk)"
                               for c in rl["per_comp"]
                               if rl["per_comp"][c] and c not in MET_SCHOTEN and c not in ZONDER_EVENT},
                            **ZONDER_EVENT}},
          open("tmp-run/rb_dec12_odds.json", "w"), indent=1, ensure_ascii=False)
