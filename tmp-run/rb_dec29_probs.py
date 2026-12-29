"""Stage 3+5 (kansen) — Run B 29 dec 2026, MEETSTAND (par. 3).

Geen bekerduels vandaag, dus de basis is de competitie zelf. English League One (E2) en English
League Two (E3) staan allebei in de mmz4281-divisies van football-data.co.uk en hebben dus
schoten. Geen credits.
"""
import json, sys
sys.path.insert(0, "/home/user/football")
from datetime import date
from scripts import meetstand

DAY = date(2026, 12, 29)
rl = json.load(open("tmp-run/rb_dec29_runlist.json"))

out = {}
for comp, rows in rl["per_comp"].items():
    for r in rows:
        key = f"{comp}|{r['home']} – {r['away']}"
        px, whyx = meetstand.xg_proxy_probs(comp, r["home"], r["away"], DAY)
        ps, whys = meetstand.split_probs(comp, r["home"], r["away"], DAY)
        rec = {"competition": comp, **r, "basis": comp, "basis_uitleg": "competitie zelf",
               "xg_proxy": None, "xg_proxy_reden": whyx,
               "split": None, "split_reden": whys}
        for lab, p in (("xg_proxy", px), ("split", ps)):
            if p:
                rec[lab] = {"lambda_home": round(p.lambda_home, 4), "lambda_away": round(p.lambda_away, 4),
                            "home": round(p.home, 5), "draw": round(p.draw, 5), "away": round(p.away, 5),
                            "over_2_5": round(p.over_2_5, 5), "btts": round(p.btts, 5)}
        out[key] = rec
        print(f"{r['kickoff_nl']}  {comp[:24]:24s} {r['home']} – {r['away']}")
        print(f"    schoten-xG : {str(whyx)[:46]:46s} " + (f"1X2 {px.home:.3f}/{px.draw:.3f}/{px.away:.3f}  "
              f"lam {px.lambda_home:.2f}-{px.lambda_away:.2f}  O2.5 {px.over_2_5:.3f}" if px else ""))
        print(f"    splits     : {str(whys)[:46]:46s} " + (f"1X2 {ps.home:.3f}/{ps.draw:.3f}/{ps.away:.3f}  "
              f"lam {ps.lambda_home:.2f}-{ps.lambda_away:.2f}  O2.5 {ps.over_2_5:.3f}" if ps else ""))

json.dump(out, open("tmp-run/rb_dec29_probs.json", "w"), indent=1, ensure_ascii=False)
n = sum(1 for v in out.values() if v["xg_proxy"])
print(f"\n{n} van {len(out)} duels met een schoten-xG-kans; "
      f"{sum(1 for v in out.values() if v['split'])} met een splitskans")
