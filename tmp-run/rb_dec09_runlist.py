"""Stage 1+2 — Run B 9 dec 2026. MEETSTAND (§3). Fotmob geeft HTTP 401 (vandaag opnieuw gemeten
op twee paden), dus de fixtures komen van The Odds API /events (0 credits) en worden door
BetExplorer bevestigd. Inzetvenster [08:00 NL 9 dec, 08:00 NL 10 dec) conform runwindow.
De Run B-runlijst kent geen toernooien, dus cups.filter_runlist is hier niet van toepassing.
"""
import json, os, urllib.request, urllib.error
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from scripts import oddsapi

DAY = date(2026, 12, 9)
NL = ZoneInfo("Europe/Amsterdam")
START = datetime(2026, 12, 9, 8, 0, tzinfo=NL).astimezone(timezone.utc)
END = START + timedelta(days=1)

RUNLIST = {
    "Czech First League (CZE)": 122, "Greek Super League (GRE)": 135,
    "Eliteserien (NOR)": 59, "Allsvenskan (SWE)": 67, "Croatian HNL (CRO)": 252,
    "Hungarian NB I (HUN)": 212, "Romanian SuperLiga (ROU)": 189,
    "Segunda División (ESP)": 140, "Serie B (ITA)": 86, "2. Bundesliga (GER)": 146,
    "Swiss Super League (SUI)": 69, "Austrian Bundesliga (AUT)": 38,
    "Keuken Kampioen Divisie (NED)": 111, "English League One (ENG)": 108,
    "English League Two (ENG)": 109, "MLS (USA)": 130, "Série A (BRA)": 268,
}
mee = list(RUNLIST)
print("venster UTC:", START.isoformat(), "->", END.isoformat())
print("op de runlijst vandaag:", len(mee), "competities · geen toernooien in Run B")

# controle van de fotmob_id's tegen coverage.json (idcheck kan het niet onder een 401)
cov = json.load(open("data/coverage.json"))
def find_id(naam):
    def walk(o):
        if isinstance(o, dict):
            if o.get("fotmob_id") and (o.get("competition") == naam or o.get("name") == naam):
                return o["fotmob_id"]
            for v in o.values():
                r = walk(v)
                if r: return r
        elif isinstance(o, list):
            for v in o:
                r = walk(v)
                if r: return r
    return walk(cov)
idcheck = {}
for naam, i in RUNLIST.items():
    got = find_id(naam)
    idcheck[naam] = {"runlijst": i, "coverage": got, "gelijk": got == i or got is None}
print("id-controle tegen coverage.json:",
      sum(1 for v in idcheck.values() if v["gelijk"]), "van", len(idcheck), "gelijk/onbekend")
for naam, v in idcheck.items():
    if not v["gelijk"]:
        print("   AFWIJKING", naam, v)

key = os.environ["ODDS_API_KEY"]
out, errs, credits = {}, {}, []
for naam in mee:
    sk = oddsapi.sport_key(naam)
    if not sk:
        errs[naam] = "geen sportkey"; out[naam] = []
        print(f"{naam:32s} GEEN SPORTKEY"); continue
    url = f"{oddsapi.BASE}/sports/{sk}/events/?apiKey={key}&dateFormat=iso"
    try:
        with urllib.request.urlopen(urllib.request.Request(url), timeout=45) as r:
            hdr = dict(r.headers); body = json.loads(r.read())
    except urllib.error.HTTPError as e:
        errs[naam] = f"HTTP {e.code}"; out[naam] = []
        print(f"{naam:32s} HTTP {e.code}"); continue
    credits.append((naam, hdr.get("x-requests-last"), hdr.get("x-requests-remaining")))
    rows, komend = [], []
    for ev in body:
        ko = datetime.fromisoformat(ev["commence_time"].replace("Z", "+00:00"))
        komend.append(ko)
        if START <= ko < END:
            rows.append({"event_id": ev["id"], "home": ev["home_team"], "away": ev["away_team"],
                         "kickoff_utc": ko.isoformat().replace("+00:00", "Z"),
                         "kickoff_nl": ko.astimezone(NL).strftime("%Y-%m-%d %H:%M"),
                         "sport_key": sk, "playable": True, "fixture_source": "oddsapi_events"})
    rows.sort(key=lambda r: r["kickoff_utc"])
    out[naam] = rows
    nxt = min(komend).astimezone(NL).strftime("%Y-%m-%d %H:%M") if komend else "—"
    print(f"{naam:32s} {len(rows):3d} in venster  (van {len(body)} komende events, eerste {nxt})")

print("\ncredits per /events-aanroep:", {n: c for n, c, _ in credits if c not in ('0', None)} or "alle 0")
print("laatste x-requests-remaining:", credits[-1][2] if credits else "n/a")
print("fouten:", errs or "geen")
print("TOTAAL duels in het inzetvenster:", sum(len(v) for v in out.values()))
json.dump({"day": str(DAY), "mee": mee, "buiten": [], "per_comp": out, "fotmob_ids": RUNLIST,
           "idcheck_coverage": idcheck,
           "errs": errs, "venster": [START.isoformat(), END.isoformat()]},
          open("tmp-run/rb_dec09_runlist.json", "w"), indent=1, ensure_ascii=False)
