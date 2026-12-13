"""Stage 0 — Run A 13 dec 2026. Uitslagen van 12 dec ophalen voor de 19 openstaande
schaduwrijen. Fotmob geeft sinds 2 dec 401, dus football-data.co.uk is de bron (gratis),
met BetExplorer als tweede. Alleen eenduidige treffers; niets geraden.
"""
import difflib, json
from datetime import date, datetime, timedelta
from scripts import footballdata, teamnames

DAY = date(2026, 12, 13)
MATCHDAY = date(2026, 12, 12)

rows = []
for l in open("data/shadow.jsonl"):
    l = l.strip()
    if not l:
        continue
    d = json.loads(l)
    if d.get("result") in (None, "pending", ""):
        rows.append(d)
print(f"openstaande schaduwrijen: {len(rows)}")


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
            laatst = max((parse(m.date) for m in cache[k] if parse(m.date)), default=None)
            print(f"  {comp:34} {len(cache[k]):4d} rijen, laatste datum {laatst}")
        except Exception as exc:
            print(f"  {comp:34} FOUT {type(exc).__name__}: {exc}")
            cache[k] = []
    return cache[k]


def ratio(a, b):
    return difflib.SequenceMatcher(None, teamnames.norm(a), teamnames.norm(b)).ratio()


MIN_SCORE, MIN_MARGE = 0.60, 0.12
res, mislukt = {}, []
for d in rows:
    home, away = d["match"].split(" – ", 1)
    md = date.fromisoformat(d["date"])
    kand = [m for m in fixtures(d.get("competition", ""), md)
            if (parse(m.date) or md + timedelta(days=99))
            in (md, md + timedelta(days=1), md - timedelta(days=1))]
    if not kand:
        mislukt.append((d["id"], d["match"], "geen duel op deze datum bij de bron"))
        continue
    scored = sorted(((min(ratio(m.home, home), ratio(m.away, away)), m) for m in kand),
                    reverse=True, key=lambda t: t[0])
    beste, m = scored[0]
    tweede = scored[1][0] if len(scored) > 1 else 0.0
    if beste < MIN_SCORE or (beste - tweede) < MIN_MARGE or m.hg is None or m.ag is None:
        mislukt.append((d["id"], d["match"], f"niet eenduidig (score {beste:.2f}, tweede {tweede:.2f})"))
        continue
    res[d["id"]] = {"score": f"{int(m.hg)}-{int(m.ag)}", "bron": "football-data.co.uk",
                    "fd_home": m.home, "fd_away": m.away, "match": d["match"],
                    "markt": d.get("market"), "selectie": d.get("selection") or d.get("sel"),
                    "odds": d.get("odds")}

print(f"\ngekoppeld: {len(res)} · niet gekoppeld: {len(mislukt)}")
for i, mm, r in mislukt:
    print(f"   NIET  {mm:44} {r}")
for i, v in res.items():
    print(f"   OK    {v['match']:44} {v['score']}")
json.dump({"res": res, "mislukt": mislukt}, open("tmp-run/ra_dec13_eindstanden.json", "w"),
          indent=1, ensure_ascii=False)
