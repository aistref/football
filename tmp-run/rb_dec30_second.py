#!/usr/bin/env python3
"""Run B 30 dec 2026 — tweede bron: The Odds API /events (0 credits) + BetExplorer."""
import json, sys, time
sys.path.insert(0, "/home/user/football")
from datetime import date
from scripts import oddsapi, betexplorer
from scripts.runwindow import belongs_to_run, kickoff_nl

DAY = date(2026, 12, 30)
SPORT = {k: v for k, v in oddsapi.SPORT_KEYS.items()}
RUNB = ["Czech First League (CZE)", "Greek Super League (GRE)", "Eliteserien (NOR)",
        "Allsvenskan (SWE)", "Croatian HNL (CRO)", "Hungarian NB I (HUN)",
        "Romanian SuperLiga (ROU)", "Segunda División (ESP)", "Serie B (ITA)",
        "2. Bundesliga (GER)", "Swiss Super League (SUI)", "Austrian Bundesliga (AUT)",
        "Keuken Kampioen Divisie (NED)", "English League One (ENG)",
        "English League Two (ENG)", "MLS (USA)", "Série A (BRA)"]

out = {"events": {}, "betexplorer": {}}
print("=== The Odds API /events (0 credits) ===")
for naam in RUNB:
    key = SPORT.get(naam)
    if not key:
        print(f"  {naam:30s} GEEN SPORTKEY")
        out["events"][naam] = "geen_sportkey"
        continue
    try:
        evs = oddsapi.fetch_events(key)
        inw = [e for e in evs if belongs_to_run(e.get("commence_time"), DAY)]
        out["events"][naam] = {"totaal": len(evs), "in_venster": len(inw),
                               "eerste": sorted(e.get("commence_time") for e in evs)[:2]}
        print(f"  {naam:30s} {len(evs):3d} events, {len(inw)} in het venster"
              + (f"  (eerstvolgende {sorted(e.get('commence_time') for e in evs)[0]})" if evs else ""))
    except Exception as e:
        out["events"][naam] = f"FOUT: {e}"
        print(f"  {naam:30s} FOUT {e}")
    time.sleep(0.2)

print("\n=== BetExplorer fixtures (gratis) — de twee die ESPN niet kent, plus drie controles ===")
URLS = {
    "Croatian HNL (CRO)": "https://www.betexplorer.com/football/croatia/hnl/fixtures/",
    "Hungarian NB I (HUN)": "https://www.betexplorer.com/football/hungary/nb-i/fixtures/",
    "English League One (ENG)": "https://www.betexplorer.com/football/england/league-one/fixtures/",
    "Serie B (ITA)": "https://www.betexplorer.com/football/italy/serie-b/fixtures/",
    "2. Bundesliga (GER)": "https://www.betexplorer.com/football/germany/2-bundesliga/fixtures/",
}
for naam, url in URLS.items():
    try:
        rows = betexplorer.fetch_league_fixtures(url)
        out["betexplorer"][naam] = {"rijen": len(rows),
                                    "eerste": [getattr(r, "kickoff", None) or str(r)[:60] for r in rows[:3]]}
        print(f"  {naam:30s} {len(rows):3d} fixturerijen")
        for r in rows[:3]:
            print(f"      {getattr(r,'kickoff',None)}  {getattr(r,'home','?')} - {getattr(r,'away','?')}")
    except Exception as e:
        out["betexplorer"][naam] = f"FOUT: {e}"
        print(f"  {naam:30s} FOUT {e}")
    time.sleep(0.4)

json.dump(out, open("/home/user/football/tmp-run/rb_dec30_second.json", "w"), indent=1, ensure_ascii=False)
