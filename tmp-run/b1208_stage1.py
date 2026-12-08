"""Run B 8 dec 2026 — Stage 1: daglijst uit BetExplorer + The Odds API /events."""
import json, sys, os
from datetime import date, datetime, timedelta, timezone
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from scripts import betexplorer, oddsapi
from scripts.runwindow import days_needed

DAY = date(2026, 12, 8)
RUNLIST = ['Czech First League (CZE)','Greek Super League (GRE)','Eliteserien (NOR)',
 'Allsvenskan (SWE)','Croatian HNL (CRO)','Hungarian NB I (HUN)','Romanian SuperLiga (ROU)',
 'Segunda División (ESP)','Serie B (ITA)','2. Bundesliga (GER)','Swiss Super League (SUI)',
 'Austrian Bundesliga (AUT)','Keuken Kampioen Divisie (NED)','English League One (ENG)',
 'English League Two (ENG)','MLS (USA)','Série A (BRA)']

# inzetvenster [08:00 NL DAY, 08:00 NL DAY+1) — wintertijd = UTC+1
WIN_START = datetime(2026,12,8,7,0,tzinfo=timezone.utc)
WIN_END   = WIN_START + timedelta(days=1)

out = {}
for comp in RUNLIST:
    url = betexplorer.KNOWN_LEAGUE_URLS.get(comp)
    rec = {"betexplorer_url": url, "bx": [], "bx_error": None, "events": [], "events_error": None,
           "sport_key": oddsapi.sport_key(comp)}
    if url:
        try:
            rows = betexplorer.fetch_league_fixtures(url)
            rec["bx"] = [{"home": m.home, "away": m.away, "odds": m.odds,
                          "when": getattr(m, "when", None), "ts": getattr(m, "ts", None),
                          "is_today": getattr(m, "is_today", None),
                          "books": getattr(m, "books", None)} for m in rows]
        except Exception as e:
            rec["bx_error"] = f"{type(e).__name__}: {e}"
    if rec["sport_key"]:
        try:
            r = oddsapi.fetch_event_markets  # noqa  (niet gebruikt)
            import urllib.request
            key = os.environ["ODDS_API_KEY"]
            u = f"{oddsapi.BASE}/sports/{rec['sport_key']}/events?apiKey={key}"
            with urllib.request.urlopen(u, timeout=oddsapi.TIMEOUT) as resp:
                data = json.loads(resp.read().decode())
            rec["events"] = [{"id": e["id"], "home": e["home_team"], "away": e["away_team"],
                              "commence": e["commence_time"]} for e in data]
        except Exception as e:
            rec["events_error"] = f"{type(e).__name__}: {e}"
    out[comp] = rec
    n_bx = len(rec["bx"]); n_ev = len(rec["events"])
    print(f"{comp:32s} bx={n_bx:3d} events={n_ev:3d} key={rec['sport_key'] or '-'} "
          f"{rec['bx_error'] or ''}{rec['events_error'] or ''}", flush=True)

json.dump(out, open(os.path.join(os.path.dirname(__file__), 'b1208_stage1.json'), 'w'),
          ensure_ascii=False, indent=1)
print("venster", WIN_START.isoformat(), "->", WIN_END.isoformat())
print("days_needed", [d.isoformat() for d in days_needed(DAY)])
