"""Backtest van (b) en (c) op football-data.co.uk — kosteloos, met gesimuleerde CLV.

Opdracht van de gebruiker, 6 dec 2026: "B en C parallel ... Ja, doe maar 1 en 2". (c) bleek bij
playerstats.football niet volledig gratis: xG-tegen en de per-wedstrijdcijfers zitten achter een
betaalmuur ("Unlock full access ... Start Trial"), en die wordt niet omzeild. De gratis vorm van (c)
is daarom een **xG-benadering uit schoten**, voor én tegen:

    xg_proxy = a × (schoten naast/geblokt) + b × (schoten op doel)

met a en b per competitie gefit op de doelpunten van het VORIGE seizoen (geen lek), en daarna
precies dezelfde lambdaketen als `model.analyze_match`. Schoten komen live van ESPN (alle
competities, ook KKD en DEN) en van football-data.co.uk; deze backtest gebruikt alleen de laatste,
omdat die er ook vroege en slotkoersen bij heeft.

Wat per wedstrijd gemeten wordt, steeds alleen met wat er VÓÓR die wedstrijd bekend was:

  (b) splitsmethode      = `model.analyze_match_from_splits` op het lopende seizoen (= meetstand)
  (c) schoten-xG         = xG-benadering voor/tegen, lopend seizoen geblend met het vorige (K = 8)
  (bc) gecombineerd      = 0,8 × (c) + 0,2 × (b)  (de oude XG_WEIGHT), met poort 5: beide > markt

  markt vroeg  = margevrij gemiddelde (Avg*) — verzameld vrijdag/dinsdag, ongeveer zoals de run
  markt slot   = margevrij gemiddelde slot (AvgC*); Betfair-slot (BFEC*) als tweede ijkpunt

Selectie zoals de routine: per duel hoogstens één bet, op de beste vroege prijs (Max*), als de
edge de lat haalt. CLV = prijs × margevrije slotkans − 1. Odds zijn hier UITSLUITEND meetlat (§2).

    python3 tmp-run/bt_dec06_gratis_route.py     # schrijft tmp-run/bt_dec06_gratis_route.json
"""
import csv, io, json, math, statistics as S, sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from scripts import footballdata as fd, model  # noqa: E402

LEAGUES = ["E0", "E1", "E2", "E3", "SC0", "D1", "D2", "I1", "I2", "SP1", "SP2",
           "F1", "F2", "N1", "B1", "P1", "T1", "G1"]
SEASONS = [2023, 2024, 2025, 2026]          # 2023 alleen als voorkennis
K = model.CREDIBILITY_K
MIN_HA = 4
LAT = {"b": 12.0, "c": 8.0, "bc": 8.0}


def rows(code, start):
    sc = fd.season_code(start)
    perm = start < 2026
    try:
        text = fd._get(f"{fd.BASE}/mmz4281/{sc}/{code}.csv", cache_key=f"raw_{sc}_{code}", permanent=perm)
    except Exception as e:
        print(f"  {code} {sc}: {e}")
        return []
    out = []
    for r in csv.DictReader(io.StringIO(text)):
        if not r.get("HomeTeam") or r.get("FTHG") in (None, ""):
            continue
        d = None
        for f in ("%d/%m/%Y", "%d/%m/%y"):
            try:
                d = datetime.strptime(r["Date"], f)
                break
            except (ValueError, KeyError):
                pass
        if not d:
            continue
        r["_d"] = d
        out.append(r)
    out.sort(key=lambda r: r["_d"])
    return out


def num(r, k):
    try:
        v = float(r.get(k, ""))
        return v if v > 1.0 or k in ("HS", "AS", "HST", "AST", "FTHG", "FTAG") else None
    except (TypeError, ValueError):
        return None


