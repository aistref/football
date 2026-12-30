#!/usr/bin/env python3
"""Meetstand (6 dec 2026): één methode, niets publiceren, slotkoers op de top van de dag.

**Bijgewerkt dezelfde avond, na de backtest** (`runs/2026-12-06-backtest-gratis-route.md`): de
meetstand SELECTEERT op de schoten-xG-methode (`xg_proxy_probs`, uitweg c) en LOGT de splitsmethode
(`split_probs`, uitweg b) ernaast. Reden: over 6.800 gesimuleerde selecties draagt de splitsmethode
geen informatie (CLV vlak rond −2,6% in elke edgeband, slechter dan blind op de beste prijs), en een
live meting daarvan zou ~4.000 credits kosten om iets te bevestigen dat al gemeten is. Terugzetten
naar alleen splits is één regel in de runregels (§3 "Meetstand").

Besluit van de gebruiker, 6 dec 2026, na de terugwerkende slotkoersen (CLV −1,9% over 528 bets,
`runs/2026-12-06-slotkoersen-terugwerkend.md`) en de Fotmob-storing (401 sinds 2 dec):

> "B en C parallel" — "Ja, doe maar 1 en 2 en zodat ik het haal binnen de credits"

(b) is deze module: Run A en B draaien weer, maar zonder xG kan poort 5 (twee methodes) niet
gehaald worden. In plaats van nul bets en nul meting rekent de run de **splitsmethode** door op
football-data.co.uk (uitslagen thuis/uit van het lopende seizoen), legt alles wat de lat haalt vast
in `data/shadow.jsonl` met `failed_gate = "meetstand"`, en markeert de sterkste `MAX_METEN_PER_RUN`
per run met `meten: true`. Stage 0 van de volgende run haalt voor die rijen de slotkoers op
(`closing.py capture --shadow`). **Er wordt niets in `picks.jsonl` gezet.**

    from scripts.meetstand import split_probs, shadow_row, mark_top

    probs, why = split_probs("Championship (ENG)", "Leeds", "Hull", date(2026, 12, 7))
    # probs is een model.MatchProbabilities met .grid, of None met de reden in `why`

    python3 scripts/meetstand.py selftest       # geen netwerk nodig behalve football-data.co.uk
    python3 scripts/meetstand.py demo --date 2026-12-07 --comp "La Liga (ESP)" --home Sevilla --away Malaga

Alleen de standaardbibliotheek.
"""

from __future__ import annotations

import argparse
import difflib
from datetime import date, datetime

try:
    from . import footballdata, model, teamnames
except ImportError:
    import footballdata     # type: ignore[no-redef]
    import model            # type: ignore[no-redef]
    import teamnames        # type: ignore[no-redef]

MEETSTAND_SINDS = date(2026, 12, 7)

# Eén methode in plaats van twee, dus een hogere lat dan de gewone (§0: 8,0 pp FULL). De vier
# punten erbovenop zijn niet gemeten maar gekozen: Run A stelde op 2 dec "een eigen hogere lat"
# voor zonder getal. Ze bepaalt alleen wat er in de schaduw komt, niet wat er wordt gespeeld.
LAT_PP = 12.0

# Per run maximaal zoveel rijen met een slotkoers. Twee runs per dag geeft ~10 per dag, ~16 credits
# per rij: ~160 credits per dag, ~3.900 tot eind december. Zie DEFAULT_RESERVE in closing.py.
MAX_METEN_PER_RUN = 3   # was 5; sinds 16 dec 2026 krijgt prijsjacht (prijsjacht.MAX_METEN_PER_RUN = 8) voorrang

MIN_HOME_AWAY = 4   # minstens zoveel thuis- én uitduels in het lopende seizoen


def _season_start(day: date) -> int:
    return day.year if day.month >= 7 else day.year - 1


def _parse_fd_date(s: str) -> date | None:
    for f in ("%d/%m/%Y", "%d/%m/%y", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, f).date()
        except ValueError:
            pass
    return None


