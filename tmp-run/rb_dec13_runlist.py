"""Stage 1+2 — Run B 13 dec 2026. MEETSTAND (§3). Fotmob ligt eruit (HTTP 401, vandaag opnieuw
gemeten via api_check/idcheck en shadow.py open), dus de fixtures komen van The Odds API /events
(0 credits) met BetExplorer als tweede bron. Inzetvenster [08:00 NL 13 dec, 08:00 NL 14 dec)
conform runwindow — dat venster is precies de regel die MLS en Série A nodig hebben (§run-b.md).
"""
import json, os, urllib.request, urllib.error
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from scripts import oddsapi

DAY = date(2026, 12, 13)
NL = ZoneInfo("Europe/Amsterdam")
START = datetime(2026, 12, 13, 8, 0, tzinfo=NL).astimezone(timezone.utc)
END = START + timedelta(days=1)

RUNLIST = ["Czech First League (CZE)", "Greek Super League (GRE)", "Eliteserien (NOR)",
           "Allsvenskan (SWE)", "Croatian HNL (CRO)", "Hungarian NB I (HUN)",
           "Romanian SuperLiga (ROU)", "Segunda División (ESP)", "Serie B (ITA)",
           "2. Bundesliga (GER)", "Swiss Super League (SUI)", "Austrian Bundesliga (AUT)",
           "Keuken Kampioen Divisie (NED)", "English League One (ENG)",
           "English League Two (ENG)", "MLS (USA)", "Série A (BRA)"]

key = os.environ["ODDS_API_KEY"]
out, errs, credits, rem = {}, {}, [], None
for naam in RUNLIST:
    sk = oddsapi.sport_key(naam)
    if not sk:
        errs[naam] = "geen sportkey"
        out[naam] = []
        print(f"{naam:34s}  GEEN SPORTKEY — BetExplorer is de enige bron")
        continue
    url = f"{oddsapi.BASE}/sports/{sk}/events/?apiKey={key}&dateFormat=iso"
    try:
        with urllib.request.urlopen(urllib.request.Request(url), timeout=45) as r:
            hdr = dict(r.headers); body = json.loads(r.read())
    except urllib.error.HTTPError as e:
        errs[naam] = f"HTTP {e.code}"; out[naam] = []
        print(f"{naam:34s}  HTTP {e.code}")
        continue
    credits.append((naam, hdr.get("x-requests-last"), hdr.get("x-requests-remaining")))
    rem = hdr.get("x-requests-remaining")
    rows = []
    for ev in body:
        ko = datetime.fromisoformat(ev["commence_time"].replace("Z", "+00:00"))
        if START <= ko < END:
            rows.append({"event_id": ev["id"], "home": ev["home_team"], "away": ev["away_team"],
                         "kickoff_utc": ko.isoformat().replace("+00:00", "Z"),
                         "kickoff_nl": ko.astimezone(NL).strftime("%Y-%m-%d %H:%M"),
                         "sport_key": sk, "playable": True, "fixture_source": "oddsapi_events"})
    rows.sort(key=lambda r: r["kickoff_utc"])
    out[naam] = rows
    print(f"{naam:34s} {len(rows):3d} in het venster  (van {len(body)} komende events)")

print("\ncredits per /events-aanroep:", {n: c for n, c, _ in credits if c not in ('0', None)} or "alle 0")
print("x-requests-remaining:", rem)
print("fouten:", errs or "geen")
print("TOTAAL duels in het inzetvenster:", sum(len(v) for v in out.values()))
json.dump({"day": str(DAY), "runlist": RUNLIST, "per_comp": out, "errs": errs,
           "venster": [START.isoformat(), END.isoformat()]},
          open("tmp-run/rb_dec13_runlist.json", "w"), indent=1, ensure_ascii=False)
