"""Stage 1+2 — Run A 22 dec 2026. MEETSTAND (§3). Fotmob ligt eruit (403 TURNSTILE_SILENT),
dus de fixtures komen van The Odds API /events (0 credits); BetExplorer is de tweede bron.
Inzetvenster [08:00 NL 22 dec, 08:00 NL 23 dec).
"""
import json, os, urllib.request, urllib.error
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from scripts import cups, oddsapi

DAY = date(2026, 12, 22)
NL = ZoneInfo("Europe/Amsterdam")
START = datetime(2026, 12, 22, 8, 0, tzinfo=NL).astimezone(timezone.utc)
END = START + timedelta(days=1)
NU = datetime.now(timezone.utc)

RUNLIST = {
    "Premier League (ENG)": 47, "Serie A (ITA)": 55, "La Liga (ESP)": 87,
    "Bundesliga (GER)": 54, "Ligue 1 (FRA)": 53, "Championship (ENG)": 48,
    "Eredivisie (NED)": 57, "Primeira Liga (POR)": 61, "Belgian Pro League (BEL)": 40,
    "Super Lig (TUR)": 71, "Scottish Premiership (SCO)": 64, "Danish Superliga (DEN)": 46,
    "Ekstraklasa (POL)": 196,
    "UEFA Champions League": 42, "UEFA Europa League": 73, "UEFA Conference League": 10216,
    "FA Cup (ENG)": 132, "League Cup (ENG)": 133, "Coppa Italia (ITA)": 141,
    "KNVB Beker (NED)": 235, "DFB Pokal (GER)": 209, "Copa del Rey (ESP)": 138,
}

mee, buiten = cups.filter_runlist(RUNLIST, DAY)
print("op de runlijst vandaag:", len(mee), "· buiten de runlijst:", len(buiten))
for b in buiten:
    print("  BUITEN DE RUNLIJST:", b, "—", cups.reason(b, DAY))

key = os.environ["ODDS_API_KEY"]
out, errs, credits = {}, {}, []
for naam in mee:
    sk = oddsapi.sport_key(naam)
    if not sk:
        errs[naam] = "geen sportkey"
        out[naam] = []
        print(f"{naam:30s}  GEEN SPORTKEY")
        continue
    url = f"{oddsapi.BASE}/sports/{sk}/events/?apiKey={key}&dateFormat=iso"
    try:
        with urllib.request.urlopen(urllib.request.Request(url), timeout=45) as r:
            hdr = dict(r.headers); body = json.loads(r.read())
    except urllib.error.HTTPError as e:
        errs[naam] = f"HTTP {e.code}"; out[naam] = []
        print(f"{naam:30s}  HTTP {e.code}")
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
    print(f"{naam:30s} {len(rows):3d}  (van {len(body)} komende events)")

print("\ncredits per /events-aanroep:", {n: c for n, c, _ in credits if c not in ('0', None)} or "alle 0")
print("laatste x-requests-remaining:", credits[-1][2] if credits else "n/a")
print("fouten:", errs or "geen")
tot = sum(len(v) for v in out.values())
print("TOTAAL duels in het inzetvenster:", tot)
print("waarvan al afgetrapt op", NU.isoformat(), ":",
      sum(1 for v in out.values() for r in v if r["al_afgetrapt_bij_deze_run"]))
json.dump({"day": str(DAY), "mee": list(mee), "buiten": list(buiten), "per_comp": out,
           "errs": errs, "venster": [START.isoformat(), END.isoformat()], "nu": NU.isoformat()},
          open("tmp-run/ra_dec22_runlist.json", "w"), indent=1, ensure_ascii=False)
