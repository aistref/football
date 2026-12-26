#!/usr/bin/env python3
"""Run B 26 dec 2026 — derde daglijst: BetExplorer-fixturepagina per competitie."""
import json, sys, time
from datetime import date

sys.path.insert(0, "/home/user/football")
from scripts.betexplorer import KNOWN_LEAGUE_URLS, fetch_league_fixtures

SCRATCH = "/tmp/claude-0/-home-user-football/6148e34b-3981-5727-a2c7-e8e12c3d7b0b/scratchpad"
DAY = date(2026, 12, 26)
RUNB = ["Czech First League (CZE)","Greek Super League (GRE)","Eliteserien (NOR)",
        "Allsvenskan (SWE)","Croatian HNL (CRO)","Hungarian NB I (HUN)",
        "Romanian SuperLiga (ROU)","Segunda División (ESP)","Serie B (ITA)",
        "2. Bundesliga (GER)","Swiss Super League (SUI)","Austrian Bundesliga (AUT)",
        "Keuken Kampioen Divisie (NED)","English League One (ENG)","English League Two (ENG)",
        "MLS (USA)","Série A (BRA)"]

out = {}
for comp in RUNB:
    url = KNOWN_LEAGUE_URLS.get(comp)
    if not url:
        out[comp] = {"url": None, "fout": "geen slug in KNOWN_LEAGUE_URLS"}
        print(f"  {comp:32s} GEEN SLUG"); continue
    try:
        rows = fetch_league_fixtures(url)
    except Exception as e:
        out[comp] = {"url": url, "fout": str(e)}
        print(f"  {comp:32s} FOUT {e}"); continue
    ser = []
    for m in rows:
        ser.append({k: (v if isinstance(v, (str, int, float, type(None), dict, list)) else str(v))
                    for k, v in (m if isinstance(m, dict) else m.__dict__).items()})
    out[comp] = {"url": url, "rijen": len(ser), "fixtures": ser}
    print(f"  {comp:32s} {len(ser):3d} rijen")
    time.sleep(0.3)

json.dump(out, open(f"{SCRATCH}/rb_bx.json", "w"), ensure_ascii=False, indent=1, default=str)
