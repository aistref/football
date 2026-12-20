"""Schoten-xG en splitskansen voor de Run B-duels van vandaag — alleen als
TEGENSPRAAK-CONTROLE bij de freebetselecties, niet om op te selecteren.
Geen credits: football-data.co.uk.
"""
import json
from datetime import date
from scripts import meetstand

DAY = date(2026, 12, 20)
rl = json.load(open("tmp-run/fb_dec20_runlist_b.json"))

out = {}
for comp, rows in rl["per_comp"].items():
    for r in rows:
        key = f"{comp}|{r['home']} – {r['away']}"
        try:
            px, whyx = meetstand.xg_proxy_probs(comp, r["home"], r["away"], DAY)
        except Exception as exc:
            px, whyx = None, f"{type(exc).__name__}: {exc}"
        try:
            ps, whys = meetstand.split_probs(comp, r["home"], r["away"], DAY)
        except Exception as exc:
            ps, whys = None, f"{type(exc).__name__}: {exc}"
        rec = {"competition": comp, **r, "xg_proxy": None, "xg_proxy_reden": str(whyx),
               "split": None, "split_reden": str(whys)}
        for lab, p in (("xg_proxy", px), ("split", ps)):
            if p:
                rec[lab] = {"lambda_home": round(p.lambda_home, 4), "lambda_away": round(p.lambda_away, 4),
                            "home": round(p.home, 5), "draw": round(p.draw, 5), "away": round(p.away, 5),
                            "over_2_5": round(p.over_2_5, 5), "btts": round(p.btts, 5)}
        out[key] = rec
        mark = "ok " if px else "GEEN"
        print(f"{mark} {comp[:26]:26s} {r['home'][:20]:20s} - {r['away'][:20]:20s}"
              + (f"  1X2 {px.home:.3f}/{px.draw:.3f}/{px.away:.3f}" if px else f"  {str(whyx)[:50]}"))

json.dump(out, open("tmp-run/fb_dec20_probs_b.json", "w"), indent=1, ensure_ascii=False)
n = sum(1 for v in out.values() if v["xg_proxy"])
print(f"\n{n} van {len(out)} Run B-duels met een schoten-xG-kans")
