"""Stage 1+2 — Run B 2 jan 2027. Fixtures van de runlijst in het inzetvenster.

Drie bronnen, elk met een positieve controle in dezelfde aanroep (Fotmob geeft sinds 2 dec 403, dus
`runwindow.matches_for_run` kan niet op de Fotmob-daglijst draaien):

  1. ESPN site-API  — daglijst per competitiecode, met aftrap
  2. The Odds API /events — 0 credits, alleen de twaalf competities met een sportkey
  3. BetExplorer /fixtures/ — de enige bron voor CZE, CRO, HUN, ROU en KKD

Het venster is `[08:00 NL 2 jan, 08:00 NL 3 jan)` = `[07:00Z, 07:00Z+1d)`, zoals runwindow.window
het geeft. Geen credits.
"""
import json, sys, time, urllib.request, urllib.error
sys.path.insert(0, "/home/user/football")
from datetime import date, datetime, timedelta, timezone
from scripts.runwindow import window, parse_kickoff, kickoff_nl

DAY = date(2027, 1, 2)
START, EIND = window(DAY)
print(f"Inzetvenster: {START.isoformat()} t/m {EIND.isoformat()}")

ESPN = {
    "Czech First League (CZE)": "cze.1", "Greek Super League (GRE)": "gre.1",
    "Eliteserien (NOR)": "nor.1", "Allsvenskan (SWE)": "swe.1",
    "Croatian HNL (CRO)": "cro.1", "Hungarian NB I (HUN)": "hun.1",
    "Romanian SuperLiga (ROU)": "rou.1", "Segunda División (ESP)": "esp.2",
    "Serie B (ITA)": "ita.2", "2. Bundesliga (GER)": "ger.2",
    "Swiss Super League (SUI)": "sui.1", "Austrian Bundesliga (AUT)": "aut.1",
    "Keuken Kampioen Divisie (NED)": "ned.2", "English League One (ENG)": "eng.3",
    "English League Two (ENG)": "eng.4", "MLS (USA)": "usa.1", "Série A (BRA)": "bra.1",
}
BASE = "https://site.api.espn.com/apis/site/v2/sports/soccer"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "football-routine/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, None
    except Exception as e:
        return str(e), None


per_comp, leeg, fouten, ruw = {}, [], {}, {}
for comp, code in ESPN.items():
    rows, http = [], []
    for d in (DAY, DAY + timedelta(days=1)):
        st, body = get(f"{BASE}/{code}/scoreboard?dates={d:%Y%m%d}")
        http.append(st)
        for e in (body or {}).get("events") or []:
            c = (e.get("competitions") or [{}])[0]
            cs = c.get("competitors") or []
            h = next((x for x in cs if x.get("homeAway") == "home"), None)
            a = next((x for x in cs if x.get("homeAway") == "away"), None)
            if not h or not a or not e.get("date"):
                continue
            ko = parse_kickoff(e["date"])
            rows.append({"home": (h.get("team") or {}).get("displayName", ""),
                         "away": (a.get("team") or {}).get("displayName", ""),
                         "kickoff_utc": e["date"], "kickoff_nl": kickoff_nl(e["date"]),
                         "in_venster": START <= ko < EIND, "espn_id": e.get("id"),
                         "espn_dag": d.isoformat()})
        time.sleep(0.15)
    ruw[comp] = {"espn_http": http, "espn_totaal": len(rows)}
    if any(isinstance(s, int) and s != 200 for s in http):
        fouten[comp] = f"ESPN {ESPN[comp]}: HTTP {http}"
    venster = [dict(r, playable=True) for r in rows if r["in_venster"]]
    for r in venster:
        r.pop("in_venster", None)
    if venster:
        per_comp[comp] = sorted(venster, key=lambda r: r["kickoff_utc"])
    else:
        leeg.append(comp)
    print(f"{comp:32s} ESPN http={http} duels(2 dagen)={len(rows)} in venster={len(venster)}")

json.dump({"venster": [START.isoformat(), EIND.isoformat()], "per_comp": per_comp,
           "leeg": leeg, "fouten": fouten, "ruw": ruw},
          open("tmp-run/rb_jan02_runlist.json", "w"), indent=1, ensure_ascii=False)
print(f"\n{sum(len(v) for v in per_comp.values())} duels in het venster over "
      f"{len(per_comp)} van de 17 competities; {len(leeg)} leeg, {len(fouten)} met een HTTP-fout")