def season_matches(competition: str, day: date) -> list | None:
    """Wedstrijden van het lopende seizoen vóór `day`, of None als de competitie niet gedekt is."""
    spec = footballdata.competition_spec(competition)
    if not spec:
        return None
    start = _season_start(day)
    if spec[0] == "main":
        ms = footballdata.fetch_division(spec[1], start, permanent=False)
    else:
        ms = footballdata.fetch_extra(spec[1], spec[2])
        # De extra bestanden bevatten alle seizoenen; kalenderjaarcompetities (SWE, NOR, USA, BRA)
        # heten "2026", herfst-voorjaar heet "2026/2027".
        cur = max(m.season for m in ms)
        ms = [m for m in ms if m.season == cur]
    out = []
    for m in ms:
        d = _parse_fd_date(m.date)
        if d and d < day:
            out.append(m)
    return out


def resolve(name: str, teams: list[str]) -> str | None:
    """Ploegnaam uit de daglijst bij een naam in de football-data-tabel, of None."""
    n = teamnames.norm(name)
    by = {teamnames.norm(t): t for t in teams}
    if n in by:
        return by[n]
    alias = teamnames.ALIASES.get(n)
    if alias in by:
        return by[alias]
    for t in teams:
        if teamnames.ALIASES.get(teamnames.norm(t)) == n:
            return t
    hits = [t for t in teams if teamnames.is_abbreviation(name, t)]
    if len(hits) == 1:
        return hits[0]
    # Eén naam is de andere plus een plaatsnaam. Toegevoegd 7 dec 2026 (Run B), en het is weer
    # dezelfde stille faalvorm als `footballdata.NAME_ALIASES` en het Serie B-id: The Odds API
    # noemt de Griekse ploegen "Panetolikos Agrinio" en "Atromitos Athens", football-data.co.uk
    # noemt ze "Panetolikos" en "Atromitos". De difflib-stap hieronder komt daar net niet aan:
    # de verhouding is 0,733 tegen de grens van 0,75. Gevolg zonder deze stap is GEEN foutmelding
    # maar "ploeg niet gevonden", en dat is onder de meetstand niet te onderscheiden van een
    # competitie die deze bron werkelijk niet dekt.
    hits = [t for t in teams if (w := teamnames.norm(t)) and (n.startswith(w + " ") or w.startswith(n + " "))]
    if len(hits) == 1:
        return hits[0]
    # Hetzelfde geval, maar met het extra woord VOORAAN of in het midden. De stap hierboven eist
    # dat de kortere naam een begin of een eind van de langere is, en dat is precies de helft van
    # de gevallen. Gevonden op 9 dec 2026 (Run B), op de Serie B-daglijst: The Odds API noemt
    # twee van de vijf duels "Hellas Verona" en "US Catanzaro 1929" waar football-data.co.uk
    # "Verona" en "Catanzaro" schrijft. Het extra woord staat daar vóór de plaatsnaam, dus geen
    # van de stappen hierboven pakte het en difflib bleef op 0,67 en 0,57 steken. Zonder deze
    # stap vielen twee van de acht duels van die dag uit de meting met de reden "ploeg niet
    # gevonden" — de stille faalvorm van het Serie B-id, want dat is onder de meetstand niet te
    # onderscheiden van een competitie die de bron werkelijk niet dekt.
    #
    # De regel is de woordverzameling, niet de tekst: alle woorden van de kortere naam komen in
    # de langere voor. Twee remmen, want anders koppelt "Celta B" aan elke ploeg met "celta"
    # erin: er moet precies één ploeg in de tabel passen, en de overlap moet minstens één woord
    # van vier tekens of langer bevatten (een losse "b", "fc" of "us" is geen naam).
    nw = set(n.split())
    hits = []
    for t in teams:
        tw = set(teamnames.norm(t).split())
        if not tw or not nw:
            continue
        gemeen = nw & tw
        if (tw <= nw or nw <= tw) and any(len(w) >= 4 for w in gemeen):
            hits.append(t)
    if len(hits) == 1:
        return hits[0]
    scored = sorted(((difflib.SequenceMatcher(None, n, teamnames.norm(t)).ratio(), t) for t in teams),
                    reverse=True)
    if scored and scored[0][0] >= 0.75 and (len(scored) == 1 or scored[0][0] - scored[1][0] >= 0.08):
        return scored[0][1]
    return None


