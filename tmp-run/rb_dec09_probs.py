"""Stage 3+5 (kansen) — Run B 9 dec 2026, MEETSTAND (§3).
Selecteert op de schoten-xG-methode (uitweg c) en logt de splitsmethode ernaast (uitweg b).
Geen credits: alles komt van football-data.co.uk.
"""
import json
from datetime import date
from scripts import footballdata, meetstand

DAY = date(2026, 12, 9)
dl = json.load(open("tmp-run/rb_dec09_daylist.json"))

print("--- dekking bij football-data.co.uk per competitie met een duel vandaag ---")
for comp, rows in dl["per_comp"].items():
    if not rows: continue
    spec = footballdata.competition_spec(comp)
    print(f"  {comp:30s} spec={spec}  "
          + ("hoofdbestand, schoten" if spec and spec[0] == "main"
             else "extra-bestand, GEEN schoten" if spec else "NIET gedekt door deze bron"))

out = {}
for comp, rows in dl["per_comp"].items():
    for r in rows:
        key = f"{comp}|{r['home']} – {r['away']}"
        px, whyx = meetstand.xg_proxy_probs(comp, r["home"], r["away"], DAY)
        ps, whys = meetstand.split_probs(comp, r["home"], r["away"], DAY)
        rec = {"competition": comp, **{k: v for k, v in r.items() if k != "bx"},
               "bx": r.get("bx"),
               "xg_proxy": None, "xg_proxy_reden": whyx, "split": None, "split_reden": whys}
        for lab, p in (("xg_proxy", px), ("split", ps)):
            if p:
                rec[lab] = {"lambda_home": round(p.lambda_home, 4), "lambda_away": round(p.lambda_away, 4),
                            "home": round(p.home, 5), "draw": round(p.draw, 5), "away": round(p.away, 5),
                            "over_2_5": round(p.over_2_5, 5), "btts": round(p.btts, 5)}
        out[key] = rec
        print(f"\n{r['kickoff_nl'][11:]}  {comp[:26]:26s} {r['home']} – {r['away']}")
        print(f"    schoten-xG : {whyx[:70]:70s}" + (f" 1X2 {px.home:.3f}/{px.draw:.3f}/{px.away:.3f}"
              f"  lam {px.lambda_home:.2f}-{px.lambda_away:.2f}  O2.5 {px.over_2_5:.3f}" if px else ""))
        print(f"    splits     : {whys[:70]:70s}" + (f" 1X2 {ps.home:.3f}/{ps.draw:.3f}/{ps.away:.3f}"
              f"  lam {ps.lambda_home:.2f}-{ps.lambda_away:.2f}  O2.5 {ps.over_2_5:.3f}" if ps else ""))

json.dump(out, open("tmp-run/rb_dec09_probs.json", "w"), indent=1, ensure_ascii=False)
n = sum(1 for v in out.values() if v["xg_proxy"])
print(f"\n{n} van {len(out)} duels met een schoten-xG-kans; "
      f"{sum(1 for v in out.values() if v['split'])} met een splitskans")
