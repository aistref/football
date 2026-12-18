"""Stage 3+5 (kansen) — Run B 18 dec 2026, MEETSTAND (par. 3).
Geen bekerduels op deze runlijst, dus de basis is de competitie zelf. Competities zonder
schotenkolommen bij football-data.co.uk krijgen het label `meetstand: geen schoten` en worden
niet doorgerekend; dat is een gat in de meting, geen storing (par. 3, meetstand regel 2).
Geen credits.
"""
import json
from datetime import date
from scripts import meetstand, footballdata

DAY = date(2026, 12, 18)
matches = json.load(open("tmp-run/rb_dec18_matches.json"))

out = {}
for comp, rows in matches.items():
    if not rows:
        continue
    spec = footballdata.competition_spec(comp)
    heeft_schoten = bool(spec) and spec[0] == "main"
    for r in rows:
        key = f"{comp}|{r['home']} – {r['away']}"
        rec = {"competition": comp, **r, "basis": comp if heeft_schoten else None,
               "xg_proxy": None, "split": None}
        if not heeft_schoten:
            reden = ("meetstand: geen schoten — football-data.co.uk voert deze competitie niet"
                     if comp in footballdata.NOT_COVERED else
                     "meetstand: geen schoten — alleen in de extra-bestanden, die geen schotenkolommen hebben")
            rec["xg_proxy_reden"] = reden
            rec["split_reden"] = reden
            out[key] = rec
            print(f"{r['kickoff_nl']}  {comp[:26]:26s} {r['home']} – {r['away']}")
            print(f"    {reden}")
            continue
        px, whyx = meetstand.xg_proxy_probs(comp, r["home"], r["away"], DAY)
        ps, whys = meetstand.split_probs(comp, r["home"], r["away"], DAY)
        rec["xg_proxy_reden"] = whyx
        rec["split_reden"] = whys
        for lab, p in (("xg_proxy", px), ("split", ps)):
            if p:
                rec[lab] = {"lambda_home": round(p.lambda_home, 4), "lambda_away": round(p.lambda_away, 4),
                            "home": round(p.home, 5), "draw": round(p.draw, 5), "away": round(p.away, 5),
                            "over_2_5": round(p.over_2_5, 5), "btts": round(p.btts, 5)}
        out[key] = rec
        print(f"{r['kickoff_nl']}  {comp[:26]:26s} {r['home']} – {r['away']}")
        print(f"    schoten-xG : {str(whyx)[:46]:46s} " + (f"1X2 {px.home:.3f}/{px.draw:.3f}/{px.away:.3f}  "
              f"lam {px.lambda_home:.2f}-{px.lambda_away:.2f}  O2.5 {px.over_2_5:.3f}  BTTS {px.btts:.3f}" if px else ""))
        print(f"    splits     : {str(whys)[:46]:46s} " + (f"1X2 {ps.home:.3f}/{ps.draw:.3f}/{ps.away:.3f}  "
              f"lam {ps.lambda_home:.2f}-{ps.lambda_away:.2f}  O2.5 {ps.over_2_5:.3f}  BTTS {ps.btts:.3f}" if ps else ""))

json.dump(out, open("tmp-run/rb_dec18_probs.json", "w"), indent=1, ensure_ascii=False)
n = sum(1 for v in out.values() if v["xg_proxy"])
print(f"\n{n} van {len(out)} duels met een schoten-xG-kans; "
      f"{sum(1 for v in out.values() if v['split'])} met een splitskans")
