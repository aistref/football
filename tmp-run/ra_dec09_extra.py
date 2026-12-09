"""Rayo Vallecano – Ath Bilbao (La Liga, uitgestelde 8e speelronde) staat bij BetExplorer op
vandaag 20:00 CET en komt in The Odds API `/events` NIET voor — niet vandaag en niet op een
andere dag. Dit is dus geen naamverschil en geen tijdzonefout maar een duel dat de prijsbron
mist, en het is het eerste geval sinds de meetstand bestaat waarin de tweede fixturebron een
duel toevoegt in plaats van er een te bevestigen (§3 Stage 1: 'probeer meerdere bronnen').

Deze stap zet het duel in de daglijst, met `fixture_source = betexplorer` en zonder event-id,
zodat de rest van de pijplijn het gewoon doorrekent. De prijs kan alleen het
BetExplorer-marktgemiddelde zijn (3 boeken, bookmaker niet herleidbaar, §5 'Odds').
"""
import json
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

NL = ZoneInfo("Europe/Amsterdam")
rl = json.load(open("tmp-run/ra_dec09_runlist.json"))
ko = datetime(2026, 12, 9, 20, 0, tzinfo=NL).astimezone(timezone.utc)
rij = {"event_id": None, "home": "Rayo Vallecano", "away": "Athletic Bilbao",
       "kickoff_utc": ko.isoformat().replace("+00:00", "Z"),
       "kickoff_nl": ko.astimezone(NL).strftime("%Y-%m-%d %H:%M"),
       "sport_key": "soccer_spain_la_liga", "playable": True,
       "fixture_source": "betexplorer_fixtures",
       "bx_namen": ["Rayo Vallecano", "Ath Bilbao"],
       "note": ("uitgestelde 8e speelronde; alleen bij BetExplorer (label 'Today 20:00', CET — "
                "de meting van 8 dec op 70 duels). The Odds API /events heeft dit duel niet: zijn "
                "La Liga-lijst van 20 komende events begint op vrijdag 11 dec. Prijs dus alleen "
                "het BetExplorer-marktgemiddelde over 3 boeken.")}
assert not rl["per_comp"]["La Liga (ESP)"], "La Liga had al duels — nalopen"
rl["per_comp"]["La Liga (ESP)"] = [rij]
rl["tweede_bron_voegde_toe"] = [{"competition": "La Liga (ESP)", **rij}]
json.dump(rl, open("tmp-run/ra_dec09_runlist.json", "w"), indent=1, ensure_ascii=False)
print("toegevoegd:", rij["kickoff_nl"], rij["home"], "-", rij["away"])
print("TOTAAL duels in het inzetvenster:", sum(len(v) for v in rl["per_comp"].values()))
