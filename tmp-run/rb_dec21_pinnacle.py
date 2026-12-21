"""Stage 5 stap 2 — het beste publieke expertoordeel: Pinnacle apart, de-vigd, naast de eigen
kans. Niet in `my_prob` (par. 2), alleen om je aan te toetsen (par. 3 Stage 5).
"""
import sys, json
sys.path.insert(0, ".")
from scripts import calibration, teamnames

probs = json.load(open("tmp-run/rb_dec21_probs.json"))
odds = json.load(open("tmp-run/rb_dec21_odds.json"))
mt = {"koppeling": {}}   # terugvalroute niet nodig: Pinnacle noteert alle vijf de duels

rows = []
for key, rec in probs.items():
    if not rec["xg_proxy"]:
        continue
    comp = rec["competition"]
    bucket = odds["per_comp"].get(comp)
    pin = None
    if bucket:
        for ev in bucket["events"]:
            # LET OP: op BEIDE ploegen koppelen. Preston North End speelt vandaag tegen
            # Portsmouth en zaterdag tegen Middlesbrough; een koppeling op alleen de thuisploeg
            # pakt het verkeerde event en zet de marktkans er 25 procentpunt naast.
            if (teamnames.norm(ev.get("home_team", "")) != teamnames.norm(rec["home"])
                    or teamnames.norm(ev.get("away_team", "")) != teamnames.norm(rec["away"])):
                continue
            for bm in ev.get("bookmakers", []):
                if bm["key"] != "pinnacle":
                    continue
                for mk in bm["markets"]:
                    if mk["key"] != "h2h":
                        continue
                    d = {o["name"]: o["price"] for o in mk["outcomes"]}
                    if len(d) == 3:
                        pin = (d[ev["home_team"]], d.get("Draw"), d[ev["away_team"]])
    bron = "Pinnacle (The Odds API)"
    if pin is None:
        bx = mt["koppeling"].get(key)
        if bx:
            pin = tuple(bx["odds"])
            bron = f"BetExplorer-marktgemiddelde ({bx['books']} boeken) — Pinnacle niet beschikbaar"
    if pin is None:
        print(f"{rec['home']} – {rec['away']}: geen vergelijkingskans")
        continue
    mk = calibration.devig(pin)
    eigen = (rec["xg_proxy"]["home"], rec["xg_proxy"]["draw"], rec["xg_proxy"]["away"])
    rows.append({"match": f"{rec['home']} – {rec['away']}", "competition": comp, "bron": bron,
                 "odds_1x2": list(pin), "markt_devig": [round(x, 5) for x in mk],
                 "eigen": [round(x, 5) for x in eigen],
                 "verschil_pp": [round((a - b) * 100, 2) for a, b in zip(eigen, mk)]})
    print(f"{rec['home'][:22]:22s} – {rec['away'][:20]:20s}  eigen "
          f"{eigen[0]*100:5.1f}/{eigen[1]*100:4.1f}/{eigen[2]*100:5.1f}   markt "
          f"{mk[0]*100:5.1f}/{mk[1]*100:4.1f}/{mk[2]*100:5.1f}   verschil thuis "
          f"{(eigen[0]-mk[0])*100:+6.2f} pp   [{bron[:28]}]")
json.dump(rows, open("tmp-run/rb_dec21_pinnacle.json", "w"), indent=1, ensure_ascii=False)
d = [abs(r["verschil_pp"][0]) for r in rows]
print(f"\n{len(rows)} duels vergeleken; grootste afwijking op de thuiskans "
      f"{max(d):.2f} pp, binnen 6 pp: {sum(1 for x in d if x <= 6)} van {len(d)}")
