"""Stage 1 slot — de twee fixturebronnen tegen elkaar leggen, op NAAM en niet op telling.

`teamnames.norm` alleen is hier niet genoeg: BetExplorer schrijft korte vormen ("Brighton",
"Manchester Utd", "Dep. A Coruna") en The Odds API de volledige ("Brighton and Hove Albion").
Een vergelijking op `norm` alleen meldde daardoor 24 van de 34 duels als "BetExplorer heeft
het en /events niet" terwijl de aantallen per competitie exact gelijk waren. Deze stap koppelt
met norm -> is_abbreviation -> difflib, en meldt alleen wat ECHT bij één bron ontbreekt.
"""
import difflib, json
from scripts import teamnames

rl = json.load(open("tmp-run/ra_dec20_runlist.json"))
bx = json.load(open("tmp-run/ra_dec20_bx.json"))


def sim(a, b):
    return difflib.SequenceMatcher(None, teamnames.norm(a), teamnames.norm(b)).ratio()


def koppel(naam_h, naam_a, kandidaten):
    """(index, hoe) van het best passende duel, of (None, reden)."""
    best, hoe, score = None, None, 0.0
    for i, (h, a) in enumerate(kandidaten):
        if teamnames.norm(h) == teamnames.norm(naam_h) and teamnames.norm(a) == teamnames.norm(naam_a):
            return i, "exact"
    for i, (h, a) in enumerate(kandidaten):
        if ((teamnames.is_abbreviation(h, naam_h) or teamnames.is_abbreviation(naam_h, h))
                and (teamnames.is_abbreviation(a, naam_a) or teamnames.is_abbreviation(naam_a, a))):
            return i, "afkorting"
    for i, (h, a) in enumerate(kandidaten):
        s = min(sim(h, naam_h), sim(a, naam_a))
        if s > score:
            best, hoe, score = i, f"difflib {s:.2f}", s
    return (best, hoe) if score >= 0.72 else (None, f"geen koppeling (beste {score:.2f})")


hoe_tel, alleen_bx, alleen_api, rijen = {}, [], [], []
for comp, oa in rl["per_comp"].items():
    b = bx.get(comp) or {}
    bvd = [r for r in (b.get("rows") or []) if r["vandaag"]]
    kand = [(r["home"], r["away"]) for r in bvd]
    gebruikt = set()
    for ev in oa:
        i, hoe = koppel(ev["home"], ev["away"], kand)
        if i is None or i in gebruikt:
            alleen_api.append((comp, ev["home"], ev["away"], ev["kickoff_nl"], hoe))
            rijen.append({"competition": comp, "home": ev["home"], "away": ev["away"],
                          "kickoff_nl": ev["kickoff_nl"], "bx": None, "hoe": hoe})
            continue
        gebruikt.add(i)
        hoe_tel[hoe.split()[0]] = hoe_tel.get(hoe.split()[0], 0) + 1
        rijen.append({"competition": comp, "home": ev["home"], "away": ev["away"],
                      "kickoff_nl": ev["kickoff_nl"], "bx": bvd[i], "hoe": hoe})
    for i, r in enumerate(bvd):
        if i not in gebruikt:
            alleen_bx.append((comp, r["home"], r["away"], r["when"], r["odds"]))

print("koppelwijze over", len(rijen), "duels:", hoe_tel)
print("\nalleen bij The Odds API /events:", alleen_api or "geen")
print("alleen bij BetExplorer:", alleen_bx or "geen")
json.dump({"rijen": rijen, "alleen_bx": alleen_bx, "alleen_api": alleen_api, "hoe": hoe_tel},
          open("tmp-run/ra_dec20_match.json", "w"), indent=1, ensure_ascii=False)
