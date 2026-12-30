#!/usr/bin/env python3
"""Run B 30 dec 2026 — tweede fixturebron: The Odds API /events (0 credits)."""
import json, sys, time, urllib.request, urllib.error
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
sys.path.insert(0, "/home/user/football")
from scripts import oddsapi

DAY = date(2026, 12, 30)
NL = ZoneInfo("Europe/Amsterdam")
START = datetime(2026, 12, 30, 8, 0, tzinfo=NL).astimezone(timezone.utc)
END = START + timedelta(days=1)
key = oddsapi._api_key()

RUNB = ["Czech First League (CZE)", "Greek Super League (GRE)", "Eliteserien (NOR)",
        "Allsvenskan (SWE)", "Croatian HNL (CRO)", "Hungarian NB I (HUN)",
        "Romanian SuperLiga (ROU)", "Segunda División (ESP)", "Serie B (ITA)",
        "2. Bundesliga (GER)", "Swiss Super League (SUI)", "Austrian Bundesliga (AUT)",
        "Keuken Kampioen Divisie (NED)", "English League One (ENG)",
        "English League Two (ENG)", "MLS (USA)", "Série A (BRA)"]

out, errs, rest = {}, {}, None
for naam in RUNB:
    sk = oddsapi.sport_key(naam)
    if not sk:
        out[naam] = "geen_sportkey"
        print(f"  {naam:30s} GEEN SPORTKEY (BetExplorer is daar de enige bron)")
        continue
    url = f"{oddsapi.BASE}/sports/{sk}/events/?apiKey={key}&dateFormat=iso"
    try:
        with urllib.request.urlopen(urllib.request.Request(url), timeout=45) as r:
            hdr = dict(r.headers); body = json.loads(r.read())
        rest = hdr.get("x-requests-remaining", rest)
    except urllib.error.HTTPError as e:
        errs[naam] = f"HTTP {e.code}"; out[naam] = f"HTTP {e.code}"
        print(f"  {naam:30s} HTTP {e.code}")
        continue
    inw = []
    for ev in body:
        ko = datetime.fromisoformat(ev["commence_time"].replace("Z", "+00:00"))
        if START <= ko < END:
            inw.append({"home": ev["home_team"], "away": ev["away_team"],
                        "kickoff_nl": ko.astimezone(NL).strftime("%Y-%m-%d %H:%M")})
    eerste = min((ev["commence_time"] for ev in body), default=None)
    out[naam] = {"totaal": len(body), "in_venster": len(inw), "eerstvolgende": eerste, "duels": inw}
    print(f"  {naam:30s} {len(body):3d} events, {len(inw)} in het venster"
          + (f"   eerstvolgende {eerste}" if eerste else "   (geen enkel toekomstig duel)"))
    time.sleep(0.2)

print(f"\nCredits over: {rest}   (de /events-route kost er 0)")
print(f"FOUTEN: {errs}")
json.dump({"events": out, "errs": errs, "rest": rest},
          open("/home/user/football/tmp-run/rb_dec30_events.json", "w"), indent=1, ensure_ascii=False)
