"""Dezelfde veiligheidsvraag, maar op de prijzen van UNIBET NL in plaats van de beste prijs in de
markt. Reden: een freebet staat bij een Nederlandse bookmaker, en de beste prijzen hierboven staan
bij Coolbet, 1xBet, Marathon Bet en GTbets.

Beperking die erbij hoort: Unibet NL levert in The Odds API alleen `h2h` en `totals`. Handicaps,
Draw No Bet en Double Chance zijn bij die bron dus niet zichtbaar, ook al biedt de site ze wel aan.
Deze lijst gaat daarom over 1X2 en Over/Under; de kans blijft de margevrije Pinnacle-kans.
"""
import itertools, json
from scripts import meetstand, model, oddsapi, prijsjacht, teamnames, vertaler
from datetime import date

DAY = date(2026, 12, 20)
BAND = (2.50, 3.50)
P_MIN, EV_MIN, MODEL_MIN = 0.55, -0.045, -5.0

bronnen = [("A", "tmp-run/ra_dec20_odds.json", "tmp-run/ra_dec20_probs.json"),
           ("B", "tmp-run/fb_dec20_odds_b.json", "tmp-run/fb_dec20_probs_b.json")]
rijen = []
for run, odds_pad, probs_pad in bronnen:
    od = json.load(open(odds_pad))
    probs = json.load(open(probs_pad))
    mdl = {(teamnames.norm(r["home"]), teamnames.norm(r["away"])): r
           for r in probs.values() if r.get("xg_proxy")}
    for comp, blok in od["per_comp"].items():
        for ev in blok["events"]:
            home, away = ev["home_team"], ev["away_team"]
            m = mdl.get((teamnames.norm(home), teamnames.norm(away)))
            if m is None:
                continue
            px, _ = meetstand.xg_proxy_probs(m.get("basis") or comp, home, away, DAY)
            if px is None:
                continue
            uni = next((b for b in ev.get("bookmakers", []) if b["key"] == "unibet_nl"), None)
            if not uni:
                continue
            for mk in uni.get("markets", []):
                k = mk["key"]
                if k not in ("h2h", "totals"):
                    continue
                for o in mk["outcomes"]:
                    side = prijsjacht._side(k, o["name"], home, away)
                    if not side:
                        continue
                    prijs, point = o["price"], o.get("point")
                    evv = prijsjacht._pinnacle_direct(ev, k, side, point, prijs)
                    if evv is None:
                        continue
                    p_fair = (evv + 1) / prijs
                    if not (0.0 < p_fair < 1.0):
                        continue
                    mp = ({"home": px.home, "draw": px.draw, "away": px.away}[side] if k == "h2h"
                          else model.totals_prob(px.grid, point, side, prijs))
                    rijen.append({
                        "run": run, "competition": comp, "match": f"{home} – {away}",
                        "kickoff_nl": m["kickoff_nl"], "market": prijsjacht.MARKET_BASE[k],
                        "selection": prijsjacht.selection_text(k, side, point, home, away),
                        "odds": prijs, "p_fair": round(p_fair, 4), "ev": round(evv, 4),
                        "p_model": round(mp, 4), "model_tegenspraak": round((mp - p_fair) * 100, 2)})

benen = [r for r in rijen if r["p_fair"] >= P_MIN and r["ev"] >= EV_MIN
         and r["model_tegenspraak"] >= MODEL_MIN]
print(f"{len(benen)} benen bij Unibet NL die de eisen halen, in "
      f"{len({r['match'] for r in benen})} wedstrijden\n")
print(f"{'kans':>6} {'koers':>6} {'ev':>7} {'mdl':>6}  {'aftrap':6} duel / selectie")
for r in sorted(benen, key=lambda r: -r["p_fair"]):
    print(f"{r['p_fair']*100:5.1f}% {r['odds']:6.2f} {r['ev']*100:+6.2f}% {r['model_tegenspraak']:+6.1f}  "
          f"{r['kickoff_nl'][-5:]:6} {r['match'][:36]:36s} · {r['selection'][:30]}")

combis = []
for a, b in itertools.combinations(benen, 2):
    if a["match"] == b["match"] or a["competition"] == b["competition"]:
        continue
    koers = a["odds"] * b["odds"]
    if not (BAND[0] <= koers <= BAND[1]):
        continue
    p = a["p_fair"] * b["p_fair"]
    combis.append({"koers": round(koers, 3), "p": round(p, 4), "ev": round(koers * p - 1, 4),
                   "min_mdl": min(a["model_tegenspraak"], b["model_tegenspraak"]), "legs": [a, b]})
combis.sort(key=lambda c: -c["p"])
print(f"\n{len(combis)} twofolds bij Unibet NL binnen {BAND[0]}-{BAND[1]}\n")
print(f"{'kans':>6} {'koers':>6} {'ev':>7} {'mdl':>6}  de twee benen")
for c in combis[:12]:
    a, b = c["legs"]
    print(f"{c['p']*100:5.1f}% {c['koers']:6.2f} {c['ev']*100:+6.2f}% {c['min_mdl']:+6.1f}  "
          f"{a['selection'][:30]} @{a['odds']:.2f} ({a['kickoff_nl'][-5:]})  +  "
          f"{b['selection'][:30]} @{b['odds']:.2f} ({b['kickoff_nl'][-5:]})")
json.dump({"benen": sorted(benen, key=lambda r: -r["p_fair"]), "combis": combis[:25]},
          open("tmp-run/fb_dec20_unibet.json", "w"), indent=1, ensure_ascii=False)
