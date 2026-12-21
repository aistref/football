"""Stage 1 slot — de koppeltabel per duel, zoals de state- en kalibratiestap hem leest.

`ra_dec21_match2.py` schrijft de koppeling als lijst (`rijen`); `calibration`/`state` willen
hem per sleutel `"<competitie>|<thuis> – <uit>"`, met het BetExplorer-marktgemiddelde erin.
"""
import json

mt = json.load(open("tmp-run/ra_dec21_match.json"))
kop = {}
for r in mt["rijen"]:
    b = r.get("bx")
    if not b:
        continue
    kop[f"{r['competition']}|{r['home']} – {r['away']}"] = {
        "home": b["home"], "away": b["away"], "odds": b["odds"],
        "books": b["books"], "when": b["when"], "hoe": r["hoe"],
    }
mt["koppeling"] = kop
mt["bevestigd"] = len(kop)
mt["totaal"] = len(mt["rijen"])
json.dump(mt, open("tmp-run/ra_dec21_match.json", "w"), indent=1, ensure_ascii=False)
print(f"koppeling: {len(kop)} van {len(mt['rijen'])} duels met een BetExplorer-rij")
for k, v in kop.items():
    print(f"  {k:60s} {v['odds']} ({v['books']} boeken) [{v['hoe']}]")
