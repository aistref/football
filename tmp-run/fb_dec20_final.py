"""Eindselectie — twofolds 2,50-3,50, met veiligheid vóór rendement.

Vijf eisen per been, en de derde is de reden dat deze lijst anders uitvalt dan de vorige:
 1. margevrije Pinnacle-kans >= 0,55
 2. push-bescherming: DNB, Double Chance, of een handicap op een hele/kwartlijn
 3. het eigen model spreekt de markt niet tegen: `model_tegenspraak` >= -5,0 pp
 4. niet ruim boven de eerlijke prijs betalen: ev >= -3,0%
 5. hoogstens één been per wedstrijd, en nooit twee benen uit dezelfde competitie
    (vijf Over-bets op één zaterdag zijn geen vijf onafhankelijke bets — par. 9)
"""
import itertools, json

P_MIN, EV_MIN, MODEL_MIN = 0.55, -0.030, -5.0
BAND = (2.50, 3.50)

rijen = json.load(open("tmp-run/fb_dec20_kandidaten.json"))
benen = [r for r in rijen
         if r["p_fair"] >= P_MIN and r["push_veilig"]
         and r["ev"] >= EV_MIN
         and r["model_tegenspraak"] is not None and r["model_tegenspraak"] >= MODEL_MIN]

print(f"{len(benen)} benen halen alle vijf de eisen, in {len({r['match'] for r in benen})} wedstrijden\n")
print(f"{'kans':>6} {'koers':>6} {'ev':>7} {'mdl':>6}  {'aftrap':6} duel / selectie / boek")
for r in sorted(benen, key=lambda r: -r["p_fair"]):
    print(f"{r['p_fair']*100:5.1f}% {r['odds']:6.3f} {r['ev']*100:+6.2f}% {r['model_tegenspraak']:+6.1f}  "
          f"{r['kickoff_nl'][-5:]:6} {r['match'][:34]:34s} · {r['selection'][:28]:28s} · {r['book'][:12]}")

combis = []
for a, b in itertools.combinations(benen, 2):
    if a["match"] == b["match"] or a["competition"] == b["competition"]:
        continue
    koers = a["odds"] * b["odds"]
    if not (BAND[0] <= koers <= BAND[1]):
        continue
    p = a["p_fair"] * b["p_fair"]
    combis.append({"koers": round(koers, 3), "p": round(p, 4), "ev": round(koers * p - 1, 4),
                   "min_mdl": min(a["model_tegenspraak"], b["model_tegenspraak"]),
                   "legs": [a, b]})
combis.sort(key=lambda c: -c["p"])
print(f"\n{len(combis)} twofolds binnen {BAND[0]}-{BAND[1]} die aan alles voldoen\n")
print(f"{'kans':>6} {'koers':>6} {'ev':>7} {'mdl':>6}  de twee benen")
for c in combis[:12]:
    l1, l2 = c["legs"]
    print(f"{c['p']*100:5.1f}% {c['koers']:6.2f} {c['ev']*100:+6.2f}% {c['min_mdl']:+6.1f}  "
          f"{l1['selection'][:30]} @{l1['odds']:.2f} ({l1['kickoff_nl'][-5:]})"
          f"  +  {l2['selection'][:30]} @{l2['odds']:.2f} ({l2['kickoff_nl'][-5:]})")
json.dump({"benen": sorted(benen, key=lambda r: -r["p_fair"]), "combis": combis[:25]},
          open("tmp-run/fb_dec20_final.json", "w"), indent=1, ensure_ascii=False)
