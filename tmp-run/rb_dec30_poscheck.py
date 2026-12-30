#!/usr/bin/env python3
"""Run B 30 dec 2026 — positieve controle dat de NUL gemeten is en geen bronstoring."""
import json, sys, time, urllib.request
from datetime import date
sys.path.insert(0, "/home/user/football")
from scripts.runwindow import belongs_to_run, kickoff_nl

BASE = "https://site.api.espn.com/apis/site/v2/sports/soccer"
DAY, NEXT = date(2026, 12, 30), date(2026, 12, 31)

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "football-routine/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return json.loads(r.read().decode()), None
    except Exception as e:
        return None, str(e)

def count(code, day):
    body, err = get(f"{BASE}/{code}/scoreboard?dates={day:%Y%m%d}")
    if err:
        return None, err
    return len(body.get("events") or []), None

out = {}
# 1. POSITIEVE CONTROLE: codes waarvan we WETEN dat er vandaag gespeeld wordt (Run A vond ze)
print("=== 1. Positieve controle — ESPN antwoordt wel degelijk met duels ===")
for naam, code in [("Premier League", "eng.1"), ("Scottish Premiership", "sco.1"),
                   ("Primeira Liga", "por.1")]:
    n, err = count(code, DAY)
    print(f"  {naam:24s} {code:8s} 30 dec: {n if n is not None else 'FOUT ' + str(err)} events")
    out[f"pos_{code}"] = n
    time.sleep(0.15)

# 2. De 15 Run B-codes: hoeveel events staan er op de HELE maand, zodat 0 vandaag te plaatsen is
print("\n=== 2. Run B-codes: events op 30 dec, 31 dec en de laatste/eerstvolgende speeldag ===")
RUNB = {"Czech First League (CZE)": "cze.1", "Greek Super League (GRE)": "gre.1",
        "Eliteserien (NOR)": "nor.1", "Allsvenskan (SWE)": "swe.1",
        "Romanian SuperLiga (ROU)": "rou.1", "Segunda División (ESP)": "esp.2",
        "Serie B (ITA)": "ita.2", "2. Bundesliga (GER)": "ger.2",
        "Swiss Super League (SUI)": "sui.1", "Austrian Bundesliga (AUT)": "aut.1",
        "Keuken Kampioen Divisie (NED)": "ned.2", "English League One (ENG)": "eng.3",
        "English League Two (ENG)": "eng.4", "MLS (USA)": "usa.1", "Série A (BRA)": "bra.1"}
for naam, code in RUNB.items():
    n30, e30 = count(code, DAY); time.sleep(0.12)
    n31, e31 = count(code, NEXT); time.sleep(0.12)
    n29, e29 = count(code, date(2026, 12, 29)); time.sleep(0.12)
    n01, e01 = count(code, date(2027, 1, 1)); time.sleep(0.12)
    n02, e02 = count(code, date(2027, 1, 2)); time.sleep(0.12)
    n03, e03 = count(code, date(2027, 1, 3)); time.sleep(0.12)
    out[code] = {"29dec": n29, "30dec": n30, "31dec": n31, "1jan": n01, "2jan": n02, "3jan": n03}
    print(f"  {naam:30s} {code:7s} 29dec={n29} 30dec={n30} 31dec={n31} | 1jan={n01} 2jan={n02} 3jan={n03}")

json.dump(out, open("/home/user/football/tmp-run/rb_dec30_poscheck.json", "w"), indent=1)
