#!/usr/bin/env python3
"""Run A 31 dec 2026 — tweede bron op de NUL: The Odds API /events (0 credits) over de
hele Run A-runlijst, met de positieve controle op 1 jan erbij."""
import json, sys, time, urllib.request
sys.path.insert(0, "/home/user/football")
from datetime import date
from scripts import oddsapi
from scripts.runwindow import belongs_to_run, kickoff_nl

DAY = date(2026, 12, 31)
RUNA = [
    "Premier League (ENG)", "Serie A (ITA)", "La Liga (ESP)", "Bundesliga (GER)",
    "Ligue 1 (FRA)", "Championship (ENG)", "Eredivisie (NED)", "Primeira Liga (POR)",
    "Belgian Pro League (BEL)", "Süper Lig (TUR)", "Scottish Premiership (SCO)",
    "Danish Superliga (DEN)", "Ekstraklasa (POL)", "UEFA Champions League",
    "UEFA Europa League", "UEFA Conference League", "FA Cup (ENG)", "Coppa Italia (ITA)",
    "KNVB Beker (NED)", "DFB Pokal (GER)", "Copa del Rey (ESP)", "League Cup (ENG)",
]

res = {}
REST = {}
for naam in RUNA:
    key = oddsapi.sport_key(naam)
    if not key:
        res[naam] = {"status": "geen_sportkey"}
        print(f"  {naam:30s} GEEN SPORTKEY")
        continue
    try:
        url = f"{oddsapi.BASE}/sports/{key}/events/?apiKey={oddsapi._api_key()}&dateFormat=iso"
        req = urllib.request.Request(url, headers={"User-Agent": "football-routine/1.0"})
        with urllib.request.urlopen(req, timeout=40) as resp:
            evs = json.loads(resp.read().decode())
            REST["n"] = resp.headers.get("x-requests-remaining")
    except Exception as e:
        res[naam] = {"status": f"fout: {type(e).__name__}: {e}"}
        print(f"  {naam:30s} FOUT {type(e).__name__}: {e}")
        continue
    inw = [e for e in evs if belongs_to_run(e.get("commence_time"), DAY)]
    later = sorted(evs, key=lambda e: e.get("commence_time") or "")
    res[naam] = {
        "status": "ok", "events_totaal": len(evs), "in_venster": len(inw),
        "in_venster_detail": [{"home": e.get("home_team"), "away": e.get("away_team"),
                               "kickoff_nl": kickoff_nl(e.get("commence_time"))} for e in inw],
        "eerstvolgende": [{"home": e.get("home_team"), "away": e.get("away_team"),
                           "kickoff_nl": kickoff_nl(e.get("commence_time"))} for e in later[:3]],
    }
    eerst = later[0] if later else None
    extra = f"  eerstvolgende: {kickoff_nl(eerst.get('commence_time'))} {eerst.get('home_team')} - {eerst.get('away_team')}" if eerst else ""
    time.sleep(0.1)
    print(f"  {naam:30s} {len(evs):3d} events, {len(inw)} in het venster{extra}")

json.dump({"day": DAY.isoformat(), "per_comp": res}, open("/home/user/football/tmp-run/ra_dec31_events.json", "w"), indent=1, ensure_ascii=False)
tot = sum(v.get("in_venster", 0) for v in res.values())
print(f"\nCredits over: {REST.get('n')}   (de /events-route kost er 0)")
print(f"\nTOTAAL in het inzetvenster volgens The Odds API /events: {tot}")
