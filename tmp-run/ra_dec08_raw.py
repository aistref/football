"""Stage 6 — de ruwe schaal naast de herijkte, en het `herijking`-blok (§5a, §1g).

De herijking van §1g wordt deze run NIET toegepast: haar fit is opgebouwd op de Fotmob-xG-methode
plus splits, en de meetstand rekent met een andere methode. Daarom zijn de ruwe en de herijkte
getallen hetzelfde getal — maar ze moeten er allebei staan, want `toplist.py` leest de ruwe schaal
uit `my_raw` / `edge_raw` en laat zonder die velden ook de meting weg (§5a: de ruwe lijst is een
meting en geen tip).
"""
import json
from datetime import date
from scripts import recalibrate

DAY = date(2026, 12, 8)
STATE = f"data/run-state/{DAY}-run-a.json"
state = json.load(open(STATE))

fit = recalibrate.load_fit()
n = 0
for c in state["competitions"].values():
    for m in c["matches"]:
        for cand in m.get("all_candidates") or []:
            cand["my_raw"] = cand["my_prob"]
            cand["edge_raw"] = cand["edge_pp"]
            cand["score_ruw"] = cand["score"]
            cand["herijking_toegepast"] = False
            n += 1
state["herijking"] = {
    "toegepast": False,
    "waarom": "de fit van recalibrate.py is opgebouwd op de Fotmob-xG-methode plus splits "
              f"({getattr(fit, 'n', '?')} waarnemingen). De meetstand rekent met een andere "
              "methode; die fit daarop toepassen zou een correctie uitbreiden naar een populatie "
              "waar de meting hem niet steunt (§1h, §4).",
    "fitted_through": str(fit.fitted_through),
    "fitted_through_opmerking": "staat een week vóór vandaag omdat `calibration.py settle` sinds "
                                "de Fotmob-storing geen uitslagen kan ophalen — 93 waarnemingen "
                                "staan open. Niet een overgeslagen stap (§6b-5c): settle is deze "
                                "run gedraaid en vulde 0.",
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print(f"{n} kandidaten voorzien van de ruwe schaal; fit t/m {fit.fitted_through}")