def fit_proxy(season_rows):
    """Doelpunten ≈ a·(schoten − op doel) + b·(op doel), zonder constante, over beide ploegen."""
    sxx = sxy = syy = sx_g = sy_g = 0.0
    n = 0
    for r in season_rows:
        for sh, st, g in ((num(r, "HS"), num(r, "HST"), num(r, "FTHG")),
                          (num(r, "AS"), num(r, "AST"), num(r, "FTAG"))):
            if None in (sh, st, g):
                continue
            x, y = max(sh - st, 0), st
            sxx += x * x; sxy += x * y; syy += y * y; sx_g += x * g; sy_g += y * g; n += 1
    det = sxx * syy - sxy * sxy
    if n < 200 or det <= 0:
        return None
    a = (sx_g * syy - sy_g * sxy) / det
    b = (sy_g * sxx - sx_g * sxy) / det
    return a, b


def xgp(sh, st, coef):
    return coef[0] * max(sh - st, 0) + coef[1] * st


def devig(prices):
    if any(p is None for p in prices):
        return None
    inv = [1 / p for p in prices]
    s = sum(inv)
    return [x / s for x in inv]


def probs_from_lambdas(lh, la):
    g = model.score_grid(lh, la, model.DEFAULT_RHO)
    M = model.MAX_GOALS + 1
    h = sum(g[i][j] for i in range(M) for j in range(M) if i > j)
    d = sum(g[i][i] for i in range(M))
    o = sum(g[i][j] for i in range(M) for j in range(M) if i + j > 2)
    return {"H": h, "D": d, "A": 1 - h - d, "O": o, "U": 1 - o}


