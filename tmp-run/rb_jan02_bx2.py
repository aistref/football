"""Derde fixturebron, ruwe controle — BetExplorer /fixtures/ voor de vijf competities zonder
sportkey. Run B 2 jan 2027.

`betexplorer.fetch_league_fixtures` gaf voor CZE, CRO en HUN NUL rijen terwijl de pagina leeft.
Dat is geen storing maar het gevolg van wat die functie teruggeeft: een rij met 1X2-ODDS. Deze
drie hervatten pas eind januari en de boeken hebben er nog geen prijzen voor gezet. De
DATUMCELLEN staan er wel, en die zijn het antwoord op de enige vraag van Stage 1 — speelt er
vandaag iets? Daarom leest dit script de datumcellen rechtstreeks: een nul uit een parser die
op odds filtert is geen meting, een nul uit de kalender wel. 0 credits.
"""
import json, re, sys, urllib.request
sys.path.insert(0, "/home/user/football")
from datetime import date, datetime
from scripts import betexplorer as bx

DAY = date(2027, 1, 2)
HDRS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/124 Safari/537.36"}
VIJF = ["Czech First League (CZE)", "Croatian HNL (CRO)", "Hungarian NB I (HUN)",
        "Romanian SuperLiga (ROU)", "Keuken Kampioen Divisie (NED)"]
DM = re.compile(r"^(\d{2})\.(\d{2})\.\s+(\d{2}):(\d{2})$")

out = {}
for comp in VIJF:
    u = bx.KNOWN_LEAGUE_URLS[comp].rstrip("/") + "/fixtures/"
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=HDRS), timeout=40) as r:
            body, st = r.read().decode("utf-8", "replace"), r.status
    except Exception as e:
        out[comp] = {"fout": f"{type(e).__name__}: {e}"}
        print(f"  {comp:32s} FOUT {type(e).__name__}: {e}")
        continue
    cellen = [c for c in bx._WHEN_RE.findall(body) if DM.match(c.strip())]
    data = []
    for c in cellen:
        d, m, hh, mm = DM.match(c.strip()).groups()
        # De fixturepagina toont alleen TOEKOMSTIGE duels, dus een maand < de rundag is volgend jaar.
        jaar = DAY.year + (1 if int(m) < DAY.month else 0)
        data.append(datetime(jaar, int(m), int(d), int(hh), int(mm)))
    vandaag = [x for x in data if x.date() == DAY]
    eerste = min(data) if data else None
    out[comp] = {"http": st, "bytes": len(body), "datumcellen": len(cellen),
                 "op_de_rundag": len(vandaag),
                 "eerstvolgende": eerste.isoformat(sep=" ") if eerste else None}
    print(f"  {comp:32s} HTTP {st} {len(cellen):3d} gedateerde cellen, "
          f"{len(vandaag)} op 2 jan, eerstvolgende {eerste}")

json.dump(out, open("/home/user/football/tmp-run/rb_jan02_bx2.json", "w"), indent=1, ensure_ascii=False)
print(f"\n{sum(v.get('op_de_rundag', 0) for v in out.values())} duel(s) op de rundag over de vijf; "
      f"{sum(v.get('datumcellen', 0) for v in out.values())} gedateerde cellen in totaal")
