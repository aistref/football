"""Stage 3+5 (kansen) — Run A 16 dec 2026, MEETSTAND (par. 3).

Nieuw vandaag: tien van de veertien duels zijn bekerduels (cups.EARLY_START bindt vanaf vandaag).
Par. 4 "In een beker ligt de basis per WEDSTRIJD, niet per toernooi": een bekerduel krijgt daarom
de divisie van de twee clubs zelf. Die wordt hier gezocht door beide ploegnamen in het lopende
seizoen van elke kandidaat-divisie te proberen; alleen als BEIDE in dezelfde divisie oplossen is er
een basis. Lukt dat niet, dan is het duel data_tier NONE - dat is bij amateur- en
Primera-Federacion-clubs de verwachte uitkomst (zie run-a.md, "Waarom deze grens er is").

Geen credits: alles komt van football-data.co.uk.
"""
import json
from datetime import date
from scripts import meetstand, footballdata

DAY = date(2026, 12, 16)
rl = json.load(open("tmp-run/ra_dec16_runlist.json"))

# Kandidaat-divisies per bekertoernooi, sterkste eerst.
BEKER_BASIS = {
    "League Cup (ENG)": ["Premier League (ENG)", "Championship (ENG)", "League One (ENG)", "League Two (ENG)"],
    "Coppa Italia (ITA)": ["Serie A (ITA)", "Serie B (ITA)"],
    "Copa del Rey (ESP)": ["La Liga (ESP)", "Segunda División (ESP)"],
    "KNVB Beker (NED)": ["Eredivisie (NED)"],
    "FA Cup (ENG)": ["Premier League (ENG)", "Championship (ENG)", "League One (ENG)", "League Two (ENG)"],
    "DFB Pokal (GER)": ["Bundesliga (GER)", "2. Bundesliga (GER)"],
}


def basis_voor(comp, home, away):
    """(divisienaam, uitleg) waarin BEIDE ploegen van dit duel staan, of (None, reden)."""
    if comp not in BEKER_BASIS:
        return comp, "competitie zelf"
    geprobeerd = []
    for div in BEKER_BASIS[comp]:
        spec = footballdata.competition_spec(div)
        if not spec or spec[0] != "main":
            geprobeerd.append(f"{div}: geen schoten bij football-data")
            continue
        try:
            ms = meetstand.season_matches(div, DAY) or []
        except Exception as exc:
            geprobeerd.append(f"{div}: {type(exc).__name__}")
            continue
        teams = sorted({t for m in ms for t in (m.home, m.away)})
        h, a = meetstand.resolve(home, teams), meetstand.resolve(away, teams)
        if h and a:
            return div, f"beide ploegen in {div}"
        geprobeerd.append(f"{div}: {'thuis' if h else ''}{'/' if h and a else ''}{'uit' if a else ''} "
                          f"{'niet gevonden' if not (h or a) else 'maar niet beide'}")
    return None, "geen divisie met beide ploegen (" + "; ".join(geprobeerd) + ")"


out = {}
for comp, rows in rl["per_comp"].items():
    for r in rows:
        key = f"{comp}|{r['home']} – {r['away']}"
        basis, uitleg = basis_voor(comp, r["home"], r["away"])
        if basis is None:
            rec = {"competition": comp, **r, "basis": None, "basis_uitleg": uitleg,
                   "xg_proxy": None, "xg_proxy_reden": "geen basis per wedstrijd: " + uitleg,
                   "split": None, "split_reden": "geen basis per wedstrijd: " + uitleg}
            out[key] = rec
            print(f"{r['kickoff_nl']}  {comp[:24]:24s} {r['home']} – {r['away']}")
            print(f"    GEEN BASIS : {uitleg[:150]}")
            continue
        px, whyx = meetstand.xg_proxy_probs(basis, r["home"], r["away"], DAY)
        ps, whys = meetstand.split_probs(basis, r["home"], r["away"], DAY)
        rec = {"competition": comp, **r, "basis": basis, "basis_uitleg": uitleg,
               "xg_proxy": None, "xg_proxy_reden": whyx,
               "split": None, "split_reden": whys}
        for lab, p in (("xg_proxy", px), ("split", ps)):
            if p:
                rec[lab] = {"lambda_home": round(p.lambda_home, 4), "lambda_away": round(p.lambda_away, 4),
                            "home": round(p.home, 5), "draw": round(p.draw, 5), "away": round(p.away, 5),
                            "over_2_5": round(p.over_2_5, 5), "btts": round(p.btts, 5)}
        out[key] = rec
        print(f"{r['kickoff_nl']}  {comp[:24]:24s} {r['home']} – {r['away']}   [basis: {basis}]")
        print(f"    schoten-xG : {str(whyx)[:50]:50s} " + (f"1X2 {px.home:.3f}/{px.draw:.3f}/{px.away:.3f}  "
              f"lam {px.lambda_home:.2f}-{px.lambda_away:.2f}  O2.5 {px.over_2_5:.3f}  BTTS {px.btts:.3f}" if px else ""))
        print(f"    splits     : {str(whys)[:50]:50s} " + (f"1X2 {ps.home:.3f}/{ps.draw:.3f}/{ps.away:.3f}  "
              f"lam {ps.lambda_home:.2f}-{ps.lambda_away:.2f}  O2.5 {ps.over_2_5:.3f}  BTTS {ps.btts:.3f}" if ps else ""))

json.dump(out, open("tmp-run/ra_dec16_probs.json", "w"), indent=1, ensure_ascii=False)
n = sum(1 for v in out.values() if v["xg_proxy"])
print(f"\n{n} van {len(out)} duels met een schoten-xG-kans; "
      f"{sum(1 for v in out.values() if v['split'])} met een splitskans")
