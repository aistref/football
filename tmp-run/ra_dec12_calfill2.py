"""Tweede slag op het kalibratielogboek — Run A 12 dec 2026.

Pass 1 (`ra_dec12_calfill.py`) koppelde op `teamnames.norm` en `is_abbreviation` en liet 69
waarnemingen open. Een deel daarvan staat wél bij football-data.co.uk, maar onder de korte naam
("QPR" voor Queens Park Rangers, "Wolves", "West Brom", "Verona", "Catanzaro", "Goztep").

Deze pass koppelt op DATUM + beide ploegnamen met `difflib`, en eist dat de beste kandidaat
uniek is en ruim boven de tweede ligt. De datum pint de fixtureset vast, dus binnen één dag en
één competitie is het aantal kandidaten klein — dat is wat deze koppeling veilig maakt. Een duel
zonder eenduidige treffer blijft open; er wordt niets geraden.
"""
import difflib
import json
from datetime import date, datetime, timedelta
from pathlib import Path
from scripts import footballdata, teamnames

LOG = Path("data/calibration.jsonl")
rows = [json.loads(l) for l in LOG.read_text(encoding="utf-8").splitlines() if l.strip()]
open_rows = [r for r in rows if r.get("won") is None and " – " in (r.get("match") or "")]
print("nog open na pass 1:", len(open_rows))

def season_start(d: date) -> int:
    return d.year if d.month >= 7 else d.year - 1

def parse(s):
    for f in ("%d/%m/%Y", "%d/%m/%y", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, f).date()
        except ValueError:
            pass
    return None

cache = {}
def matches(comp, d):
    spec = footballdata.competition_spec(comp)
    if not spec:
        return None
    k = (comp, season_start(d))
    if k not in cache:
        try:
            if spec[0] == "main":
                cache[k] = footballdata.fetch_division(spec[1], season_start(d), permanent=False)
            else:
                cache[k] = footballdata.fetch_extra(spec[1], spec[2])
        except Exception as exc:
            print(f"  {comp}: {type(exc).__name__}")
            cache[k] = []
    return cache[k]

def score(a, b):
    return difflib.SequenceMatcher(None, teamnames.norm(a), teamnames.norm(b)).ratio()

MIN_SCORE = 0.60     # beide ploegen minstens zo goed
MIN_MARGE = 0.12     # en de beste kandidaat zo veel beter dan de tweede

gevuld, nog_open, gekoppeld = 0, [], []
for r in open_rows:
    home, away = r["match"].split(" – ", 1)
    d = date.fromisoformat(r["date"])
    ms = matches(r["competition"], d) or []
    kand = [m for m in ms if (parse(m.date) or d + timedelta(days=9)) in
            (d, d + timedelta(days=1), d - timedelta(days=1))]
    if not kand:
        nog_open.append((r, "geen duel op deze datum bij de bron"))
        continue
    scored = sorted(((min(score(m.home, home), score(m.away, away)), m) for m in kand),
                    reverse=True, key=lambda t: t[0])
    beste, m = scored[0]
    tweede = scored[1][0] if len(scored) > 1 else 0.0
    if beste < MIN_SCORE or (beste - tweede) < MIN_MARGE:
        nog_open.append((r, f"niet eenduidig (beste {beste:.2f}, tweede {tweede:.2f})"))
        continue
    if m.hg is None or m.ag is None:
        nog_open.append((r, "duel gevonden maar zonder uitslag"))
        continue
    werd = "thuis" if m.hg > m.ag else ("uit" if m.ag > m.hg else "gelijk")
    r["won"] = 1.0 if r["outcome"] == werd else 0.0
    gevuld += 1
    if r["outcome"] == "thuis":
        gekoppeld.append(f"{r['date']} {r['competition'][:26]:26s} {r['match']}"
                         f"  ->  {m.home} {m.hg}-{m.ag} {m.away}  (score {beste:.2f})")

if gevuld:
    with LOG.open("w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

print(f"\n{gevuld} waarneming(en) gevuld, {len(nog_open)} nog open\n")
print("GEKOPPELD:")
for g in gekoppeld:
    print("  ", g)
print("\nBLIJFT OPEN:")
for r, why in nog_open:
    if r["outcome"] == "thuis":
        print(f"   {r['date']}  {r['competition'][:28]:28s} {r['match'][:42]:42s} — {why}")
