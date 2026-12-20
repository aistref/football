"""Eindrangschikking: twofolds 2,50-3,50 op GEMETEN faalkans in plaats van op modelkans.

Rangschikt op de som van de nagespeelde verliespartijen per been (de hardste maat die er is),
daarna op de margevrije kans, daarna op EV. Eist push-bescherming op beide benen, hoogstens twee
nederlagen per been in de nagespeelde reeks, en geen twee benen uit dezelfde competitie.
"""
import itertools, json

BAND = (2.50, 3.50)
MAX_VERLIES = 2

rijen = [r for r in json.load(open("tmp-run/fb_dec20_freq.json"))
         if r.get("freq") and r["freq"]["n"] >= 6 and r["freq"]["lost"] <= MAX_VERLIES]
print(f"{len(rijen)} benen met push-bescherming, >= 6 nagespeelde duels en hoogstens "
      f"{MAX_VERLIES} nederlagen daarin\n")

combis = []
for a, b in itertools.combinations(rijen, 2):
    if a["match"] == b["match"] or a["competition"] == b["competition"]:
        continue
    koers = a["odds"] * b["odds"]
    if not (BAND[0] <= koers <= BAND[1]):
        continue
    fa, fb = a["freq"], b["freq"]
    combis.append({
        "koers": round(koers, 3),
        "p_markt": round(a["p_fair"] * b["p_fair"], 4),
        "ev": round(koers * a["p_fair"] * b["p_fair"] - 1, 4),
        "verlies": fa["lost"] + fb["lost"],
        "nagespeeld": f"{fa['won']}-{fa['push']}-{fa['lost']}/{fa['n']} + {fb['won']}-{fb['push']}-{fb['lost']}/{fb['n']}",
        "min_mdl": min(a["model_tegenspraak"], b["model_tegenspraak"]),
        "legs": [a, b]})
combis.sort(key=lambda c: (c["verlies"], -c["p_markt"], -c["ev"]))
print(f"{len(combis)} twofolds binnen {BAND[0]}-{BAND[1]}\n")
print(f"{'verl':>4} {'kans':>6} {'koers':>6} {'ev':>7} {'mdl':>6}  {'nagespeeld':>22}  de twee benen")
for c in combis[:12]:
    a, b = c["legs"]
    print(f"{c['verlies']:4d} {c['p_markt']*100:5.1f}% {c['koers']:6.2f} {c['ev']*100:+6.2f}% "
          f"{c['min_mdl']:+6.1f}  {c['nagespeeld']:>22}  "
          f"{a['selection'][:26]} @{a['odds']:.2f} ({a['kickoff_nl'][-5:]})  +  "
          f"{b['selection'][:26]} @{b['odds']:.2f} ({b['kickoff_nl'][-5:]})")
json.dump(combis[:20], open("tmp-run/fb_dec20_kies.json", "w"), indent=1, ensure_ascii=False)