def run():
    recs = []
    for code in LEAGUES:
        seasons = {s: rows(code, s) for s in SEASONS}
        for s in SEASONS[1:]:
            prev, cur = seasons.get(s - 1) or [], seasons.get(s) or []
            if not cur or not prev:
                continue
            coef = fit_proxy(prev)
            if not coef:
                continue
            # voorkennis per ploeg uit het vorige seizoen: xg-proxy voor/tegen per duel
            pv = defaultdict(lambda: [0.0, 0.0, 0])
            for r in prev:
                if None in (num(r, "HS"), num(r, "HST"), num(r, "AS"), num(r, "AST")):
                    continue
                xh, xa = xgp(num(r, "HS"), num(r, "HST"), coef), xgp(num(r, "AS"), num(r, "AST"), coef)
                pv[r["HomeTeam"]][0] += xh; pv[r["HomeTeam"]][1] += xa; pv[r["HomeTeam"]][2] += 1
                pv[r["AwayTeam"]][0] += xa; pv[r["AwayTeam"]][1] += xh; pv[r["AwayTeam"]][2] += 1
            prior = {t: (v[0] / v[2], v[1] / v[2]) for t, v in pv.items() if v[2]}
            # promovendi: gemiddelde van de drie zwakste (hoogste xga - xg) van vorig seizoen
            worst = sorted(prior.values(), key=lambda fa: fa[0] - fa[1])[:3]
            promo = (sum(w[0] for w in worst) / 3, sum(w[1] for w in worst) / 3) if worst else (1.2, 1.5)
            prev_hg = sum(num(r, "FTHG") for r in prev) / len(prev)
            prev_ag = sum(num(r, "FTAG") for r in prev) / len(prev)
            # lopend seizoen, chronologisch
            T = defaultdict(lambda: {"xf": 0.0, "xa": 0.0, "n": 0, "hgf": 0, "hga": 0, "hn": 0,
                                     "agf": 0, "aga": 0, "an": 0})
            hg_sum = ag_sum = n_cur = 0
            for r in cur:
                h, a = r["HomeTeam"], r["AwayTeam"]
                th, ta = T[h], T[a]
                # ---------- voorspellen met wat er nu bekend is
                if th["hn"] >= MIN_HA and ta["an"] >= MIN_HA and n_cur >= 40:
                    lg_h = (hg_sum + 40 * prev_hg) / (n_cur + 40)
                    lg_a = (ag_sum + 40 * prev_ag) / (n_cur + 40)

                    def rate(t, tm):
                        pf, pa = prior.get(tm, promo)
                        return ((t["xf"] + K * pf) / (t["n"] + K), (t["xa"] + K * pa) / (t["n"] + K))
                    allr = [rate(T[t], t) for t in T if T[t]["n"]]
                    avg = S.mean([x[0] for x in allr])
                    fh, ah_ = rate(th, h)
                    fa, aa = rate(ta, a)
                    lh = lg_h * (fh / avg) * (aa / avg)
                    la = lg_a * (fa / avg) * (ah_ / avg)
                    pc = probs_from_lambdas(lh, la)
                    ctx = model.LeagueContext(home_goals_per_match=hg_sum / n_cur,
                                              away_goals_per_match=ag_sum / n_cur, avg_xg_per_match=1.0)
                    sb = model.analyze_match_from_splits(
                        model.TeamSplits(th["hgf"], th["hga"], th["hn"], th["agf"], th["aga"], max(th["an"], 1)),
                        model.TeamSplits(ta["hgf"], ta["hga"], max(ta["hn"], 1), ta["agf"], ta["aga"], ta["an"]),
                        league=ctx)
                    pb = {"H": sb.home, "D": sb.draw, "A": sb.away, "O": sb.over_2_5, "U": 1 - sb.over_2_5}
                    early = devig([num(r, "AvgH"), num(r, "AvgD"), num(r, "AvgA")])
                    close = devig([num(r, "AvgCH"), num(r, "AvgCD"), num(r, "AvgCA")])
                    close_bf = devig([num(r, "BFECH"), num(r, "BFECD"), num(r, "BFECA")])
                    eo = devig([num(r, "Avg>2.5"), num(r, "Avg<2.5")])
                    co = devig([num(r, "AvgC>2.5"), num(r, "AvgC<2.5")])
                    best = {"H": num(r, "MaxH"), "D": num(r, "MaxD"), "A": num(r, "MaxA"),
                            "O": num(r, "Max>2.5"), "U": num(r, "Max<2.5")}
                    hg_, ag_ = int(num(r, "FTHG")), int(num(r, "FTAG"))
                    res = {"H": hg_ > ag_, "D": hg_ == ag_, "A": hg_ < ag_, "O": hg_ + ag_ > 2, "U": hg_ + ag_ <= 2}
                    if early and close:
                        recs.append({"lg": code, "s": s, "d": r["_d"].strftime("%Y-%m-%d"),
                                     "pb": pb, "pc": pc, "best": best, "res": res,
                                     "early": {"H": early[0], "D": early[1], "A": early[2],
                                               **({"O": eo[0], "U": eo[1]} if eo else {})},
                                     "close": {"H": close[0], "D": close[1], "A": close[2],
                                               **({"O": co[0], "U": co[1]} if co else {})},
                                     "close_bf": ({"H": close_bf[0], "D": close_bf[1], "A": close_bf[2]}
                                                  if close_bf else None)})
                # ---------- daarna de uitslag bijboeken
                sh, st, as_, ast = num(r, "HS"), num(r, "HST"), num(r, "AS"), num(r, "AST")
                gh, ga = int(num(r, "FTHG")), int(num(r, "FTAG"))
                if None not in (sh, st, as_, ast):
                    xh, xa = xgp(sh, st, coef), xgp(as_, ast, coef)
                    th["xf"] += xh; th["xa"] += xa; th["n"] += 1
                    ta["xf"] += xa; ta["xa"] += xh; ta["n"] += 1
                th["hgf"] += gh; th["hga"] += ga; th["hn"] += 1
                ta["agf"] += ga; ta["aga"] += gh; ta["an"] += 1
                hg_sum += gh; ag_sum += ga; n_cur += 1
        print(f"  {code}: {sum(1 for x in recs if x['lg'] == code)} duels", flush=True)
    return recs


def logloss(recs, key):
    v = []
    for x in recs:
        p = x[key] if key in ("pb", "pc") else x[key]
        o = "H" if x["res"]["H"] else ("D" if x["res"]["D"] else "A")
        v.append(-math.log(max(p[o], 1e-6)))
    return S.mean(v)


def comb(x):
    return {k: 0.8 * x["pc"][k] + 0.2 * x["pb"][k] for k in "HDAOU"}


