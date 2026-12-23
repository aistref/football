"""Stage 3+5 (kansen) — Run B 23 dec 2026, MEETSTAND (par. 3).

Run B kent geen toernooien (run-b.md), dus de basis is de competitie zelf; de omweg langs
par. 4 "In een beker ligt de basis per WEDSTRIJD" is hier niet nodig. Geen credits:
alles komt van football-data.co.uk. Fotmob geeft HTTP 403 (22e dag), dus de gewone xG-route
van par. 1 heeft geen invoer.
"""
import json
from datetime import date
from scripts import meetstand, footballdata

DAY = date(2026, 12, 23)
rl = json.load(open("tmp-run/rb_dec23_runlist.json"))

out = {}
for comp, rows in rl["per_comp"].items():
    for r in rows:
        key = f"{comp}|{r['home']} – {r['away']}"
        spec = footballdata.competition_spec(comp)
        if not spec or spec[0] != "main":
            reden = f"meetstand: geen schoten — {comp} heeft bij football-data.co.uk geen hoofdbestand"
            out[key] = {"competition": comp, **r, "basis": None, "basis_uitleg": reden,
                        "xg_proxy": None, "xg_proxy_reden": reden,
                        "split": None, "split_reden": reden}
            print(f"{r['kickoff_nl']}  {comp[:28]:28s} {r['home']} – {r['away']}\n    {reden}")
            continue
        try:
            px, whyx = meetstand.xg_proxy_probs(comp, r["home"], r["away"], DAY)
        except Exception as exc:
            px, whyx = None, f"{type(exc).__name__}: {exc}"
        try:
            ps, whys = meetstand.split_probs(comp, r["home"], r["away"], DAY)
        except Exception as exc:
            ps, whys = None, f"{type(exc).__name__}: {exc}"
        rec = {"competition": comp, **r, "basis": comp, "basis_uitleg": "competitie zelf",
               "xg_proxy": None, "xg_proxy_reden": whyx, "split": None, "split_reden": whys}
        for lab, p in (("xg_proxy", px), ("split", ps)):
            if p:
                rec[lab] = {"lambda_home": round(p.lambda_home, 4), "lambda_away": round(p.lambda_away, 4),
                            "home": round(p.home, 5), "draw": round(p.draw, 5), "away": round(p.away, 5),
                            "over_2_5": round(p.over_2_5, 5), "btts": round(p.btts, 5)}
        out[key] = rec
        print(f"{r['kickoff_nl']}  {comp[:28]:28s} {r['home']} – {r['away']}   [basis: {comp}]")
        print(f"    schoten-xG : {str(whyx)[:46]:46s} " + (f"1X2 {px.home:.3f}/{px.draw:.3f}/{px.away:.3f}  "
              f"lam {px.lambda_home:.2f}-{px.lambda_away:.2f}  O2.5 {px.over_2_5:.3f}  BTTS {px.btts:.3f}" if px else ""))
        print(f"    splits     : {str(whys)[:46]:46s} " + (f"1X2 {ps.home:.3f}/{ps.draw:.3f}/{ps.away:.3f}  "
              f"lam {ps.lambda_home:.2f}-{ps.lambda_away:.2f}  O2.5 {ps.over_2_5:.3f}  BTTS {ps.btts:.3f}" if ps else ""))

json.dump(out, open("tmp-run/rb_dec23_probs.json", "w"), indent=1, ensure_ascii=False)
n = sum(1 for v in out.values() if v["xg_proxy"])
print(f"\n{n} van {len(out)} duels met een schoten-xG-kans; "
      f"{sum(1 for v in out.values() if v['split'])} met een splitskans")
