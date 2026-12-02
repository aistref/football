"""Stage 3 — Run A 2 dec 2026. Bronprobe + datadekkingspoort.

De kanskant is vandaag volledig weggevallen: Fotmob geeft HTTP 401 (x-mas-rejected: missing)
op elk /api/data/-pad, Understat geeft voor de veertiende+1e dag geen JSON, xgscore levert nul
regels, en API_FOOTBALL_KEY is er met opzet niet (besluit 27 sep 2026). Daarmee is er GEEN
xG-bron, en zonder xG kan `model.analyze_match` niet draaien -> poort 5 (beide methodes moeten
de markt dezelfde kant op verslaan) is structureel niet te halen.

Wat er WEL leeft is football-data.co.uk: uitslagen + schoten + schoten op doel over het
lopende seizoen. Dit script meet hoe ver die bron reikt, zodat het besluit van §3 punt 3 met
cijfers kan worden voorgelegd in plaats van met een vermoeden.
"""
import json
from datetime import date
from scripts import footballdata as fd

DAY = date(2026, 12, 2)
rl = json.load(open("tmp-run/ra_dec02_runlist.json"))
mee, per_comp = rl["mee"], rl["per_comp"]

probes = {}
# 1. de drie bronnen die de kanskant hadden moeten leveren
for naam, mod in (("fotmob", "scripts.fotmob"), ("understat", "scripts.understat"),
                  ("xgscore", "scripts.xgscore")):
    probes[naam] = None

# 2. football-data.co.uk per competitie van de runlijst
fdcov = {}
for naam in mee:
    spec = fd.competition_spec(naam)
    if not spec:
        fdcov[naam] = {"status": "niet gedekt door deze bron"}
        continue
    try:
        if spec[0] == "main":
            ms = fd.fetch_division(spec[1], 2026)
        else:
            ms = fd.fetch_extra(spec[1], spec[2])
        tab = fd.season_table(ms)
        met_schoten = sum(1 for m in ms if m.shots)
        fdcov[naam] = {"status": "ok", "slug": spec[1], "duels": len(ms),
                       "ploegen": len(tab), "laatste_duel": ms[-1].date if ms else None,
                       "duels_met_schoten": met_schoten,
                       "doelpunten_per_duel": round(fd.league_goals_per_match(tab), 3)}
    except Exception as e:
        fdcov[naam] = {"status": f"{type(e).__name__}: {str(e)[:120]}"}

print("football-data.co.uk per competitie van de Run A-runlijst:")
for naam in mee:
    c = fdcov[naam]
    n = len(per_comp.get(naam, []))
    vlag = "  <- SPEELT VANDAAG" if n else ""
    if c["status"] == "ok":
        print(f"  {naam:28s} {c['duels']:4d} duels · {c['ploegen']:2d} ploegen · "
              f"schoten bij {c['duels_met_schoten']:4d} · t/m {c['laatste_duel']} "
              f"· {c['doelpunten_per_duel']} dp/duel{vlag}")
    else:
        print(f"  {naam:28s} {c['status']}{vlag}")

actief = [n for n in mee if per_comp.get(n)]
print("\ncompetities met duels in het inzetvenster:", actief)
dekt = [n for n in actief if fdcov[n]["status"] == "ok"]
print("daarvan gedekt door football-data.co.uk:", dekt)
json.dump({"fdcov": fdcov, "actief": actief, "fd_dekt": dekt},
          open("tmp-run/ra_dec02_stage3.json", "w"), indent=1, ensure_ascii=False)