def split_probs(competition: str, home: str, away: str, day: date):
    """(MatchProbabilities, reden) volgens de splitsmethode op het lopende seizoen tot `day`."""
    ms = season_matches(competition, day)
    if ms is None:
        return None, "competitie niet gedekt door football-data.co.uk"
    table = footballdata.season_table(ms)
    h, a = resolve(home, list(table)), resolve(away, list(table))
    if not h or not a:
        return None, f"ploeg niet gevonden in de stand ({home if not h else away})"
    th, ta = table[h], table[a]
    if min(th.home_played, ta.away_played) < MIN_HOME_AWAY:
        return None, f"te weinig thuis/uit-duels ({th.home_played}/{ta.away_played})"
    played = sum(t.home_played for t in table.values())
    league = model.LeagueContext(
        home_goals_per_match=sum(t.home_gf for t in table.values()) / played,
        away_goals_per_match=sum(t.away_gf for t in table.values()) / played,
        avg_xg_per_match=1.0)
    splits_h = model.TeamSplits(th.home_gf, th.home_ga, th.home_played,
                                th.away_gf, th.away_ga, th.away_played)
    splits_a = model.TeamSplits(ta.home_gf, ta.home_ga, ta.home_played,
                                ta.away_gf, ta.away_ga, ta.away_played)
    return model.analyze_match_from_splits(splits_h, splits_a, league=league), f"{h} – {a}"


def _fit_proxy(matches) -> tuple[float, float] | None:
    """Doelpunten ≈ a·(schoten naast/geblokt) + b·(schoten op doel), zonder constante."""
    sxx = sxy = syy = sxg = syg = 0.0
    n = 0
    for m in matches:
        if not (m.shots and m.sot):
            continue
        for sh, st, g in ((m.shots[0], m.sot[0], m.hg), (m.shots[1], m.sot[1], m.ag)):
            x, y = max(sh - st, 0), st
            sxx += x * x; sxy += x * y; syy += y * y; sxg += x * g; syg += y * g; n += 1
    det = sxx * syy - sxy * sxy
    if n < 200 or det <= 0:
        return None
    return (sxg * syy - syg * sxy) / det, (syg * sxx - sxg * sxy) / det


