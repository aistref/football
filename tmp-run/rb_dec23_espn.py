"""Derde fixturebron — ESPN site-API, daglijst 23 en 24 dec, gefilterd op het inzetvenster
[08:00 NL 23 dec, 08:00 NL 24 dec). 16 van de 17 Run B-competities hebben een ESPN-code;
Hungarian NB I heeft er geen (`espn.COMPETITIES` kent geen hun.1 — raad geen codes, par. 3).
"""
import json
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from scripts import espn

NL = ZoneInfo("Europe/Amsterdam")
START = datetime(2026, 12, 23, 8, 0, tzinfo=NL).astimezone(timezone.utc)
END = START + timedelta(days=1)

CODE = {"Czech First League (CZE)": "cze.1", "Greek Super League (GRE)": "gre.1",
        "Eliteserien (NOR)": "nor.1", "Allsvenskan (SWE)": "swe.1",
        "Croatian HNL (CRO)": "cro.1", "Hungarian NB I (HUN)": None,
        "Romanian SuperLiga (ROU)": "rou.1", "Segunda Divisi\u00f3n (ESP)": "esp.2",
        "Serie B (ITA)": "ita.2", "2. Bundesliga (GER)": "ger.2",
        "Swiss Super League (SUI)": "sui.1", "Austrian Bundesliga (AUT)": "aut.1",
        "Keuken Kampioen Divisie (NED)": "ned.2", "English League One (ENG)": "eng.3",
        "English League Two (ENG)": "eng.4", "MLS (USA)": "usa.1", "S\u00e9rie A (BRA)": "bra.1"}

found = {}
for d in (date(2026, 12, 23), date(2026, 12, 24)):
    fx = espn.fetch_fixtures(d)
    for lg in fx.get("leagues", []):
        for m in lg.get("matches", []):
            found.setdefault(lg.get("id") or lg.get("name"), []).append((d, m))

print("competities met duels in de twee ESPN-daglijsten:")
for k, v in sorted(found.items()):
    print(f"  {k:28s} {len(v)}")

print("\nper Run B-competitie, duels in het inzetvenster:")
tot = 0
for naam, code in CODE.items():
    if code is None:
        print(f"{naam:32s} GEEN ESPN-CODE (hun.1 bestaat niet in espn.COMPETITIES)"); continue
    rows = []
    for d, m in found.get(code, []):
        ko = m.get("status", {}).get("utcTime") or m.get("utcTime")
        if ko:
            t = datetime.fromisoformat(str(ko).replace("Z", "+00:00"))
            if START <= t < END:
                rows.append((m["home"]["name"], m["away"]["name"], t.astimezone(NL).strftime("%H:%M")))
    tot += len(rows)
    print(f"{naam:32s} {len(rows):3d}" + (f"  {rows}" if rows else ""))
print("\nTOTAAL in het venster volgens ESPN:", tot)
