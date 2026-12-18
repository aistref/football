"""Stage 1+2 — Run B 18 dec 2026. MEETSTAND (§3). Fotmob geeft 403, dus de fixtures
komen van The Odds API /events (0 credits); BetExplorer is de tweede bron.
Inzetvenster [08:00 NL 18 dec, 08:00 NL 19 dec).
"""
import json, os, urllib.request, urllib.error
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from scripts import oddsapi

DAY = date(2026, 12, 18)
NL = ZoneInfo("Europe/Amsterdam")
START = datetime(2026, 12, 18, 8, 0, tzinfo=NL).astimezone(timezone.utc)
END = START + timedelta(days=1)
NU = datetime.now(timezone.utc)

RUNLIST = [
    "Czech First League (CZE)", "Greek Super League (GRE)", "Eliteserien (NOR)",
    "Allsvenskan (SWE)", "Croatian HNL (CRO)", "Hungarian NB I (HUN)",
    "Romanian SuperLiga (ROU)", "Segunda División (ESP)", "Serie B (ITA)",
    "2. Bundesliga (GER)", "Swiss Super League (SUI)", "Austrian Bundesliga (AUT)",
    "Keuken Kampioen Divisie (NED)", "English League One (ENG)",
    "English League Two (ENG)", "MLS (USA)", "Série A (BRA)",
]

key = os.environ["ODDS_API_KEY"]
out, errs, credits = {}, {}, []
for naam in RUNLIST:
    sk = oddsapi.sport_key(naam)
    if not sk:
        errs[naam] = "geen sportkey"
        out[naam] = []
        print(f"{naam:32s}  GEEN SPORTKEY")
        continue
    url = f"{oddsapi.BASE}/sports/{sk}/events/?apiKey={key}&dateFormat=iso"
    try:
        with urllib.request.urlopen(urllib.request.Request(url), timeout=45) as r:
            hdr = dict(r.headers); body = json.loads(r.read())
    except urllib.error.HTTPError as e:
        errs[naam] = f"HTTP {e.code}"; out[naam] = []
        print(f"{naam:32s}  HTTP {e.code}")
        continue
    credits.append((naam, hdr.get("x-requests-last"), hdr.get("x-requests-remaining")))
    rows = []
    for ev in body:
        ko = datetime.fromisoformat(ev["commence_time"].replace("Z", "+00:00"))
        if START <= ko < END:
            rows.append({"event_id": ev["id"], "home": ev["home_team"], "away": ev["away_team"],
                         "kickoff_utc": ko.isoformat().replace("+00:00", "Z"),
                         "kickoff_nl": ko.astimezone(NL).strftime("%Y-%m-%d %H:%M"),
                         "sport_key": sk, "playable": True,
                         "al_afgetrapt_bij_deze_run": ko <= NU,
                         "fixture_source": "oddsapi_events"})
    rows.sort(key=lambda r: r["kickoff_utc"])
    out[naam] = rows
    print(f"{naam:32s} {len(rows):3d}  (van {len(body)} komende events)")

print("\ncredits per /events-aanroep:", {n: c for n, c, _ in credits if c not in ('0', None)} or "alle 0")
print("laatste x-requests-remaining:", credits[-1][2] if credits else "n/a")
print("fouten:", errs or "geen")
tot = sum(len(v) for v in out.values())
print("TOTAAL duels in het inzetvenster:", tot)
print("waarvan al afgetrapt op", NU.isoformat(), ":",
      sum(1 for v in out.values() for r in v if r["al_afgetrapt_bij_deze_run"]))
json.dump({"day": str(DAY), "per_comp": out, "errs": errs,
           "venster": [START.isoformat(), END.isoformat()], "nu": NU.isoformat()},
          open("tmp-run/rb_dec18_runlist.json", "w"), indent=1, ensure_ascii=False)