def xg_proxy_probs(competition: str, home: str, away: str, day: date):
    """(MatchProbabilities, reden) volgens de schoten-xG-methode — (c) van 6 dec 2026.

    xG-benadering per duel = a·(schoten − op doel) + b·(op doel), met a en b gefit op de doelpunten
    van het VORIGE seizoen. Per ploeg voor/tegen per duel, lopend seizoen geblend met het vorige
    (K = model.CREDIBILITY_K; promovendi krijgen het gemiddelde van de drie zwakste ploegen van
    vorig seizoen), en daarna dezelfde vermenigvuldiging als `model.match_lambdas`.

    Backtest op 11.284 duels in 18 competities, 2024/25 t/m 2026/27 (`runs/2026-12-06-backtest-
    gratis-route.md`): CLV loopt op met de edge (−2,3% bij 0–4 pp tot ±0% bij 16–25 pp). Er zit
    dus informatie in, maar geen voorsprong na marge. Alleen hoofdcompetities van
    football-data.co.uk: de extra bestanden hebben geen schoten.
    """
    spec = footballdata.competition_spec(competition)
    if not spec or spec[0] != "main":
        return None, "geen schoten bij football-data.co.uk voor deze competitie"
    start = _season_start(day)
    try:
        prev = footballdata.fetch_division(spec[1], start - 1)
    except Exception as exc:          # vorig seizoen niet beschikbaar
        return None, f"vorig seizoen niet op te halen ({type(exc).__name__})"
    cur = [m for m in (season_matches(competition, day) or []) if m.shots and m.sot]
    coef = _fit_proxy(prev)
    if not coef or len(cur) < 40:
        return None, "te weinig duels met schoten"

    def xg(sh, st):
        return coef[0] * max(sh - st, 0) + coef[1] * st

    def per_team(matches):
        acc: dict[str, list[float]] = {}
        for m in matches:
            if not (m.shots and m.sot):
                continue
            xh, xa = xg(m.shots[0], m.sot[0]), xg(m.shots[1], m.sot[1])
            for t, f, a in ((m.home, xh, xa), (m.away, xa, xh)):
                v = acc.setdefault(t, [0.0, 0.0, 0])
                v[0] += f; v[1] += a; v[2] += 1
        return acc
    pv, cv = per_team(prev), per_team(cur)
    prior = {t: (v[0] / v[2], v[1] / v[2]) for t, v in pv.items() if v[2]}
    worst = sorted(prior.values(), key=lambda fa: fa[0] - fa[1])[:3]
    promo = (sum(w[0] for w in worst) / 3, sum(w[1] for w in worst) / 3)
    k = model.CREDIBILITY_K

    def rate(t):
        pf, pa = prior.get(t, promo)
        f, a, n = cv.get(t, [0.0, 0.0, 0])
        return (f + k * pf) / (n + k), (a + k * pa) / (n + k)
    h, a = resolve(home, list(cv)), resolve(away, list(cv))
    if not h or not a:
        return None, f"ploeg niet gevonden ({home if not h else away})"
    avg = sum(rate(t)[0] for t in cv) / len(cv)
    prev_n = len(prev)
    lg_h = (sum(m.hg for m in cur) + 40 * sum(m.hg for m in prev) / prev_n) / (len(cur) + 40)
    lg_a = (sum(m.ag for m in cur) + 40 * sum(m.ag for m in prev) / prev_n) / (len(cur) + 40)
    fh, ah = rate(h)
    fa, aa = rate(a)
    lam_h = lg_h * (fh / avg) * (aa / avg)
    lam_a = lg_a * (fa / avg) * (ah / avg)
    grid = model.score_grid(lam_h, lam_a, model.DEFAULT_RHO)
    M = model.MAX_GOALS + 1
    ph = sum(grid[i][j] for i in range(M) for j in range(M) if i > j)
    pd = sum(grid[i][i] for i in range(M))
    po = sum(grid[i][j] for i in range(M) for j in range(M) if i + j > 2)
    pbt = sum(grid[i][j] for i in range(1, M) for j in range(1, M))
    return model.MatchProbabilities(lam_h, lam_a, ph, pd, 1 - ph - pd, po, pbt, grid), f"{h} – {a}"


def shadow_row(*, day: date, run: str, competition: str, home: str, away: str, kickoff: str,
               market_base: str, selection: str, odds: float, my_prob: float, data_tier: str,
               p_split: float | None = None, method: str = "schoten_xg", notes: str = "") -> dict:
    """Eén schaduwrij in de meetstandvorm: alle velden die `closing.py capture --shadow` nodig heeft."""
    slug = teamnames.norm(f"{home} {away} {selection}").replace(" ", "-")[:70]
    implied = 1 / odds
    return {
        "id": f"shadow-{day.isoformat()}-{run.lower()}-meet-{slug}",
        "date": day.isoformat(), "run": run.upper(), "competition": competition,
        "match": f"{home} – {away}", "home": home, "away": away, "kickoff": kickoff,
        "data_tier": data_tier, "market": f"{market_base} — {selection}",
        "market_base": market_base, "selection": selection,
        "odds": round(odds, 4), "implied_prob": round(implied, 4), "my_prob": round(my_prob, 4),
        "edge_pp": round((my_prob - implied) * 100, 2), "methode": method,
        **({"edge_xg": round((my_prob - implied) * 100, 2)} if method == "schoten_xg" else {}),
        **({"edge_split": round((p_split - implied) * 100, 2)} if p_split is not None else {}),
        "methods": 1, "failed_gate": "meetstand", "meten": False, "result": "pending",
        **({"notes": notes} if notes else {}),
    }


