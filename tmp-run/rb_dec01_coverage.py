"""§5 eist een regel per competitie uit de RUNLIJST, ook de competities zonder wedstrijd.

`rb_dec01_stage3.py` bevat met opzet alleen de twee competities die vandaag duels in het
inzetvenster hebben (dat is wat Stage 3 probeert); de overige vijftien horen als
`GEEN WEDSTRIJD` in de dekkingstabel. Dat is geen gat maar de kalender (§3 Stage 2).
"""
import json
from datetime import date
from scripts.progress import load_or_start, mark, save

DAY = date(2026, 12, 1)
RUNLIST = ["Czech First League (CZE)", "Greek Super League (GRE)", "Eliteserien (NOR)",
           "Allsvenskan (SWE)", "Croatian HNL (CRO)", "Hungarian NB I (HUN)",
           "Romanian SuperLiga (ROU)", "Segunda División (ESP)", "Serie B (ITA)",
           "2. Bundesliga (GER)", "Swiss Super League (SUI)", "Austrian Bundesliga (AUT)",
           "Keuken Kampioen Divisie (NED)", "English League One (ENG)",
           "English League Two (ENG)", "MLS (USA)", "Série A (BRA)"]

state = load_or_start("b", DAY)
toegevoegd = []
for comp in RUNLIST:
    if comp in state["competitions"]:
        continue
    mark(state, comp, {"status": "GEEN WEDSTRIJD", "matches": []})
    toegevoegd.append(comp)
save(state)
print(f"{len(toegevoegd)} competitie(s) als GEEN WEDSTRIJD toegevoegd:")
for c in toegevoegd:
    print("  ", c)
print("dekkingstabel nu:", len(state["competitions"]), "competities")
for comp, blok in state["competitions"].items():
    print(f"   {blok['status']:18s} {comp}  ({len(blok['matches'])} duels)")
