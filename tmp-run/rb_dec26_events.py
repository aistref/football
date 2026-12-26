#!/usr/bin/env python3
"""Run B 26 dec 2026 — tweede daglijst: The Odds API /events (0 credits)."""
import json, os, sys, time, urllib.request, urllib.parse
from datetime import date

sys.path.insert(0, "/home/user/football")
from scripts.oddsapi import SPORT_KEYS
from scripts.runwindow import belongs_to_run, kickoff_nl

SCRATCH = "/tmp/claude-0/-home-user-football/6148e34b-3981-5727-a2c7-e8e12c3d7b0b/scratchpad"
KEY = os.environ.get("ODDS_API_KEY") or os.environ.get("THE_ODDS_API_KEY")
DAY = date(2026, 12, 26)

RUNB = ["Czech First League (CZE)","Greek Super League (GRE)","Eliteserien (NOR)",
        "Allsvenskan (SWE)","Croatian HNL (CRO)","Hungarian NB I (HUN)",
        "Romanian SuperLiga (ROU)","Segunda División (ESP)","Serie B (ITA)",
        "2. Bundesliga (GER)","Swiss Super League (SUI)","Austrian Bundesliga (AUT)",
        "Keuken Kampioen Divisie (NED)","English League One (ENG)","English League Two (ENG)",
        "MLS (USA)","Série A (BRA)"]

out, fouten = {}, {}
for comp in RUNB:
    key = SPORT_KEYS.get(comp)
    if not key:
        out[comp] = {"sportkey": None, "events": None}
        continue
    url = f"https://api.the-odds-api.com/v4/sports/{key}/events?apiKey={KEY}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url), timeout=40) as r:
            body = json.loads(r.read().decode())
    except Exception as e:
        fouten[comp] = f"{key}: {e}"
        out[comp] = {"sportkey": key, "events": None, "fout": str(e)}
        time.sleep(0.2); continue
    rows = [{"id": e["id"], "home": e["home_team"], "away": e["away_team"],
             "kickoff_utc": e["commence_time"]} for e in body]
    inwin = [r for r in rows if belongs_to_run(r["kickoff_utc"], DAY)]
    for r in inwin:
        r["kickoff_nl"] = kickoff_nl(r["kickoff_utc"])
    out[comp] = {"sportkey": key, "komend": len(rows), "in_venster": len(inwin), "events": inwin}
    time.sleep(0.2)

tot = sum(v.get("in_venster") or 0 for v in out.values())
print(f"The Odds API /events — {tot} duels in het inzetvenster\n")
for comp, v in out.items():
    if v["sportkey"] is None:
        print(f"  {comp:32s} GEEN SPORTKEY")
    elif v.get("events") is None:
        print(f"  {comp:32s} FOUT: {v.get('fout')}")
    else:
        print(f"  {comp:32s} {v['komend']:3d} komend, {v['in_venster']:3d} in venster")
        for r in v["events"]:
            print(f"        {r['kickoff_nl']}  {r['home']} - {r['away']}")
json.dump(out, open(f"{SCRATCH}/rb_events.json", "w"), ensure_ascii=False, indent=1)
