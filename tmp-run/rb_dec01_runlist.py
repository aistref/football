"""Stage 1+2 — Run B 1 dec 2026: welke duels van de runlijst vallen in het inzetvenster?

Venster: [08:00 NL 1 dec, 08:00 NL 2 dec). Twee daglijsten (days_needed).
Geen bekers op deze runlijst (run-b.md).
"""
import json
from datetime import date
from scripts import fotmob
from scripts.runwindow import days_needed, matches_for_run

DAY = date(2026, 12, 1)

RUNLIST = {
    "Czech First League (CZE)": 122, "Greek Super League (GRE)": 135,
    "Eliteserien (NOR)": 59, "Allsvenskan (SWE)": 67, "Croatian HNL (CRO)": 252,
    "Hungarian NB I (HUN)": 212, "Romanian SuperLiga (ROU)": 189,
    "Segunda División (ESP)": 140, "Serie B (ITA)": 86, "2. Bundesliga (GER)": 146,
    "Swiss Super League (SUI)": 69, "Austrian Bundesliga (AUT)": 38,
    "Keuken Kampioen Divisie (NED)": 111, "English League One (ENG)": 108,
    "English League Two (ENG)": 109, "MLS (USA)": 130, "Série A (BRA)": 268,
}

# controle: id's uit coverage.json, niet overtypen (run-b.md)
cov = json.load(open("data/coverage.json"))["competitions"]
for naam, lid in RUNLIST.items():
    cid = cov[naam]["fotmob_id"]
    assert cid == lid, f"id-verschil {naam}: runlist {lid} vs coverage {cid}"
print("alle 17 id's gelijk aan coverage.json")

fixtures = {d: fotmob.fetch_fixtures(d) for d in days_needed(DAY)}
print("daglijsten:", [str(d) for d in fixtures])
per_comp = matches_for_run(DAY, fixtures, RUNLIST)

out, totaal = {}, 0
for naam in RUNLIST:
    ms = per_comp.get(naam, [])
    out[naam] = [{"match_id": m.match_id, "home": m.home, "away": m.away,
                  "home_id": m.home_id, "away_id": m.away_id,
                  "kickoff_utc": m.kickoff_utc, "kickoff_nl": m.kickoff_nl,
                  "source_day": str(m.source_day), "playable": m.playable} for m in ms]
    totaal += len(ms)
    print(f"{naam:32s} {len(ms)}")
print("TOTAAL in het venster:", totaal)

for naam, ms in out.items():
    for m in ms:
        print(f"  {naam}: {m['home']} - {m['away']}  NL {m['kickoff_nl']}  "
              f"(daglijst {m['source_day']}, playable={m['playable']})")

json.dump({"day": str(DAY), "runlijst": out, "totaal": totaal},
          open("tmp-run/rb_dec01_matches.json", "w"), indent=1, ensure_ascii=False)
