"""Voetbalfeiten bij de benen die ik aanbeveel. football-data.co.uk, loopt t/m 14 dec."""
import json
from datetime import date, datetime
from scripts import meetstand

DAY = date(2026, 12, 20)
DUELS = [
    ("La Liga (ESP)", "Alavés", "Elche CF"),
    ("Primeira Liga (POR)", "Santa Clara", "Vitória SC"),
    ("Bundesliga (GER)", "Union Berlin", "TSG Hoffenheim"),
    ("Belgian Pro League (BEL)", "Sint Truiden", "KV Kortrijk"),
    ("Serie B (ITA)", "US Catanzaro 1929", "Arezzo"),
    ("Serie A (ITA)", "Torino", "Cagliari"),
    ("Segunda División (ESP)", "Tenerife", "Oviedo"),
]

def pd(s):
    for f in ("%d/%m/%Y", "%d/%m/%y", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, f).date()
        except Exception:
            pass

out = {}
for comp, home, away in DUELS:
    ms = meetstand.season_matches(comp, DAY) or []
    teams = sorted({t for m in ms for t in (m.home, m.away)})
    h, a = meetstand.resolve(home, teams), meetstand.resolve(away, teams)
    print("=" * 92)
    print(f"{home} – {away}  ({comp})")
    blok = {"home": home, "away": away, "competition": comp}
    for lab, team in (("home", h), ("away", a)):
        if team is None:
            print(f"  {lab}: niet gevonden"); continue
        eigen = sorted((m for m in ms if team in (m.home, m.away)),
                       key=lambda m: pd(m.date) or date(2000, 1, 1))
        kant = [m for m in eigen if (m.home == team) == (lab == "home")]
        def tel(rs):
            w = d = l = gf = ga = 0
            verlies2 = 0
            for m in rs:
                thuis = m.home == team
                f, t = (m.hg, m.ag) if thuis else (m.ag, m.hg)
                gf += f; ga += t
                w += f > t; d += f == t; l += f < t
                verlies2 += (t - f) >= 2
            return w, d, l, gf, ga, verlies2, len(rs)
        w, dd, l, gf, ga, v2, n = tel(eigen)
        kw, kd, kl, kgf, kga, kv2, kn = tel(kant)
        print(f"  {team:22s} {n:2d} duels {w}-{dd}-{l} {gf}:{ga} · met 2+ verschil verloren {v2}/{n}"
              f"  | {'thuis' if lab=='home' else 'uit'} {kn}: {kw}-{kd}-{kl} {kgf}:{kga}"
              f" · 2+ verloren {kv2}/{kn}")
        print(f"     laatste5: " + " | ".join(f"{m.home} {m.hg}-{m.ag} {m.away}" for m in eigen[-5:]))
        blok[lab] = {"team": team, "n": n, "w": w, "d": dd, "l": l, "gf": gf, "ga": ga,
                     "verloren_met_2_of_meer": v2, "kant": [kw, kd, kl, kgf, kga, kv2, kn]}
    out[f"{home} – {away}"] = blok
json.dump(out, open("tmp-run/fb_dec20_dossier2.json", "w"), indent=1, ensure_ascii=False)
