"""Het marge- en doelpuntenlogboek weer leesbaar maken — Run A 12 dec 2026.

`margins.py stats`, `margins.py goalbias` en `gridfit.py measure` staan sinds 2 dec op NUL. Ze
vergelijken de opgeslagen lambdas met de werkelijke eindstand, en die eindstand haalden ze élke
run opnieuw op via `settling.DayIndex` -> Fotmob. Fotmob geeft sinds 2 dec 401, dus alle 2834
duels met een lambdapaar vallen weg als "zonder bruikbare eindstand overgeslagen". Op 2 dec is
`_persist_scores` toegevoegd zodat een gevonden eindstand naast de lambdas in `data/run-state/`
wordt weggeschreven — maar die reparatie kan niets wegschrijven zolang de bron niets geeft, dus
de reeks staat nu tien dagen stil.

football-data.co.uk is intussen bijgetrokken tot en met 9 dec en dekt de meeste binnenlandse
competities van Run A en Run B. Deze stap vult daaruit het veld `eindstand` in, met exact de
regel die `_persist_scores` zelf stelt: **alleen aanvullen, nooit overschrijven**. Een duel
zonder eenduidige treffer blijft leeg; er wordt niets geraden.

Wat dit NIET is: geen nieuwe kansbron en geen stap in de analyse. Een eindstand is een uitkomst
en komt ná de beslissing, dus §2 is hier niet in het geding — het is dezelfde soort bron als het
afwikkelen in Stage 0.
"""
import difflib
import json
from datetime import date, datetime, timedelta
from pathlib import Path
from scripts import footballdata, margins, teamnames

STATE_DIR = Path("data/run-state")

rows = margins.load_matches()
open_rows = [r for r in rows if not r.get("eindstand")]
print(f"duels met een lambdapaar: {len(rows)}; zonder weggeschreven eindstand: {len(open_rows)}")
comps = sorted({r["competition"] for r in open_rows})
gedekt = [c for c in comps if footballdata.competition_spec(c)]
print(f"competities: {len(comps)}, waarvan gedekt door football-data.co.uk: {len(gedekt)}")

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
def fixtures(comp, d):
    spec = footballdata.competition_spec(comp)
    if not spec:
        return []
    k = (comp, season_start(d))
    if k not in cache:
        try:
            cache[k] = (footballdata.fetch_division(spec[1], season_start(d), permanent=False)
                        if spec[0] == "main" else footballdata.fetch_extra(spec[1], spec[2]))
        except Exception as exc:
            print(f"  {comp}: {type(exc).__name__}")
            cache[k] = []
    return cache[k]

def ratio(a, b):
    return difflib.SequenceMatcher(None, teamnames.norm(a), teamnames.norm(b)).ratio()

MIN_SCORE, MIN_MARGE = 0.60, 0.12

# per bestand verzamelen, dan in één keer wegschrijven
per_file: dict[str, dict[str, str]] = {}
gevonden = niet = 0
redenen: dict[str, int] = {}
for r in open_rows:
    home, away = r["match"].split(" – ", 1)
    d = date.fromisoformat(r["date"])
    kand = [m for m in fixtures(r["competition"], d)
            if (parse(m.date) or d + timedelta(days=99)) in (d, d + timedelta(days=1), d - timedelta(days=1))]
    if not kand:
        niet += 1
        redenen["geen duel op deze datum bij de bron"] = redenen.get("geen duel op deze datum bij de bron", 0) + 1
        continue
    scored = sorted(((min(ratio(m.home, home), ratio(m.away, away)), m) for m in kand),
                    reverse=True, key=lambda t: t[0])
    beste, m = scored[0]
    tweede = scored[1][0] if len(scored) > 1 else 0.0
    if beste < MIN_SCORE or (beste - tweede) < MIN_MARGE or m.hg is None or m.ag is None:
        niet += 1
        redenen["niet eenduidig te koppelen"] = redenen.get("niet eenduidig te koppelen", 0) + 1
        continue
    per_file.setdefault(r["_state_path"], {})[r["match"]] = f"{m.hg}-{m.ag}"
    gevonden += 1

print(f"\ngekoppeld: {gevonden}, niet gekoppeld: {niet}")
for k, v in sorted(redenen.items(), key=lambda t: -t[1]):
    print(f"   {v:5d}  {k}")

# wegschrijven: alleen aanvullen, nooit overschrijven
weg = raakte = 0
for pad, per_match in per_file.items():
    state = json.loads(Path(pad).read_text())
    geraakt = False
    for block in (state.get("competitions") or {}).values():
        if not isinstance(block, dict):
            continue
        for mm in block.get("matches") or []:
            if not isinstance(mm, dict):
                continue
            naam = mm.get("match")
            if naam in per_match and not mm.get("eindstand"):
                mm["eindstand"] = per_match[naam]
                mm["eindstand_bron"] = "football-data.co.uk (12 dec 2026, Fotmob gaf 401)"
                weg += 1
                geraakt = True
    if geraakt:
        Path(pad).write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
        raakte += 1
print(f"\n{weg} eindstand(en) weggeschreven in {raakte} bestand(en) in data/run-state/")
