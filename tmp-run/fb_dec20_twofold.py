"""Twofolds van ca. 2,50-3,50, gerangschikt op VEILIGHEID.

Veiligheid is hier gedefinieerd als de margevrije kans dat het hele been wint, met drie remmen
erop. De rekenkundige bovengrens staat vast en hoort er eerlijk bij: een twofold van 2,50 heeft
hoogstens ~40% kans om te landen, een van 3,50 hoogstens ~29%. Een hogere koers kopen betekent
per definitie een lagere kans; "veilig" kan dus alleen betekenen: de HOOGSTE kans die binnen die
koersband te krijgen is, op markten waar een gelijkspel je niet meteen uitschakelt.
"""
import itertools, json

LEG_MIN_P = 0.58          # een been dat op zichzelf duidelijk favoriet is
LEG_MIN_EV = -0.03        # niet ruim boven de eerlijke prijs betalen
MODEL_FLOOR = -12.0       # model mag niet meer dan 12 pp ONDER de markt zitten
BAND = (2.50, 3.50)

rijen = json.load(open("tmp-run/fb_dec20_kandidaten.json"))

benen = [r for r in rijen
         if r["p_fair"] >= LEG_MIN_P
         and r["ev"] >= LEG_MIN_EV
         and (r["model_tegenspraak"] is None or r["model_tegenspraak"] >= MODEL_FLOOR)]
# per duel het veiligste been (hoogste p_fair; push-veilig wint bij gelijke kans)
per_duel = {}
for r in benen:
    k = r["match"]
    cur = per_duel.get(k)
    if cur is None or (r["p_fair"], r["push_veilig"]) > (cur["p_fair"], cur["push_veilig"]):
        per_duel[k] = r

print(f"{len(benen)} selecties halen de beenfilters, in {len(per_duel)} duels\n")
print("DE VEILIGSTE SELECTIE PER DUEL (op margevrije Pinnacle-kans)")
print(f"{'kans':>6} {'koers':>6} {'ev':>7}  {'push':4} {'mdl':>6}  duel / selectie")
for r in sorted(per_duel.values(), key=lambda r: -r["p_fair"])[:22]:
    mt = f"{r['model_tegenspraak']:+6.1f}" if r["model_tegenspraak"] is not None else "     -"
    print(f"{r['p_fair']*100:5.1f}% {r['odds']:6.3f} {r['ev']*100:+6.2f}%  "
          f"{'ja' if r['push_veilig'] else 'nee':4} {mt}  {r['match'][:38]:38s} · {r['selection'][:40]}")

# --- twofolds ---
kand = list(per_duel.values())
combis = []
for a, b in itertools.combinations(kand, 2):
    if a["match"] == b["match"]:
        continue
    koers = a["odds"] * b["odds"]
    if not (BAND[0] <= koers <= BAND[1]):
        continue
    p = a["p_fair"] * b["p_fair"]
    combis.append({"koers": round(koers, 3), "p": round(p, 4),
                   "ev": round(koers * p - 1, 4),
                   "push": int(a["push_veilig"]) + int(b["push_veilig"]),
                   "legs": [a, b]})
# rangschik op veiligheid: eerst push-bescherming, dan de kans
combis.sort(key=lambda c: (-c["push"], -c["p"]))
print(f"\n{len(combis)} twofolds binnen {BAND[0]}-{BAND[1]}"
      f" — {sum(1 for c in combis if c['push'] == 2)} met push-bescherming op beide benen")
print(f"\n{'kans':>6} {'koers':>6} {'ev':>7} push  de twee benen")
for c in combis[:14]:
    l1, l2 = c["legs"]
    print(f"{c['p']*100:5.1f}% {c['koers']:6.2f} {c['ev']*100:+6.2f}%  {c['push']}/2  "
          f"{l1['selection'][:34]} @{l1['odds']:.2f}  +  {l2['selection'][:34]} @{l2['odds']:.2f}")
json.dump({"benen": sorted(per_duel.values(), key=lambda r: -r["p_fair"]), "combis": combis[:40]},
          open("tmp-run/fb_dec20_twofold.json", "w"), indent=1, ensure_ascii=False)