def mark_top(rows: list[dict], n: int = MAX_METEN_PER_RUN) -> list[dict]:
    """Zet `meten: true` op de n rijen met de hoogste selection_score (§1a). Max één per duel."""
    ranked = sorted(rows, key=lambda r: model.selection_score(r["edge_pp"], r["my_prob"],
                                                               r.get("data_tier", "FULL")), reverse=True)
    seen, out = set(), []
    for r in ranked:
        if r["match"] in seen:
            continue
        seen.add(r["match"])
        r["meten"] = True
        out.append(r)
        if len(out) == n:
            break
    return out


GELD_VANAF = date(2027, 1, 1)   # besluit van de gebruiker, 30 dec 2026: €1 per analysebet


def to_picks(rows: list[dict], *, captured_at: str, bron_van=None) -> tuple[list[dict], list[dict]]:
    """Splits de rijen van één run in (picks met inzet, rijen voor het schaduwlogboek).

    Draai dit NA `mark_top`. Vanaf `GELD_VANAF` worden de gemarkeerde rijen echte bets
    (`strategie = "analyse"`) en gaan alleen de andere naar `data/shadow.jsonl`; een selectie staat
    dus nooit in allebei. Vóór die datum komt alles ongewijzigd terug als schaduw.
    `bron_van(rij)` geeft de bookmaker van de beste odd, bijvoorbeeld "Pinnacle".
    """
    picks, rest = [], []
    for r in rows:
        if not r.get("meten") or r.get("methode") != "schoten_xg" or date.fromisoformat(r["date"]) < GELD_VANAF:
            rest.append(r)
            continue
        boek = bron_van(r) if bron_van else ""
        picks.append({
            "id": r["id"].replace("shadow-", "", 1).replace("-meet-", "-analyse-"),
            "run": r["run"], "run_date": r["date"], "kickoff": r["kickoff"], "competition": r["competition"],
            "home": r["home"], "away": r["away"], "market": r["market_base"], "selection": r["selection"],
            "odds": r["odds"], "odds_source": f"The Odds API ({boek})" if boek else "The Odds API (bookmaker niet herleidbaar)",
            "odds_captured_at": captured_at, "implied_prob": r["implied_prob"], "my_prob": r["my_prob"],
            "edge_pp": r["edge_pp"], "data_tier": r["data_tier"], "confidence": "Low",
            "prob_sources": ["Schoten op doel van football-data.co.uk, omgerekend naar verwachte doelpunten (meetstand.xg_proxy_probs)"],
            "shortlisted": True, "result": "pending", "settled_at": None, "strategie": "analyse",
            "notes": "Analysebet met inzet van 1 eenheid (€1)."
                     + (f" Tweede berekening (splits): {r['edge_split']:+.1f} pp." if r.get("edge_split") is not None else ""),
        })
    return picks, rest


