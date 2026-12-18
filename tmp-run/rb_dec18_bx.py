"""Tweede fixturebron — BetExplorer, voor alle 17 competities van Run B.
Dekt vooral de vijf zonder sportkey bij The Odds API.
"""
import json
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from scripts import betexplorer as bx

NL = ZoneInfo("Europe/Amsterdam")
DAY = date(2026, 12, 18)
START = datetime(2026, 12, 18, 8, 0, tzinfo=NL)
END = START + timedelta(days=1)

RUNLIST = [
    "Czech First League (CZE)", "Greek Super League (GRE)", "Eliteserien (NOR)",
    "Allsvenskan (SWE)", "Croatian HNL (CRO)", "Hungarian NB I (HUN)",
    "Romanian SuperLiga (ROU)", "Segunda División (ESP)", "Serie B (ITA)",
    "2. Bundesliga (GER)", "Swiss Super League (SUI)", "Austrian Bundesliga (AUT)",
    "Keuken Kampioen Divisie (NED)", "English League One (ENG)",
    "English League Two (ENG)", "MLS (USA)", "Série A (BRA)",
]

out, errs, onparsebaar = {}, {}, {}
for naam in RUNLIST:
    url = bx.KNOWN_LEAGUE_URLS.get(naam)
    if not url:
        errs[naam] = "geen betexplorer-url"; out[naam] = []; print(f"{naam:32s} GEEN URL"); continue
    try:
        rows = bx.fetch_league_fixtures(url)
    except Exception as e:
        errs[naam] = f"{type(e).__name__}: {e}"[:160]; out[naam] = []
        print(f"{naam:32s} FOUT {errs[naam][:70]}"); continue
    keep, bad = [], 0
    for m in rows:
        ko = bx.kickoff_nl(m.when, DAY)
        if ko is None:
            bad += 1; continue
        if START <= ko < END:
            keep.append({"home": m.home, "away": m.away,
                         "kickoff_nl": ko.strftime("%Y-%m-%d %H:%M"),
                         "odds": list(m.odds) if m.odds else None,
                         "bookmakers": m.bookmakers})
    out[naam] = keep
    if bad:
        onparsebaar[naam] = bad
    print(f"{naam:32s} {len(keep):3d} in venster  (van {len(rows)} rijen, {bad} zonder bruikbaar label)")

print("\nfouten:", errs or "geen")
print("onparsebare labels:", onparsebaar or "geen")
print("TOTAAL in venster (BetExplorer):", sum(len(v) for v in out.values()))
json.dump({"per_comp": out, "errs": errs, "onparsebaar": onparsebaar},
          open("tmp-run/rb_dec18_bx.json", "w"), indent=1, ensure_ascii=False)
