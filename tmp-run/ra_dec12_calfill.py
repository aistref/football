"""Stage 0 — kalibratielogboek afwikkelen ZONDER Fotmob, Run A 12 dec 2026.

`calibration.py settle` leest de uitslagen via `settling.DayIndex` -> Fotmob, en die geeft sinds
2 dec HTTP 401 (vandaag de elfde dag). Op 2 dec zijn de open waarnemingen daarom gevuld uit het
/scores-endpoint van The Odds API; dat kost credits. football-data.co.uk is intussen bijgetrokken
tot en met 9 dec (op 9 dec stond die bron nog op 6 dec), dus de uitslagen zijn vandaag GRATIS te
halen. Zelfde regel als `calibration.cmd_settle`: won = 1.0 als `outcome` de werkelijke uitkomst
is, anders 0.0. Niets geraden; een duel dat de bron niet heeft blijft open.
"""
import json
from datetime import date, datetime, timedelta
from pathlib import Path
from scripts import footballdata, teamnames

LOG = Path("data/calibration.jsonl")
rows = [json.loads(l) for l in LOG.read_text(encoding="utf-8").splitlines() if l.strip()]
open_rows = [r for r in rows if r.get("won") is None and " – " in (r.get("match") or "")]
comps = sorted({r["competition"] for r in open_rows})
print("open waarnemingen:", len(open_rows), "in", len(comps), "competities")

def season_start(d: date) -> int:
    return d.year if d.month >= 7 else d.year - 1

def parse(s):
    for f in ("%d/%m/%Y", "%d/%m/%y", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, f).date()
        except ValueError:
            pass
    return None

# per competitie één download, gecached in dit proces
cache = {}
def matches(comp, d: date):
    spec = footballdata.competition_spec(comp)
    if not spec:
        return None
    k = (comp, season_start(d))
    if k in cache:
        return cache[k]
    try:
        if spec[0] == "main":
            ms = footballdata.fetch_division(spec[1], season_start(d), permanent=False)
        else:
            ms = footballdata.fetch_extra(spec[1], spec[2])
    except Exception as exc:
        print(f"  {comp}: bron gaf {type(exc).__name__}")
        ms = []
    cache[k] = ms
    return ms

def find(comp, d: date, home, away):
    ms = matches(comp, d)
    if not ms:
        return None
    nh, na = teamnames.norm(home), teamnames.norm(away)
    best = None
    for m in ms:
        md = parse(m.date)
        if md is None or abs((md - d).days) > 1:
            continue
        mh, ma = teamnames.norm(m.home), teamnames.norm(m.away)
        if mh == nh and ma == na:
            return m
        if best is None and (
            teamnames.is_abbreviation(m.home, home) or teamnames.is_abbreviation(home, m.home)
        ) and (
            teamnames.is_abbreviation(m.away, away) or teamnames.is_abbreviation(away, m.away)
        ):
            best = m
    return best

gevuld, nog_open, per_comp = 0, [], {}
for r in open_rows:
    home, away = r["match"].split(" – ", 1)
    d = date.fromisoformat(r["date"])
    m = find(r["competition"], d, home, away)
    if m is None or m.hg is None or m.ag is None:
        nog_open.append(r)
        continue
    werd = "thuis" if m.hg > m.ag else ("uit" if m.ag > m.hg else "gelijk")
    r["won"] = 1.0 if r["outcome"] == werd else 0.0
    gevuld += 1
    per_comp.setdefault(r["competition"], set()).add(f"{r['match']} {m.hg}-{m.ag}")

if gevuld:
    with LOG.open("w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

print(f"\n{gevuld} waarneming(en) gevuld uit football-data.co.uk, {len(nog_open)} nog open")
for comp, s in sorted(per_comp.items()):
    print(f"  {comp}: {len(s)} duel(s)")
    for x in sorted(s):
        print("      ", x)
print("\nnog open:")
for r in nog_open:
    if r["outcome"] == "thuis":
        print(f"   {r['date']}  {r['competition']:32s} {r['match']}")