def _selftest() -> int:
    fails = 0
    p, why = split_probs("La Liga (ESP)", "Sevilla", "Malaga", date(2026, 12, 7))
    print(f"Sevilla – Málaga: {why}; " + (f"1X2 {p.home:.3f}/{p.draw:.3f}/{p.away:.3f}, "
                                          f"lambda {p.lambda_home:.2f}-{p.lambda_away:.2f}" if p else "GEEN"))
    fails += p is None or not (0.99 < p.home + p.draw + p.away < 1.01)
    px, whyx = xg_proxy_probs("La Liga (ESP)", "Sevilla", "Malaga", date(2026, 12, 7))
    print(f"Sevilla – Málaga schoten-xG: {whyx}; " + (f"1X2 {px.home:.3f}/{px.draw:.3f}/{px.away:.3f}" if px else "GEEN"))
    fails += px is None or not (0.99 < px.home + px.draw + px.away < 1.01)
    p2, why2 = split_probs("Keuken Kampioen Divisie (NED)", "FC Dordrecht", "Vitesse", date(2026, 12, 7))
    print(f"Dordrecht – Vitesse: {why2}")
    fails += p2 is not None
    teams = ["Panetolikos", "Atromitos", "Panathinaikos", "AEK", "Aris"]
    for gegeven, verwacht in (("Panetolikos Agrinio", "Panetolikos"),
                              ("Atromitos Athens", "Atromitos"),
                              ("Panetolikos", "Panetolikos"),
                              ("Olympiakos Piraeus", None)):
        got = resolve(gegeven, teams)
        ok = got == verwacht
        fails += not ok
        print(f"resolve({gegeven!r}) -> {got!r} ({'goed' if ok else f'VERWACHT {verwacht!r}'})")
    # Het extra woord vooraan of in het midden (9 dec 2026, Serie B-daglijst). "Celta B" is de
    # rem: dat zou zonder de vier-tekens-eis aan "Celta Vigo" blijven hangen.
    serieb = ["Verona", "Catanzaro", "Avellino", "Cesena", "Virtus Entella", "Sudtirol", "Celta B"]
    for gegeven, verwacht in (("Hellas Verona", "Verona"),
                              ("US Catanzaro 1929", "Catanzaro"),
                              ("Virtus Entella", "Virtus Entella"),
                              ("Cesena FC", "Cesena"),
                              ("B", None),
                              ("FC", None)):
        got = resolve(gegeven, serieb)
        ok = got == verwacht
        fails += not ok
        print(f"resolve({gegeven!r}) -> {got!r} ({'goed' if ok else f'VERWACHT {verwacht!r}'})")
    rows = [shadow_row(day=date(2026, 12, 7), run="A", competition="X", home=f"H{i}", away=f"A{i}",
                       kickoff="2026-12-07T20:00:00Z", market_base="1X2", selection="1 (H wint)",
                       odds=2.0 + i / 10, my_prob=0.62, data_tier="FULL") for i in range(8)]
    top = mark_top(rows, 5)
    fails += len(top) != 5 or sum(r["meten"] for r in rows) != 5
    # Geld vanaf 1 jan 2027: gemarkeerd wordt een pick, de rest blijft schaduw, nooit allebei.
    try:
        from . import ledger
    except ImportError:
        import ledger       # type: ignore[no-redef]
    import json
    nieuw = [shadow_row(day=date(2027, 1, 1), run="A", competition="X", home=f"H{i}", away=f"A{i}",
                        kickoff="2027-01-01T20:00Z", market_base="1X2", selection="1 (H wint)", odds=2.0 + i / 10,
                        my_prob=0.70, data_tier="LIGHT", p_split=0.6) for i in range(5)]
    mark_top(nieuw)
    pk, rest = to_picks(nieuw, captured_at="2027-01-01T02:10:00Z", bron_van=lambda r: "Pinnacle")
    schema = json.loads((ledger.ROOT / "schema" / "pick.schema.json").read_text())
    keur = [f for q in pk for f in ledger.validate_pick(q, schema, q["id"]) + ledger.semantic_checks(q, q["id"])]
    oud, oudrest = to_picks(rows, captured_at="x")
    goed = len(pk) == 3 and len(rest) == 2 and not keur and not oud and len(oudrest) == 8 and ledger.ANALYSE_LAT_PP == LAT_PP
    fails += not goed
    print(f"analysebets met geld: {'goed' if goed else keur or 'FOUT'}")
    print(f"selftest: {'goed' if not fails else f'{fails} fout(en)'}")
    return 1 if fails else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("selftest")
    d = sub.add_parser("demo")
    d.add_argument("--date", required=True)
    d.add_argument("--comp", required=True)
    d.add_argument("--home", required=True)
    d.add_argument("--away", required=True)
    args = ap.parse_args()
    if args.cmd == "selftest":
        return _selftest()
    for lab, f in (("schoten-xG (c, selecteert)", xg_proxy_probs), ("splits (b, gelogd)", split_probs)):
        p, why = f(args.comp, args.home, args.away, date.fromisoformat(args.date))
        print(f"{lab:28} {why}")
        if p:
            print(f"{'':28} 1X2 {p.home:.3f} / {p.draw:.3f} / {p.away:.3f}   O2.5 {p.over_2_5:.3f}   "
                  f"BTTS {p.btts:.3f}   lambda {p.lambda_home:.2f}-{p.lambda_away:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
