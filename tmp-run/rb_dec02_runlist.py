"""Stage 1+2 — Run B 2 dec 2026. FOTMOB LIGT ERUIT (HTTP 401, x-mas-rejected: missing),
dus de fixtures komen van The Odds API /events (0 credits) voor de twaalf competities met
een sportkey, en van BetExplorer /fixtures/ voor de vijf zonder.
Inzetvenster [08:00 NL 2 dec, 08:00 NL 3 dec) conform runwindow.
"""
import json, os, urllib.request, urllib.error
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from scripts import oddsapi, betexplorer

DAY = date(2026, 12, 2)
NL = ZoneInfo("Europe/Amsterdam")
START = datetime(2026, 12, 2, 8, 0, tzinfo=NL).astimezone(timezone.utc)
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

key = os.environ["ODDS_API_KEY"]
out, errs, credits, bron = {}, {}, [], {}

for naam in RUNLIST:
    sk = oddsapi.sport_key(naam)
    if sk:
        url = f"{oddsapi.BASE}/sports/{sk}/events/?apiKey={key}&dateFormat=iso"
        try:
            with urllib.request.urlopen(urllib.request.Request(url), timeout=45) as r:
                hdr = dict(r.headers); body = json.loads(r.read())
        except urllib.error.HTTPError as e:
            errs[naam] = f"The Odds API HTTP {e.code}"; out[naam] = []; bron[naam] = "odds_api (fout)"
            continue
        credits.append((naam, hdr.get("x-requests-last"), hdr.get("x-requests-remaining")))
        rows = []
        for ev in body:
            ko = datetime.fromisoformat(ev["commence_time"].replace("Z", "+00:00"))
            if START <= ko < END:
                rows.append({"event_id": ev["id"], "home": ev["home_team"], "away": ev["away_team"],
                             "kickoff_utc": ko.isoformat().replace("+00:00", "Z"),
                             "kickoff_nl": ko.astimezone(NL).strftime("%Y-%m-%d %H:%M"),
                             "sport_key": sk, "playable": True})
        rows.sort(key=lambda r: r["kickoff_utc"])
        out[naam] = rows
        bron[naam] = "odds_api /events"
        print(f"{naam:32s} {len(rows):3d} in venster  (van {len(body)} komende events)  [odds-api]")
    else:
        bx = betexplorer.KNOWN_LEAGUE_URLS.get(naam)
        if not bx:
            errs[naam] = "geen sportkey en geen BetExplorer-slug"; out[naam] = []; bron[naam] = "geen"
            print(f"{naam:32s} GEEN BRON"); continue
        try:
            fx = betexplorer.fetch_league_fixtures(bx)
        except Exception as e:
            errs[naam] = f"BetExplorer {type(e).__name__}: {str(e)[:100]}"; out[naam] = []
            bron[naam] = "betexplorer (fout)"
            print(f"{naam:32s} {errs[naam]}"); continue
        rows = [{"home": m.home, "away": m.away, "when": m.when, "is_today": m.is_today,
                 "odds_1x2_avg": list(m.odds), "bookmakers": m.bookmakers,
                 "event_id": None, "sport_key": None, "playable": True}
                for m in fx if m.is_today]
        out[naam] = rows
        bron[naam] = "betexplorer /fixtures/"
        print(f"{naam:32s} {len(rows):3d} vandaag  (van {len(fx)} rijen op de pagina)  [betexplorer]")

print("\ncredits per /events-aanroep:", {n: c for n, c, _ in credits if c not in ('0', None)} or "alle 0")
print("resterend:", credits[-1][2] if credits else "?")
print("fouten:", errs or "geen")
tot = sum(len(v) for v in out.values())
print("TOTAAL duels in het inzetvenster:", tot)
json.dump({"day": str(DAY), "runlist": RUNLIST, "per_comp": out, "bron": bron,
           "errs": errs, "venster": [START.isoformat(), END.isoformat()]},
          open("tmp-run/rb_dec02_runlist.json", "w"), indent=1, ensure_ascii=False)
