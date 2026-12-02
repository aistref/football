"""Stage 3 — Run B 2 dec 2026. Bronprobe + datadekkingspoort.

De kanskant is vandaag volledig weg: Fotmob geeft HTTP 401 (x-mas-rejected: missing) op elk
/api/data/-pad, Understat geeft geen JSON, xgscore nul regels, en API_FOOTBALL_KEY is er met
opzet niet (besluit 27 sep 2026). Zonder xG kan model.analyze_match niet draaien en is poort 5
niet te halen -> data_tier = NONE.

Dit script meet (a) elke bron zelf, en (b) hoe ver football-data.co.uk reikt over DEZE runlijst,
zodat het besluitpunt dat Run A vanmorgen heeft voorgelegd met cijfers voor Run B's lijst staat
in plaats van met een vermoeden.
"""
import json, urllib.request, urllib.error
from datetime import date
from scripts import footballdata as fd

DAY = date(2026, 12, 2)
rl = json.load(open("tmp-run/rb_dec02_runlist.json"))
per_comp, RUNLIST = rl["per_comp"], rl["runlist"]
KALENDERJAAR = {"Eliteserien (NOR)", "Allsvenskan (SWE)", "MLS (USA)", "Série A (BRA)"}

def probe(url, naam):
    try:
        with urllib.request.urlopen(urllib.request.Request(
                url, headers={"User-Agent": "Mozilla/5.0"}), timeout=25) as r:
            body = r.read()
            return {"status": f"HTTP {r.status}", "bytes": len(body),
                    "json": body[:1].decode("utf-8", "ignore") in "[{"}
    except urllib.error.HTTPError as e:
        hdr = {k.lower(): v for k, v in dict(e.headers).items()}
        return {"status": f"HTTP {e.code}", "x-mas-rejected": hdr.get("x-mas-rejected", ""),
                "bytes": 0, "json": False}
    except Exception as e:
        return {"status": f"{type(e).__name__}: {str(e)[:80]}", "bytes": 0, "json": False}

probes = {
    "fotmob_matches": probe("https://www.fotmob.com/api/data/matches?date=20261202", "fotmob"),
    "fotmob_leagues_l1": probe("https://www.fotmob.com/api/data/leagues?id=108&season=2025%2F2026", "fotmob"),
    "fotmob_home": probe("https://www.fotmob.com/", "fotmob"),
    "understat_epl": probe("https://understat.com/getLeagueData/EPL/2026", "understat"),
}
print("bronprobe:")
for k, v in probes.items():
    print(f"  {k:22s} {v['status']:12s} bytes={v['bytes']:7d} json={v['json']} {v.get('x-mas-rejected','')}")

try:
    from scripts import xgscore
    xg = xgscore.fetch_today()
    probes["xgscore"] = {"status": f"{len(xg)} regels", "bytes": 0, "json": False}
except Exception as e:
    probes["xgscore"] = {"status": f"{type(e).__name__}: {str(e)[:80]}", "bytes": 0, "json": False}
print(f"  {'xgscore':22s} {probes['xgscore']['status']}")

fdcov = {}
for naam in RUNLIST:
    spec = fd.competition_spec(naam)
    if not spec:
        fdcov[naam] = {"status": "niet gedekt door deze bron"}
        continue
    try:
        if spec[0] == "main":
            ms = fd.fetch_division(spec[1], 2026)
            seiz = "2026/2027"
        else:
            seiz = "2026" if naam in KALENDERJAAR else "2026/2027"
            ms = fd.fetch_extra(spec[1], spec[2], seiz)
        tab = fd.season_table(ms)
        fdcov[naam] = {"status": "ok", "bron": spec[0], "sleutel": spec[1], "seizoen": seiz,
                       "duels": len(ms), "ploegen": len(tab),
                       "laatste_duel": ms[-1].date if ms else None,
                       "duels_met_schoten": sum(1 for m in ms if m.shots),
                       "doelpunten_per_duel": round(fd.league_goals_per_match(tab), 3) if tab else None}
    except Exception as e:
        fdcov[naam] = {"status": f"{type(e).__name__}: {str(e)[:120]}"}

print("\nfootball-data.co.uk per competitie van de Run B-runlijst (lopend seizoen):")
for naam in RUNLIST:
    c, n = fdcov[naam], len(per_comp.get(naam, []))
    vlag = f"  <- {n} DUEL(S) VANDAAG" if n else ""
    if c["status"] == "ok":
        print(f"  {naam:30s} {c['duels']:4d} duels · {c['ploegen']:2d} ploegen · "
              f"schoten bij {c['duels_met_schoten']:4d} · t/m {c['laatste_duel']} "
              f"· {c['doelpunten_per_duel']} dp/duel{vlag}")
    else:
        print(f"  {naam:30s} {c['status']}{vlag}")

actief = [n for n in RUNLIST if per_comp.get(n)]
dekt = [n for n in actief if fdcov[n]["status"] == "ok"]
print("\ncompetities met duels in het inzetvenster:", actief)
print("daarvan gedekt door football-data.co.uk:", dekt)
print("duels gedekt:", sum(len(per_comp[n]) for n in dekt), "van", sum(len(per_comp[n]) for n in actief))
json.dump({"probes": probes, "fdcov": fdcov, "actief": actief, "fd_dekt": dekt},
          open("tmp-run/rb_dec02_stage3.json", "w"), indent=1, ensure_ascii=False)
