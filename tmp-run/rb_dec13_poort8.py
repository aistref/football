"""Informatief: wat poort 8 (§1e) met de drie meetrijen zou hebben gedaan. NIET toegepast — de
meetstand selecteert op de vier regels van §3 en de backtest van 6 dec waartegen deze reeks wordt
gelegd kende die rem niet. Run A van vandaag vond ZES van zeven rijen op een kant die de poort
zou blokkeren; dit is dezelfde meting op de runlijst van Run B.
"""
import json
from datetime import date
from scripts import calibration, sides

DAY = date(2026, 12, 13)
shadow = json.load(open("tmp-run/rb_dec13_shadow.json"))
mt = json.load(open("tmp-run/rb_dec13_match.json"))
pin = {r["match"]: r for r in json.load(open("tmp-run/rb_dec13_pinnacle.json"))}
sel = json.load(open("tmp-run/rb_dec13_select.json"))

out = []
for r in shadow:
    d = next(v for v in sel["per_duel"].values() if v["match"] == r["match"])
    key = f"{d['competition']}|{d['match']}"
    # de kant van de selectie: de marktkans van de ploeg zelf, niet van de handicaplijn
    kant = ("home" if d["home"].lower() in r["selection"].lower()
            else "away" if d["away"].lower() in r["selection"].lower() else None)
    # §1a: poort 8 leest het MARKTOORDEEL, dus het marktgemiddelde en niet de beste prijs
    bx = mt["koppeling"].get(key)
    odds_1x2 = bx["odds"] if bx else None
    g = sides.check(kant, odds_1x2, today=DAY) if odds_1x2 else None
    mk = calibration.devig(tuple(odds_1x2)) if odds_1x2 else None
    kans = None if (mk is None or kant is None) else (mk[0] if kant == "home" else mk[2])
    out.append({"match": r["match"], "selectie": r["market"], "kant": kant,
                "odds_1x2_marktgemiddelde": odds_1x2,
                "marktkans_ploeg": None if kans is None else round(kans, 4),
                "poort8_open": None if g is None else g.passed,
                "poort8_reden": None if g is None else g.reason,
                "edge_xg": r["edge_pp"], "edge_split": r.get("edge_split"),
                "pinnacle_verschil_thuis_pp": pin.get(r["match"], {}).get("verschil_pp", [None])[0]})
    print(f"{r['match'][:34]:34s} {str(kant):5s} marktkans {('%.3f' % kans) if kans is not None else '  —  '} "
          f"poort8 {'OPEN' if out[-1]['poort8_open'] else 'DICHT'}  edge {r['edge_pp']:+6.2f}  "
          f"split {(f'{r[chr(34)+chr(34)] if False else r.get(chr(101)+chr(100)+chr(103)+chr(101)+chr(95)+chr(115)+chr(112)+chr(108)+chr(105)+chr(116)):+.2f}')}")
dicht = sum(1 for o in out if o["poort8_open"] is False)
print(f"\npoort 8 zou {dicht} van de {len(out)} meetrijen hebben geblokkeerd "
      f"(ondergrens {sides.UNDERDOG_FLOOR})")
json.dump(out, open("tmp-run/rb_dec13_poort8.json", "w"), indent=1, ensure_ascii=False)
