"""Feiten per ploeg, chronologisch correct, voor de voorbeschouwingen van par. 6h."""
import sys
sys.path.insert(0, "/home/user/football")
from datetime import date, datetime
from scripts import meetstand

DAY = date(2027, 1, 1)

def key(m):
    for f in ("%d/%m/%Y", "%d/%m/%y", "%Y-%m-%d"):
        try: return datetime.strptime(m.date, f).date()
        except ValueError: pass
    return date(1900, 1, 1)

def rec(comp, team):
    ms = meetstand.season_matches(comp, DAY)
    naam = meetstand.resolve(team, sorted({m.home for m in ms} | {m.away for m in ms}))
    eigen = sorted([m for m in ms if naam in (m.home, m.away)], key=key)
    print(f"\n=== {comp} · {naam} ({len(eigen)} duels, t/m {key(eigen[-1])}) ===")
    for tu in ("thuis", "uit"):
        sub = [m for m in eigen if (m.home == naam) == (tu == "thuis")]
        w = sum(1 for m in sub if (m.hg > m.ag) == (tu == "thuis") and m.hg != m.ag)
        g = sum(1 for m in sub if m.hg == m.ag)
        print(f"  {tu:5s} {len(sub):2d}: {w} winst, {g} gelijk, {len(sub)-w-g} verlies"
              f"  doelpunten {sum(m.hg if tu=='thuis' else m.ag for m in sub)}-"
              f"{sum(m.ag if tu=='thuis' else m.hg for m in sub)}")
    print("  laatste 7 (chronologisch):")
    for m in eigen[-7:]:
        eg, te = (m.hg, m.ag) if m.home == naam else (m.ag, m.hg)
        tegen = m.away if m.home == naam else m.home
        uitslag = "W" if eg > te else ("G" if eg == te else "V")
        print(f"    {key(m)}  {'thuis' if m.home==naam else 'uit  '}  {eg}-{te} {uitslag}  {tegen}")

for comp, teams in (("Championship (ENG)", ["Millwall", "Wolverhampton Wanderers"]),
                    ("Premier League (ENG)", ["Leeds United", "Everton"])):
    for t in teams:
        rec(comp, t)
