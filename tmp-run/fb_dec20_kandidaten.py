"""Veiligheidslijst voor een twofold — alle selecties uit Run A én Run B op één rij.

Werkwijze, en waarom zo:
 1. De KANS komt van Pinnacle, margevrij (`prijsjacht._pinnacle_direct` geeft de EV bij een prijs;
    daaruit volgt de eerlijke kans). De markt schat aantoonbaar scherper dan het model van deze
    repo (Brier 0,2433 tegen 0,2615 over 642 picks), dus voor "veilig" is het marktoordeel het
    anker en niet `my_prob`.
 2. De PRIJS is de beste over alle boeken, na beurscommissie (`oddsapi.net_price`).
 3. Het MODEL doet alleen een tegenspraak-controle: zakt de schoten-xG-kans ruim onder de
    marktkans, dan is dat een reden om een been NIET te nemen (par. 1 poort 5, in de geest).
 4. Push-bescherming telt mee als veiligheid: Double Chance, Draw No Bet en een handicap met
    kwart- of hele lijn geven bij een gelijkspel (deels) de inzet terug, een 1X2 niet.
"""
import json
from scripts import oddsapi, prijsjacht, teamnames, vertaler

PUSH_VEILIG = {"Double Chance", "Draw No Bet"}

bronnen = [("A", "tmp-run/ra_dec20_odds.json", "tmp-run/ra_dec20_probs.json"),
           ("B", "tmp-run/fb_dec20_odds_b.json", "tmp-run/fb_dec20_probs_b.json")]

rijen = []
for run, odds_pad, probs_pad in bronnen:
    od = json.load(open(odds_pad))
    probs = json.load(open(probs_pad))
    # index modelkansen op genormaliseerde ploegnamen
    mdl = {}
    for key, rec in probs.items():
        if rec.get("xg_proxy"):
            mdl[(teamnames.norm(rec["home"]), teamnames.norm(rec["away"]))] = rec
    for comp, blok in od["per_comp"].items():
        for ev in blok["events"]:
            home, away = ev["home_team"], ev["away_team"]
            m = mdl.get((teamnames.norm(home), teamnames.norm(away)))
            if m is None:
                continue                      # alleen duels van vandaag uit de runlijst
            # beste prijs per (markt, kant, lijn) over alle boeken
            beste = {}
            for b in ev.get("bookmakers", []):
                for mk in b.get("markets", []):
                    k = mk["key"]
                    if k not in prijsjacht.MARKET_BASE:
                        continue
                    for o in mk["outcomes"]:
                        side = prijsjacht._side(k, o["name"], home, away)
                        if not side:
                            continue
                        net = oddsapi.net_price(o["price"], b["title"])
                        sleutel = (k, side, o.get("point"))
                        if sleutel not in beste or net > beste[sleutel][0]:
                            beste[sleutel] = (net, o["price"], b["title"])
            for (k, side, point), (net, raw, book) in beste.items():
                evv = prijsjacht._pinnacle_direct(ev, k, side, point, net)
                bron = "Pinnacle"
                if evv is None:
                    fit = vertaler.fit_event(ev)
                    if not fit or fit.residual > prijsjacht.MAX_RESIDUAL:
                        continue
                    evv, bron = fit.ev(k, side, point, net), "vertaler"
                p_fair = (evv + 1) / net
                if not (0.0 < p_fair < 1.0):
                    continue
                base = prijsjacht.MARKET_BASE[k]
                if base == "Asian Handicap" and point == 0.0:
                    base = "Draw No Bet"
                elif base == "Asian Handicap" and point in (0.5, -0.5):
                    base = "Double Chance"
                # modelkans voor dezelfde kant, alleen bij 1X2-achtige markten
                mp = None
                x = m["xg_proxy"]
                if k == "h2h":
                    mp = {"home": x["home"], "draw": x["draw"], "away": x["away"]}[side]
                elif base == "Double Chance":
                    mp = (x["home"] + x["draw"]) if side == "home" else (x["away"] + x["draw"])
                elif base == "Draw No Bet":
                    d = x["home"] + x["away"]
                    mp = (x["home"] / d) if side == "home" else (x["away"] / d)
                elif k == "totals":
                    mp = x["over_2_5"] if (side == "over" and point == 2.5) else None
                    if side == "under" and point == 2.5:
                        mp = 1 - x["over_2_5"]
                rijen.append({
                    "run": run, "competition": comp, "home": home, "away": away,
                    "match": f"{home} – {away}", "kickoff_nl": m["kickoff_nl"],
                    "market": base, "point": point, "side": side,
                    "selection": prijsjacht.selection_text(k, side, point, home, away),
                    "odds": round(net, 4), "odds_raw": raw, "book": book,
                    "p_fair": round(p_fair, 4), "ev": round(evv, 4), "bron_eerlijk": bron,
                    "push_veilig": base in PUSH_VEILIG or (
                        base == "Asian Handicap" and point is not None and (point % 1) in (0.0, 0.25, 0.75)),
                    "p_model": None if mp is None else round(mp, 4),
                    "model_tegenspraak": None if mp is None else round((mp - p_fair) * 100, 2),
                })

json.dump(rijen, open("tmp-run/fb_dec20_kandidaten.json", "w"), indent=1, ensure_ascii=False)
print(f"{len(rijen)} selecties over {len({r['match'] for r in rijen})} duels "
      f"(Run A {len({r['match'] for r in rijen if r['run']=='A'})}, "
      f"Run B {len({r['match'] for r in rijen if r['run']=='B'})})")
