"""Materiaal voor de drie voorbeschouwingen. Fotmob geeft 403, dus `preview.match_block` en
`marketform.match_block` kunnen niet draaien (par. 6b-5h/5i). football-data.co.uk heeft wél de
uitslagen van het lopende seizoen, met schoten — die vullen de voetbalfeiten.
LET OP: die bron loopt tot en met 14 december, dus de speelronde van 19/20 december zit er niet in.
"""
import json
from datetime import date, datetime
from scripts import meetstand

DAY = date(2026, 12, 20)
DUELS = [
    ("Eredivisie (NED)", "NEC Nijmegen", "ADO Den Haag"),
    ("Eredivisie (NED)", "Go Ahead Eagles", "Ajax"),
    ("Premier League (ENG)", "Sunderland", "Crystal Palace"),
]
LINES = (1.5, 2.5, 3.5)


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
    blok = {"competition": comp, "home": home, "away": away, "fd_home": h, "fd_away": a,
            "laatste_datum_in_de_bron": str(max(d for d in (pd(m.date) for m in ms) if d))}
    for lab, team in (("home", h), ("away", a)):
        eigen = [m for m in ms if team in (m.home, m.away)]
        eigen.sort(key=lambda m: pd(m.date) or date(2000, 1, 1))
        thuisuit = [m for m in eigen if (m.home == team) == (lab == "home")]
        def tel(rs):
            w = l = d = gf = ga = 0
            boven = {x: 0 for x in LINES}
            btts = 0
            for m in rs:
                thuis = m.home == team
                f, t = (m.hg, m.ag) if thuis else (m.ag, m.hg)
                gf += f; ga += t
                w += f > t; l += f < t; d += f == t
                for x in LINES:
                    boven[x] += (m.hg + m.ag) > x
                btts += (m.hg > 0 and m.ag > 0)
            return {"n": len(rs), "w": w, "d": d, "l": l, "gf": gf, "ga": ga,
                    "boven": {str(k): v for k, v in boven.items()}, "btts": btts}
        blok[lab] = {
            "naam": team, "seizoen": tel(eigen), "eigen_kant": tel(thuisuit),
            "laatste5": [f"{m.date} {m.home} {m.hg}-{m.ag} {m.away}" for m in eigen[-5:]],
            "laatste5_kant": [f"{m.date} {m.home} {m.hg}-{m.ag} {m.away}" for m in thuisuit[-5:]],
            "vorm": "".join(("W" if ((m.hg > m.ag) == (m.home == team) and m.hg != m.ag)
                             else ("D" if m.hg == m.ag else "L")) for m in eigen[-6:]),
        }
    onderling = [m for m in ms if {m.home, m.away} == {h, a}]
    blok["onderling_dit_seizoen"] = [f"{m.date} {m.home} {m.hg}-{m.ag} {m.away}" for m in onderling]
    out[f"{home} – {away}"] = blok

for naam, b in out.items():
    print("=" * 90)
    print(naam, "|", b["competition"], "| bron t/m", b["laatste_datum_in_de_bron"])
    for lab in ("home", "away"):
        t = b[lab]; s = t["seizoen"]; k = t["eigen_kant"]
        print(f"  {t['naam']:22s} {s['n']:2d} duels {s['w']}-{s['d']}-{s['l']}  {s['gf']}:{s['ga']}"
              f"  vorm {t['vorm']}  | {'thuis' if lab=='home' else 'uit'} {k['n']} duels "
              f"{k['w']}-{k['d']}-{k['l']} {k['gf']}:{k['ga']}")
        print(f"     boven 2.5: {s['boven']['2.5']}/{s['n']} · boven 3.5: {s['boven']['3.5']}/{s['n']}"
              f" · beide scoren: {s['btts']}/{s['n']}")
        for r in t["laatste5"]:
            print("      ", r)
    print("  onderling dit seizoen:", b["onderling_dit_seizoen"] or "nog niet gespeeld")
json.dump(out, open("tmp-run/ra_dec20_dossier.json", "w"), indent=1, ensure_ascii=False)
