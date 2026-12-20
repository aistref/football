"""Run B-runlijst voor vandaag, via The Odds API /events (0 credits).
Alleen om te zien WAAR er vandaag gespeeld wordt; de prijzen komen pas daarna.
Zelfde inzetvenster als Run A: [08:00 NL 20 dec, 08:00 NL 21 dec).
"""
import json, os, urllib.request, urllib.error
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from scripts import oddsapi

DAY = date(2026, 12, 20)
NL = ZoneInfo("Europe/Amsterdam")
START = datetime(2026, 12, 20, 8, 0, tzinfo=NL).astimezone(timezone.utc)
END = START + timedelta(days=1)

RUNLIST_B = [
    "Czech First League (CZE)", "Greek Super League (GRE)", "Eliteserien (NOR)",
    "Allsvenskan (SWE)", "Croatian HNL (CRO)", "Hungarian NB I (HUN)",
    "Romanian SuperLiga (ROU)", "Segunda División (ESP)", "Serie B (ITA)",
    "2. Bundesliga (GER)", "Swiss Super League (SUI)", "Austrian Bundesliga (AUT)",
    "Keuken Kampioen Divisie (NED)", "English League One (ENG)", "English League Two (ENG)",
    "MLS (USA)", "Série A (BRA)",
]

key = os.environ["ODDS_API_KEY"]
out, errs = {}, {}
for naam in RUNLIST_B:
    sk = oddsapi.sport_key(naam)
    if not sk:
        errs[naam] = "geen sportkey"; out[naam] = []
        print(f"{naam:32s} GEEN SPORTKEY"); continue
    url = f"{oddsapi.BASE}/sports/{sk}/events/?apiKey={key}&dateFormat=iso"
    try:
        with urllib.request.urlopen(urllib.request.Request(url), timeout=45) as r:
            body = json.loads(r.read())
    except urllib.error.HTTPError as e:
        errs[naam] = f"HTTP {e.code}"; out[naam] = []
        print(f"{naam:32s} HTTP {e.code}"); continue
    rows = []
    for ev in body:
        ko = datetime.fromisoformat(ev["commence_time"].replace("Z", "+00:00"))
        if START <= ko < END:
            rows.append({"event_id": ev["id"], "home": ev["home_team"], "away": ev["away_team"],
                         "kickoff_utc": ko.isoformat().replace("+00:00", "Z"),
                         "kickoff_nl": ko.astimezone(NL).strftime("%Y-%m-%d %H:%M"),
                         "sport_key": sk})
    rows.sort(key=lambda r: r["kickoff_utc"])
    out[naam] = rows
    print(f"{naam:32s} {len(rows):3d}  (van {len(body)} komende events)")

json.dump({"per_comp": out, "errs": errs}, open("tmp-run/fb_dec20_runlist_b.json", "w"),
          indent=1, ensure_ascii=False)
print("\nTOTAAL Run B-duels in het venster:", sum(len(v) for v in out.values()))
print("fouten:", errs or "geen")
