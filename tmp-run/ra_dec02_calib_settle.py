"""Afwikkeling van het kalibratielogboek van 1 dec 2026 zonder Fotmob.

`calibration.py settle` leest de uitslagen via `settling.DayIndex`, en die gaat naar Fotmob —
dat geeft vandaag HTTP 401. Resultaat: 0 van de 99 open waarnemingen afgewikkeld en
`recalibrate.load_fit().fitted_through` bleef op 2026-11-30 staan, terwijl §6b-5c vraagt dat
dat getal op de vorige rundag of daarna staat.

Dit script vult alleen de rijen waarvoor een ECHTE uitslag beschikbaar is uit het
/scores-endpoint van The Odds API (tmp-run/ra_dec02_scores.json). Dezelfde regel als
`cmd_settle`: won = 1.0 als `outcome` de werkelijke uitkomst is, anders 0.0. Niets wordt
geraden — een rij zonder uitslag blijft open.
"""
import json
from scripts import teamnames

ROWS = "data/calibration.jsonl"
scores = json.load(open("tmp-run/ra_dec02_scores.json"))["scores"]

def fold(n):
    return " ".join(str(n).lower().replace("fc", " ").replace(".", " ").split())

# alle afgeronde duels op naamsleutel, met de losse ploegnamen erbij voor een losse match
index = {}
for sk, rows in scores.items():
    for r in rows:
        if r["hg"] is None or r["ag"] is None:
            continue
        index[(fold(r["home"]), fold(r["away"]))] = (int(r["hg"]), int(r["ag"]), r["commence"][:10])

def find(home, away):
    k = (fold(home), fold(away))
    if k in index:
        return index[k]
    for (h, a), v in index.items():
        if (h.startswith(fold(home)[:9]) or fold(home).startswith(h[:9])) and \
           (a.startswith(fold(away)[:9]) or fold(away).startswith(a[:9])):
            return v
    return None

rows = [json.loads(l) for l in open(ROWS) if l.strip()]
gevuld = niet = 0
onbekend = set()
for r in rows:
    if r.get("won") is not None or " – " not in (r.get("match") or ""):
        continue
    if r["date"] != "2026-12-01":
        continue
    home, away = r["match"].split(" – ", 1)
    hit = find(home, away)
    if not hit:
        niet += 1
        onbekend.add(r["match"])
        continue
    hg, ag, _ = hit
    werd = "thuis" if hg > ag else ("uit" if ag > hg else "gelijk")
    r["won"] = 1.0 if r["outcome"] == werd else 0.0
    gevuld += 1

print(f"{gevuld} waarneming(en) van 1 dec gevuld, {niet} niet gevonden")
if onbekend:
    print("  zonder uitslag:", sorted(onbekend))
if gevuld:
    with open(ROWS, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
klaar = sum(1 for r in rows if r.get("won") is not None)
print(f"logboek: {klaar} van {len(rows)} compleet")
