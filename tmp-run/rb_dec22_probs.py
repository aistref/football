"""Stage 3+5 (kansen) — Run B 21 dec 2026, MEETSTAND (§3).

Geen bekerduels op deze runlijst, dus de basis is per competitie de competitie zelf (§4).
Twee uitzonderingen vandaag:
  - Romanian SuperLiga staat bij football-data.co.uk alleen in een extra-bestand, zonder
    schotenkolommen. De meetstand rekent die niet door: label `meetstand: geen schoten` (§3,
    regel 2). Geen storing, geen actiepunt.
  - HamKam – Kongsvinger is een kwalificatieduel: Kongsvinger komt in het Eliteserien-seizoen
    2026 niet voor (16 ploegen, 240 duels, Kongsvinger staat er niet bij). Zonder basis voor
    BEIDE ploegen is er geen kans — data_tier NONE, net als bij een promovendus zonder gemeten
    divisiepaar (§4, 'Promovendi').

Geen credits: alles komt van football-data.co.uk.
"""
import sys, json
sys.path.insert(0, ".")
from datetime import date
from scripts import meetstand, footballdata

DAY = date(2026, 12, 22)
rl = json.load(open("tmp-run/rb_dec22_stage1.json"))

out = {}
for comp, rows in rl["per_comp"].items():
    spec = footballdata.competition_spec(comp)
    for r in rows:
        key = f"{comp}|{r['home']} – {r['away']}"
        rec = {"competition": comp, **r, "basis": comp, "basis_uitleg": "competitie zelf",
               "fd_spec": list(spec) if spec else None,
               "xg_proxy": None, "split": None}
        if not spec or spec[0] != "main":
            reden = ("meetstand: geen schoten — football-data.co.uk heeft deze competitie "
                     + ("alleen in een extra-bestand zonder schotenkolommen" if spec
                        else "helemaal niet"))
            rec.update({"basis": None, "basis_uitleg": reden,
                        "xg_proxy_reden": reden, "split_reden": reden})
            out[key] = rec
            print(f"{r['kickoff_nl']}  {comp[:26]:26s} {r['home']} – {r['away']}")
            print(f"    NIET DOORGEREKEND : {reden}")
            continue
        # controleer of BEIDE ploegen in het lopende seizoen van deze competitie voorkomen
        ms = meetstand.season_matches(comp, DAY) or []
        teams = sorted({t for m in ms for t in (m.home, m.away)})
        h, a = meetstand.resolve(r["home"], teams), meetstand.resolve(r["away"], teams)
        if not (h and a):
            ontbreekt = ", ".join(n for n, got in ((r["home"], h), (r["away"], a)) if not got)
            reden = (f"geen basis: {ontbreekt} komt in het lopende seizoen van {comp} niet voor "
                     f"({len(teams)} ploegen, {len(ms)} duels) — kwalificatie-/promotieduel")
            rec.update({"basis": None, "basis_uitleg": reden,
                        "xg_proxy_reden": reden, "split_reden": reden})
            out[key] = rec
            print(f"{r['kickoff_nl']}  {comp[:26]:26s} {r['home']} – {r['away']}")
            print(f"    GEEN BASIS : {reden}")
            continue
        px, whyx = meetstand.xg_proxy_probs(comp, r["home"], r["away"], DAY)
        ps, whys = meetstand.split_probs(comp, r["home"], r["away"], DAY)
        rec.update({"xg_proxy_reden": whyx, "split_reden": whys,
                    "resolved": [h, a], "n_season_matches": len(ms)})
        for lab, p in (("xg_proxy", px), ("split", ps)):
            if p:
                rec[lab] = {"lambda_home": round(p.lambda_home, 4), "lambda_away": round(p.lambda_away, 4),
                            "home": round(p.home, 5), "draw": round(p.draw, 5), "away": round(p.away, 5),
                            "over_2_5": round(p.over_2_5, 5), "btts": round(p.btts, 5)}
        out[key] = rec
        print(f"{r['kickoff_nl']}  {comp[:26]:26s} {r['home']} – {r['away']}   [basis: {comp}]")
        print(f"    schoten-xG : {str(whyx)[:52]:52s} " + (f"1X2 {px.home:.3f}/{px.draw:.3f}/{px.away:.3f}  "
              f"lam {px.lambda_home:.2f}-{px.lambda_away:.2f}  O2.5 {px.over_2_5:.3f}  BTTS {px.btts:.3f}" if px else ""))
        print(f"    splits     : {str(whys)[:52]:52s} " + (f"1X2 {ps.home:.3f}/{ps.draw:.3f}/{ps.away:.3f}  "
              f"lam {ps.lambda_home:.2f}-{ps.lambda_away:.2f}  O2.5 {ps.over_2_5:.3f}  BTTS {ps.btts:.3f}" if ps else ""))

json.dump(out, open("tmp-run/rb_dec22_probs.json", "w"), indent=1, ensure_ascii=False)
n = sum(1 for v in out.values() if v["xg_proxy"])
print(f"\n{n} van {len(out)} duels met een schoten-xG-kans; "
      f"{sum(1 for v in out.values() if v['split'])} met een splitskans")
