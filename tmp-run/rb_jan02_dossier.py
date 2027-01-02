"""Stage 5 stap 1 — het wedstrijddossier uit football-data.co.uk, want Fotmob geeft 403.
Uitslagen, thuis/uit-reeks en schoten voor de ploegen van de bets. Geen credits."""
import json, sys
sys.path.insert(0, "/home/user/football")
from datetime import date
from datetime import datetime
from scripts import meetstand, teamnames


def _d(m):
    """football-data.co.uk geeft de datum als 'dd/mm/yyyy'-TEKST. Sorteren op die tekst zet
    31/10 na 29/12 en levert dus niet de laatste zes duels maar zes willekeurige."""
    return datetime.strptime(m.date, "%d/%m/%Y").date()

DAY = date(2027, 1, 2)
WIE = {
    "English League One (ENG)": ["Stockport", "Burton"],
    "Segunda División (ESP)": ["Granada", "Almeria", "Girona", "Sabadell"],
}

uit = {}
for comp, ploegen in WIE.items():
    ms = meetstand.season_matches(comp, DAY)
    for p in ploegen:
        thuis = [m for m in ms if teamnames.norm(m.home) == teamnames.norm(p)]
        weg = [m for m in ms if teamnames.norm(m.away) == teamnames.norm(p)]
        def tel(rows, kant):
            w = d = l = gf = ga = 0
            for m in rows:
                f, a = (m.hg, m.ag) if kant == "h" else (m.ag, m.hg)
                gf += f; ga += a
                w += f > a; d += f == a; l += f < a
            return {"n": len(rows), "w": w, "d": d, "l": l, "voor": gf, "tegen": ga}
        laatste = sorted(thuis + weg, key=_d)[-6:]
        uit[p] = {
            "competitie": comp,
            "thuis": tel(thuis, "h"), "uit": tel(weg, "a"),
            "laatste_zes": [
                {"datum": _d(m).isoformat(), "duel": f"{m.home} – {m.away}",
                 "uitslag": f"{m.hg}-{m.ag}",
                 "thuisuit": "thuis" if teamnames.norm(m.home) == teamnames.norm(p) else "uit"}
                for m in laatste],
        }
        t, w2 = uit[p]["thuis"], uit[p]["uit"]
        print(f"{p:12s} thuis {t['w']}-{t['d']}-{t['l']} ({t['voor']}:{t['tegen']})  "
              f"uit {w2['w']}-{w2['d']}-{w2['l']} ({w2['voor']}:{w2['tegen']})")
        for m in uit[p]["laatste_zes"]:
            print(f"      {m['datum']}  {m['duel']:42s} {m['uitslag']}  ({m['thuisuit']})")

# Onderlinge historie
for comp, paren in [("English League One (ENG)", [("Stockport", "Burton")]),
                    ("Segunda División (ESP)", [("Granada", "Almeria"), ("Girona", "Sabadell")])]:
    ms = meetstand.season_matches(comp, DAY)
    for a, b in paren:
        h2h = [m for m in ms if {teamnames.norm(m.home), teamnames.norm(m.away)}
               == {teamnames.norm(a), teamnames.norm(b)}]
        uit[f"h2h:{a}-{b}"] = [{"datum": _d(m).isoformat(), "duel": f"{m.home} – {m.away}",
                                "uitslag": f"{m.hg}-{m.ag}"} for m in h2h]
        print(f"\nonderling {a} – {b}: " + (", ".join(
            f"{_d(m)} {m.home} {m.hg}-{m.ag} {m.away}" for m in h2h) or "dit seizoen nog niet"))

json.dump(uit, open("/home/user/football/tmp-run/rb_jan02_dossier.json", "w"), indent=1, ensure_ascii=False)
