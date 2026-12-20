"""Zelfde kandidatenlijst, maar nu met een VOLLEDIGE tegenspraak-controle.

De eerste versie vergeleek het model alleen op 1X2, DC, DNB en Over/Under 2.5, en liet juist de
Asian Handicaps leeg — terwijl de veiligste benen vrijwel allemaal een handicap zijn. Gevolg:
`Real Madrid -1.5` stond in bijna elke bovenste twofold zonder dat zichtbaar was dat het model
daar fors de ANDERE kant op wijst (het geeft Deportivo 15,2% waar Pinnacle op 7,6% zit, en de
meetrij van vandaag staat op Deportivo +2). Deze versie rekent de modelkans voor ELKE markt en
lijn uit het scoregrid van de schoten-xG-methode.
"""
import json
from scripts import meetstand, model, oddsapi, prijsjacht, teamnames, vertaler
from datetime import date

DAY = date(2026, 12, 20)
PUSH_VEILIG = {"Double Chance", "Draw No Bet"}

bronnen = [("A", "tmp-run/ra_dec20_odds.json", "tmp-run/ra_dec20_probs.json"),
           ("B", "tmp-run/fb_dec20_odds_b.json", "tmp-run/fb_dec20_probs_b.json")]

rijen = []
for run, odds_pad, probs_pad in bronnen:
    od = json.load(open(odds_pad))
    probs = json.load(open(probs_pad))
    mdl = {}
    for key, rec in probs.items():
        if rec.get("xg_proxy"):
            mdl[(teamnames.norm(rec["home"]), teamnames.norm(rec["away"]))] = rec
    gridcache = {}
    for comp, blok in od["per_comp"].items():
        for ev in blok["events"]:
            home, away = ev["home_team"], ev["away_team"]
            m = mdl.get((teamnames.norm(home), teamnames.norm(away)))
            if m is None:
                continue
            basis = m.get("basis") or m["competition"]
            ck = (basis, home, away)
            if ck not in gridcache:
                px, _ = meetstand.xg_proxy_probs(basis, home, away, DAY)
                gridcache[ck] = px
            px = gridcache[ck]
            if px is None:
                continue
            grid = px.grid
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
                        s = (k, side, o.get("point"))
                        if s not in beste or net > beste[s][0]:
                            beste[s] = (net, o["price"], b["title"])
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
                # modelkans op DEZELFDE markt en lijn, uit het scoregrid
                try:
                    if k == "h2h":
                        mp = {"home": px.home, "draw": px.draw, "away": px.away}[side]
                    elif k == "spreads":
                        mp = model.asian_prob(grid, point, side, net)
                    elif k == "totals":
                        mp = model.totals_prob(grid, point, side, net)
                    else:
                        mp = None
                except Exception:
                    mp = None
                rijen.append({
                    "run": run, "competition": comp, "home": home, "away": away,
                    "match": f"{home} – {away}", "kickoff_nl": m["kickoff_nl"],
                    "market": base, "point": point, "side": side,
                    "selection": prijsjacht.selection_text(k, side, point, home, away),
                    "odds": round(net, 4), "odds_raw": raw, "book": book,
                    "p_fair": round(p_fair, 4), "ev": round(evv, 4), "bron_eerlijk": bron,
                    "push_veilig": base in PUSH_VEILIG or (
                        base == "Asian Handicap" and point is not None
                        and (abs(point) % 1) in (0.0, 0.25, 0.75)),
                    "p_model": None if mp is None else round(mp, 4),
                    "model_tegenspraak": None if mp is None else round((mp - p_fair) * 100, 2),
                })

json.dump(rijen, open("tmp-run/fb_dec20_kandidaten.json", "w"), indent=1, ensure_ascii=False)
zonder = sum(1 for r in rijen if r["model_tegenspraak"] is None)
print(f"{len(rijen)} selecties over {len({r['match'] for r in rijen})} duels; "
      f"{zonder} zonder modelvergelijking")
