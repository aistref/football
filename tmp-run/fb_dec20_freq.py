"""Voor elk kandidaat-been: hoe vaak was deze selectie dit seizoen werkelijk uitgekomen?

Dit is de eis van par. 4 ("Hoe vaak ging deze markt eerder op?") toegepast op de freebetvraag, en
het is de enige maat die niet uit een model of uit de markt komt maar uit uitslagen. Per been
wordt de selectie nagespeeld op alle duels die de betrokken ploeg dit seizoen op DEZELFDE kant
speelde (thuis dan wel uit), met football-data.co.uk als bron (loopt t/m 14 dec).
"""
import json
from datetime import date, datetime
from scripts import meetstand

DAY = date(2026, 12, 20)
COMP_VAN = {}


def pd(s):
    for f in ("%d/%m/%Y", "%d/%m/%y", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, f).date()
        except Exception:
            pass


def uitkomst(sel_side, point, market, hg, ag, team_is_home):
    """won / push / lost voor deze selectie bij deze uitslag."""
    if market == "Over/Under":
        tot = hg + ag
        if sel_side == "over":
            return "won" if tot > point else ("push" if tot == point else "lost")
        return "won" if tot < point else ("push" if tot == point else "lost")
    voor, tegen = (hg, ag) if team_is_home else (ag, hg)
    marge = voor - tegen + (point or 0.0)
    if marge > 0.001:
        return "won"
    if marge < -0.001:
        return "lost"
    return "push"


fin = json.load(open("tmp-run/fb_dec20_final.json"))
cache = {}
rijen = []
for r in fin["benen"]:
    comp = r["competition"]
    if comp not in cache:
        try:
            cache[comp] = meetstand.season_matches(comp, DAY) or []
        except Exception:
            cache[comp] = []
    ms = cache[comp]
    teams = sorted({t for m in ms for t in (m.home, m.away)})
    thuis_sel = r["side"] == "home"
    naam = r["home"] if thuis_sel else r["away"]
    team = meetstand.resolve(naam, teams)
    if team is None:
        r["freq"] = None
        rijen.append(r); continue
    eigen = [m for m in ms if team in (m.home, m.away)]
    kant = [m for m in eigen if (m.home == team) == thuis_sel]
    tel = {"won": 0, "push": 0, "lost": 0}
    for m in kant:
        tel[uitkomst(r["side"], r["point"], r["market"], m.hg, m.ag, m.home == team)] += 1
    n = sum(tel.values())
    r["freq"] = {"team": team, "n": n, **tel,
                 "faalkans_gemeten": round(tel["lost"] / n, 3) if n else None}
    rijen.append(r)

rijen.sort(key=lambda r: (r["freq"]["lost"] / r["freq"]["n"]) if r.get("freq") and r["freq"]["n"] else 9)
print("NAGESPEELD OP DE EIGEN KANT DIT SEIZOEN (football-data.co.uk, t/m 14 dec)")
print(f"{'kans':>6} {'koers':>6} {'mdl':>6}  {'gemeten':>16}  {'aftrap':6} duel / selectie")
for r in rijen:
    f = r.get("freq")
    g = (f"{f['won']}-{f['push']}-{f['lost']} van {f['n']}" if f and f["n"] else "geen data")
    print(f"{r['p_fair']*100:5.1f}% {r['odds']:6.3f} {r['model_tegenspraak']:+6.1f}  {g:>16}  "
          f"{r['kickoff_nl'][-5:]:6} {r['match'][:32]:32s} · {r['selection'][:26]}")
json.dump(rijen, open("tmp-run/fb_dec20_freq.json", "w"), indent=1, ensure_ascii=False)
