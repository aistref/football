"""Stage 5 stap 3 — de prijzen. Run B 1 jan 2027.

Eén bulk-aanroep per competitie met wedstrijden in het venster (§1a stap 0): `h2h,spreads,totals`,
regio `eu`, 3 credits per competitie. Dat levert vijf van de zes markten — 1X2 op de beste prijs,
Asian Handicap, Draw No Bet (0.0), Double Chance (±0.5) en Over/Under. BTTS wordt niet gekocht: 2
credits per duel en geen van beide sporen van de meetstand selecteert erop.
"""
import json, sys
sys.path.insert(0, "/home/user/football")
from scripts import oddsapi

rl = json.load(open("tmp-run/rb_jan01_runlist.json"))
events, meta = {}, {}
for comp in rl["per_comp"]:
    sk = oddsapi.SPORT_KEYS.get(comp)
    if not sk:
        meta[comp] = {"geen_sportkey": True}
        print(f"{comp}: geen sportkey — BetExplorer is de enige 1X2-bron")
        continue
    r = oddsapi.fetch_bulk(sk, ["h2h", "spreads", "totals"], regions="eu")
    events[comp] = r.data
    meta[comp] = {"events": len(r.data), "remaining": r.requests_remaining, "used": r.cost}
    print(f"{comp}: {len(r.data)} events, kostte {r.cost}, over {r.requests_remaining}")

json.dump({"events": events, "meta": meta}, open("tmp-run/rb_jan01_odds.json", "w"), ensure_ascii=False)
