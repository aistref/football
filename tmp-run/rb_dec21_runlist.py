"""Stage 1+2 — Run B 21 dec 2026. MEETSTAND (§3). Fotmob ligt eruit (HTTP 403, 21e dag op rij),
dus de fixtures komen van The Odds API /events (0 credits); BetExplorer is de tweede bron.
Inzetvenster [08:00 NL 21 dec, 08:00 NL 22 dec).
"""
import sys, json, os, urllib.request, urllib.error
sys.path.insert(0, ".")
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from scripts import oddsapi

DAY = date(2026, 12, 21)
NL = ZoneInfo("Europe/Amsterdam")
START = datetime(2026, 12, 21, 8, 0, tzinfo=NL).astimezone(timezone.utc)
END = START + timedelta(days=1)
NU = datetime.now(timezone.utc)

RUNLIST = {
    "Czech First League (CZE)": 122, "Greek Super League (GRE)": 135,
    "Eliteserien (NOR)": 59, "Allsvenskan (SWE)": 67, "Croatian HNL (CRO)": 252,
    "Hungarian NB I (HUN)": 212, "Romanian SuperLiga (ROU)": 189,
    "Segunda División (ESP)": 140, "Serie B (ITA)": 86, "2. Bundesliga (GER)": 146,
    "Swiss Super League (SUI)": 69, "Austrian Bundesliga (AUT)": 38,
    "Keuken Kampioen Divisie (NED)": 111, "English League One (ENG)": 108,
    "English League Two (ENG)": 109, "MLS (USA)": 130, "Série A (BRA)": 268,
}
# Run B kent geen toernooien, dus cups.filter_runlist is niet van toepassing: de hele lijst doet mee.
mee = list(RUNLIST)

key = os.environ["ODDS_API_KEY"]
out, errs, credits = {}, {}, []
for naam in mee:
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
print("TOTAAL duels in het inzetvenster (via /events):", tot)
print("waarvan al afgetrapt op", NU.isoformat(), ":",
      sum(1 for v in out.values() for r in v if r["al_afgetrapt_bij_deze_run"]))
json.dump({"day": str(DAY), "mee": mee, "buiten": [], "per_comp": out,
           "errs": errs, "venster": [START.isoformat(), END.isoformat()], "nu": NU.isoformat()},
          open("tmp-run/rb_dec21_runlist.json", "w"), indent=1, ensure_ascii=False)
