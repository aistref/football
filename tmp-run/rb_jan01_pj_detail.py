"""Prijsjacht — alle Unibet NL-uitkomsten met hun EV, ook onder de lat van 2,0%.

Nodig voor de sectie "Net niet" van het prijsjachtspoor (§5): zonder dit is niet te zien of er
nul signalen zijn omdat Unibet NL niet noteerde of omdat zijn prijzen onder eerlijk stonden.
"""
import json, sys
sys.path.insert(0, "/home/user/football")
from datetime import date
from scripts import prijsjacht, vertaler
from scripts.runwindow import belongs_to_run

DAY = date(2027, 1, 1)
odds = json.load(open("tmp-run/rb_jan01_odds.json"))
rijen, zonder_unibet = [], []
for comp, events in odds["events"].items():
    for ev in events:
        if not belongs_to_run(ev["commence_time"], DAY):
            continue
        uni = next((b for b in ev.get("bookmakers", []) if b["key"] == "unibet_nl"), None)
        if not uni:
            zonder_unibet.append(f"{comp}|{ev['home_team']} – {ev['away_team']}")
            continue
        fit = vertaler.fit_event(ev)
        for m in uni.get("markets", []):
            mk = m["key"]
            if mk not in prijsjacht.MARKET_BASE:
                continue
            for o in m["outcomes"]:
                side = prijsjacht._side(mk, o["name"], ev["home_team"], ev["away_team"])
                price, point = o["price"], o.get("point")
                if not side:
                    continue
                band = prijsjacht.ODDS_BAND[0] <= price <= prijsjacht.ODDS_BAND[1]
                evv = prijsjacht._pinnacle_direct(ev, mk, side, point, price)
                bron = "Pinnacle"
                if evv is None and fit and fit.residual <= prijsjacht.MAX_RESIDUAL:
                    evv, bron = fit.ev(mk, side, point, price), "vertaler"
                if evv is None:
                    continue
                rijen.append({"competition": comp, "home": ev["home_team"], "away": ev["away_team"],
                              "match": f"{ev['home_team']} – {ev['away_team']}",
                              "market_base": prijsjacht.MARKET_BASE[mk], "point": point,
                              "selection": prijsjacht.selection_text(mk, side, point, ev["home_team"], ev["away_team"]),
                              "price": price, "ev": round(evv, 4), "bron_eerlijk": bron,
                              "in_band": band})

rijen.sort(key=lambda r: -r["ev"])
json.dump({"rijen": rijen, "zonder_unibet": zonder_unibet},
          open("tmp-run/rb_jan01_pj_detail.json", "w"), indent=1, ensure_ascii=False)
boven = [r for r in rijen if r["ev"] >= prijsjacht.MIN_EV and r["in_band"]]
print(f"{len(rijen)} Unibet NL-uitkomsten met een eerlijke prijs ernaast; "
      f"{len(zonder_unibet)} duel(s) zonder Unibet NL; {len(boven)} boven de lat van {prijsjacht.MIN_EV:.0%}")
print("\nDe tien hoogste:")
for r in rijen[:10]:
    print(f"  {r['ev']*100:+7.2f}%  {r['match'][:38]:38s} {r['market_base']:12s} "
          f"{r['selection'][:30]:30s} @{r['price']:.2f} ({r['bron_eerlijk']})"
          + ("" if r["in_band"] else "  [buiten koersband]"))
print("\nDe drie laagste:")
for r in rijen[-3:]:
    print(f"  {r['ev']*100:+7.2f}%  {r['match'][:38]:38s} {r['market_base']:12s} {r['selection'][:30]:30s} @{r['price']:.2f}")