def select(recs, how):
    out = []
    for x in recs:
        cands = []
        for o in "HDAOU":
            price = x["best"].get(o)
            if not price or o not in x["close"]:
                continue
            imp = 1 / price
            eb, ec = x["pb"][o] - imp, x["pc"][o] - imp
            if how == "b":
                e, ok = eb, eb * 100 >= LAT["b"]
            elif how == "c":
                e, ok = ec, ec * 100 >= LAT["c"]
            else:
                pm = comb(x)[o]
                e = pm - imp
                ok = e * 100 >= LAT["bc"] and eb > 0 and ec > 0
            if ok and 1.30 <= price <= 6.0:
                cands.append((e, o, price))
        if cands:
            e, o, price = max(cands)
            clv = price * x["close"][o] - 1
            bf = x["close_bf"][o] - 0 if (x.get("close_bf") and o in x["close_bf"]) else None
            out.append({"lg": x["lg"], "s": x["s"], "o": o, "edge": e, "price": price, "clv": clv,
                        "clv_bf": price * bf - 1 if bf else None,
                        "units": (price - 1) if x["res"][o] else -1.0})
    return out


def summ(v):
    if len(v) < 2:
        return {"n": len(v)}
    m = S.mean(v)
    return {"n": len(v), "mean": m, "t": m / (S.stdev(v) / math.sqrt(len(v)))}


if __name__ == "__main__":
    recs = run()
    out = {"duels": len(recs)}
    print(f"\n{len(recs)} duels met beide methodes en vroege + slotkoersen\n")
    print("VOORSPELKRACHT 1X2 (log loss, lager = beter)")
    ll = {"(b) splits": logloss(recs, "pb"), "(c) schoten-xG": logloss(recs, "pc"),
          "(bc) 0,8c + 0,2b": S.mean([-math.log(max(comb(x)["H" if x["res"]["H"] else ("D" if x["res"]["D"] else "A")], 1e-6)) for x in recs]),
          "markt vroeg": logloss(recs, "early"), "markt slot": logloss(recs, "close")}
    for k, v in ll.items():
        print(f"  {k:20} {v:.4f}")
    out["logloss"] = ll
    print("\nSELECTIE ZOALS DE ROUTINE (≤1 per duel, beste vroege prijs, odds 1,30–6,00)")
    out["selectie"] = {}
    for how, lab in (("b", f"(b) splits ≥ {LAT['b']:.0f} pp"), ("c", f"(c) schoten-xG ≥ {LAT['c']:.0f} pp"),
                     ("bc", f"(bc) gecombineerd ≥ {LAT['bc']:.0f} pp + poort 5")):
        sel = select(recs, how)
        c, u = summ([s["clv"] for s in sel]), summ([s["units"] for s in sel])
        bf = summ([s["clv_bf"] for s in sel if s["clv_bf"] is not None])
        print(f"  {lab:34} n={c['n']:5}  CLV {c.get('mean', 0):+.2%} (t={c.get('t', 0):+.2f})"
              f"  CLV-Betfair {bf.get('mean', 0):+.2%} (n={bf['n']})  rendement {u.get('mean', 0):+.2%} (t={u.get('t', 0):+.2f})")
        per = {}
        for seas in sorted({s["s"] for s in sel}):
            ss = [s["clv"] for s in sel if s["s"] == seas]
            per[seas] = summ(ss)
            print(f"      seizoen {seas}/{(seas + 1) % 100:02d}: n={len(ss):4}  CLV {S.mean(ss):+.2%}")
        for o in "HDAOU":
            ss = [s["clv"] for s in sel if s["o"] == o]
            if ss:
                print(f"      {o}: n={len(ss):4}  CLV {S.mean(ss):+.2%}")
        out["selectie"][how] = {"clv": c, "clv_betfair": bf, "rendement": u, "per_seizoen": per}
    # ijkpunt: wat doet de markt zelf? (vroeg gemiddelde als 'model' tegen de beste vroege prijs)
    base = []
    for x in recs:
        for o in "HDA":
            if x["best"].get(o):
                base.append(x["best"][o] * x["close"][o] - 1)
    b = summ(base)
    print(f"\n  IJKPUNT: elke uitkomst blind op de beste vroege prijs  n={b['n']}  CLV {b['mean']:+.2%}")
    out["ijkpunt_blind"] = b
    (ROOT / "tmp-run" / "bt_dec06_gratis_route.json").write_text(json.dumps(out, indent=1, default=str))
