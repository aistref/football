"""Het `stand`-blok per doorgerekende wedstrijd (§6h, besluit van de gebruiker 2 jan 2027).

De voorbeschouwing moet voortaan noemen waar beide ploegen in de stand staan. Fotmob levert de
officiële stand, maar geeft sinds 2 december 403, dus hij wordt met `footballdata.standings` uit
de uitslagen gerekend die `meetstand.season_matches` toch al ophaalt: geen verzoek, geen credit.
"""
import json, sys
from datetime import date
sys.path.insert(0, "/home/user/football")
from scripts import footballdata as fd, meetstand

DAY = date(2027, 1, 2)
STATE = f"data/run-state/{DAY}-run-a.json"
state = json.load(open(STATE))

cache = {}
n_ok = n_mis = 0
for comp, c in state["competitions"].items():
    for m in c["matches"]:
        if comp not in cache:
            ms = meetstand.season_matches(comp, DAY) or []
            cache[comp] = (fd.standings(ms), len(ms))
        rows, n_duels = cache[comp]
        teams = sorted({r.team for r in rows})
        blok = {"bron": ("berekend uit de uitslagen van football-data.co.uk "
                         "(footballdata.standings); Fotmob geeft 403, dus de officiele stand is "
                         "deze run niet op te halen"),
                "ploegen": len(rows), "duels_in_de_reeks": n_duels,
                "voorbehoud": ("geen puntenaftrek bekend, en de tiebreak is saldo voor doelpunten "
                               "voor - in Spanje en Italie rangschikt de officiele stand bij gelijk "
                               "aantal punten eerst op het onderlinge resultaat")}
        for rol, naam in (("thuis", m["home"]), ("uit", m["away"])):
            t = meetstand.resolve(naam, teams)
            r = fd.standing_of(rows, t) if t else None
            if r is None:
                blok[rol] = {"naam": naam, "gevonden": False}
                n_mis += 1
                continue
            n_ok += 1
            blok[rol] = {"naam": naam, "tabelnaam": r.team, "gevonden": True,
                         "positie": r.positie, "van": len(rows), "punten": r.punten,
                         "gespeeld": r.gespeeld, "gewonnen": r.gewonnen, "gelijk": r.gelijk,
                         "verloren": r.verloren, "voor": r.voor, "tegen": r.tegen,
                         "saldo": r.saldo, "zin": r.zin(van=len(rows)),
                         "gelijk_op_punten": fd.gelijk_op_punten(rows, r.team)}
        m["stand"] = blok

json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print(f"{n_ok} ploegposities vastgelegd, {n_mis} niet gevonden")
for comp, c in state["competitions"].items():
    for m in c["matches"]:
        if not m.get("bet"):
            continue
        b = m["stand"]
        th, ui = b["thuis"], b["uit"]
        print(f"  {m['match']}")
        for x in (th, ui):
            if x.get("gevonden"):
                extra = (f"  [gelijk op punten met {', '.join(x['gelijk_op_punten'])}]"
                         if x["gelijk_op_punten"] else "")
                print(f"     {x['naam']:18s} {x['zin']}{extra}")
            else:
                print(f"     {x['naam']:18s} NIET GEVONDEN")
