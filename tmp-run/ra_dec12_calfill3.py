"""Derde slag — expliciete aliassen, Run A 12 dec 2026.

De fuzzy koppeling van pass 2 is met opzet streng (beste >= 0.60 en 0.12 boven de tweede) en laat
daardoor de korte Engelse namen liggen: "Queens Park Rangers" tegen "QPR" scoort 0.31, "Preston
North End" tegen "Preston" 0.58. Dat zijn geen onzekere gevallen maar bekende afkortingen, dus ze
horen in een alias en niet in een lagere drempel — een lagere drempel zou ook de echt onzekere
gevallen binnenlaten. Elke regel hieronder is tegen de daglijst van de bron nagekeken.
"""
import json
from datetime import date, datetime, timedelta
from pathlib import Path
from scripts import footballdata, teamnames

# (competitie, datum, thuis in het logboek, uit in het logboek) -> (thuis bij de bron, uit bij de bron)
ALIAS = {
    ("Championship (ENG)", "2026-12-08", "Queens Park Rangers", "Wolverhampton Wanderers"):
        ("QPR", "Wolves"),
    ("Championship (ENG)", "2026-12-09", "Preston North End", "Portsmouth"):
        ("Preston", "Portsmouth"),
    ("Belgian Pro League (BEL)", "2026-10-23", "Kortrijk", "KV Mechelen"):
        ("Kortrijk", "Mechelen"),
    ("Eredivisie (NED)", "2026-09-05", "FC Utrecht", "Go Ahead Eagles"):
        ("Utrecht", "Go Ahead Eagles"),
    ("La Liga (ESP)", "2026-09-16", "Levante", "Athletic Club"):
        ("Levante", "Ath Bilbao"),
}

LOG = Path("data/calibration.jsonl")
rows = [json.loads(l) for l in LOG.read_text(encoding="utf-8").splitlines() if l.strip()]

def season_start(d):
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
        return []
    k = (comp, season_start(d))
    if k not in cache:
        try:
            cache[k] = (footballdata.fetch_division(spec[1], season_start(d), permanent=False)
                        if spec[0] == "main" else footballdata.fetch_extra(spec[1], spec[2]))
        except Exception:
            cache[k] = []
    return cache[k]

gevuld, gemist = 0, []
for r in rows:
    if r.get("won") is not None or " – " not in (r.get("match") or ""):
        continue
    home, away = r["match"].split(" – ", 1)
    key = (r["competition"], r["date"], home, away)
    if key not in ALIAS:
        continue
    bh, ba = ALIAS[key]
    d = date.fromisoformat(r["date"])
    hit = None
    for m in matches(r["competition"], d):
        md = parse(m.date)
        if md is None or abs((md - d).days) > 1:
            continue
        if teamnames.norm(m.home) == teamnames.norm(bh) and teamnames.norm(m.away) == teamnames.norm(ba):
            hit = m
            break
    if hit is None or hit.hg is None:
        gemist.append(key)
        continue
    werd = "thuis" if hit.hg > hit.ag else ("uit" if hit.ag > hit.hg else "gelijk")
    r["won"] = 1.0 if r["outcome"] == werd else 0.0
    gevuld += 1
    if r["outcome"] == "thuis":
        print(f"  {r['date']}  {r['competition'][:26]:26s} {r['match'][:40]:40s} -> {hit.hg}-{hit.ag}")

if gevuld:
    with LOG.open("w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
print(f"\n{gevuld} gevuld via alias; niet gevonden: {gemist or 'geen'}")
nog = sum(1 for r in rows if r.get("won") is None)
print(f"nog open in het logboek: {nog} van {len(rows)}")
