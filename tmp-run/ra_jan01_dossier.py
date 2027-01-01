"""Feiten per ploeg uit football-data.co.uk, voor de voorbeschouwingen van par. 6h."""
import sys
sys.path.insert(0, "/home/user/football")
from datetime import date
from scripts import footballdata, meetstand, teamnames

DAY = date(2027, 1, 1)

def rec(comp, team):
    ms = meetstand.season_matches(comp, DAY)
    naam = meetstand.resolve(team, sorted({m.home for m in ms} | {m.away for m in ms}))
    eigen = [m for m in ms if naam in (m.home, m.away)]
    eigen.sort(key=lambda m: m.date)
    print(f"\n=== {comp} · {team} -> {naam} ({len(eigen)} duels) ===")
    for thuisuit in ("thuis", "uit"):
        sub = [m for m in eigen if (m.home == naam) == (thuisuit == "thuis")]
        w = sum(1 for m in sub if (m.hg > m.ag) == (thuisuit == "thuis") and m.hg != m.ag)
        g = sum(1 for m in sub if m.hg == m.ag)
        v = len(sub) - w - g
        vo = sum(m.hg if thuisuit == "thuis" else m.ag for m in sub)
        te = sum(m.ag if thuisuit == "thuis" else m.hg for m in sub)
        sh = [(m.sot[0] if m.sot and thuisuit=="thuis" else (m.sot[1] if m.sot else None)) for m in sub]
        sht = [(m.sot[1] if m.sot and thuisuit=="thuis" else (m.sot[0] if m.sot else None)) for m in sub]
        sh = [x for x in sh if x is not None]; sht = [x for x in sht if x is not None]
        print(f"  {thuisuit:5s} {len(sub):2d} duels  {w}-{g}-{v}  doelpunten {vo}-{te}"
              + (f"  schoten op doel {sum(sh)/len(sh):.1f} voor / {sum(sht)/len(sht):.1f} tegen" if sh and sht else ""))
    print("  laatste 6:")
    for m in eigen[-6:]:
        plek = "thuis" if m.home == naam else "uit  "
        tegen = m.away if m.home == naam else m.home
        print(f"    {m.date}  {plek}  {m.hg}-{m.ag}  tegen {tegen}")

for comp, teams in (("Championship (ENG)", ["Millwall", "Wolverhampton Wanderers"]),
                    ("Premier League (ENG)", ["Leeds United", "Everton"])):
    for t in teams:
        rec(comp, t)

# onderling duel dit seizoen
for comp, a, b in (("Championship (ENG)", "Millwall", "Wolverhampton Wanderers"),
                   ("Premier League (ENG)", "Leeds United", "Everton")):
    ms = meetstand.season_matches(comp, DAY)
    namen = sorted({m.home for m in ms} | {m.away for m in ms})
    na, nb = meetstand.resolve(a, namen), meetstand.resolve(b, namen)
    h2h = [m for m in ms if {m.home, m.away} == {na, nb}]
    print(f"\nONDERLING {na} – {nb}: " + ("; ".join(f"{m.date} {m.home} {m.hg}-{m.ag} {m.away}" for m in h2h) or "nog niet gespeeld"))
