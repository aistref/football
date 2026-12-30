#!/usr/bin/env python3
"""Prijsjacht: waar biedt een Nederlandse bookmaker meer dan de eerlijke prijs?

Gebouwd 16 dec 2026 op verzoek van de gebruiker, na de eerste meting met Unibet NL
(`runs/2026-12-16-prijsjacht-unibet-nl.md`: 44 signalen ≥ 2% boven de eerlijke Pinnacle-prijs,
CLV +2,8%, t = 3,1, oplopend met de edge). Geen eigen voorspelling: de eerlijke prijs komt van
Pinnacle zonder marge, en waar Pinnacle de lijn zelf niet noteert van `vertaler.py`.

**Welke bookmakers.** Van de Nederlandse bookmakers van de gebruiker staat alleen `unibet_nl` in
The Odds API. Volgens de gebruiker (16 dec 2026) lopen **Betcity, Hommerson en Oranje Casino** vrijwel
gelijk met Unibet, en lopen **Holland Casino, bet365, Circus en Toto** er vaker van weg. Dat is een
waarneming van de gebruiker, niet gemeten (die boeken zitten niet in de API). Een signaal bij Unibet
NL is dus waarschijnlijk ook bij die drie te halen; bij de andere vier moet je zelf kijken.

    from scripts.prijsjacht import signals
    for s in signals(event):          # één event uit een The Odds API-respons, regio eu
        print(s["selection"], s["price"], f"{s['ev']:+.1%}", s["bron_eerlijk"])

    python3 scripts/prijsjacht.py scan --file odds.json    # een opgeslagen respons doorlopen
    python3 scripts/prijsjacht.py selftest

Alleen de standaardbibliotheek.
"""

from __future__ import annotations

import argparse
import json

try:
    from . import vertaler
except ImportError:
    import vertaler     # type: ignore[no-redef]

BOOKS = ("unibet_nl",)
MIN_EV = 0.02                 # 2% boven eerlijk: de drempel van de meting van 16 dec 2026
ODDS_BAND = (1.30, 6.00)
MAX_RESIDUAL = 0.02           # vertaler die Pinnacle zelf niet goed nabootst: niet gebruiken

MARKET_BASE = {"h2h": "1X2", "spreads": "Asian Handicap", "totals": "Over/Under",
               "btts": "BTTS", "draw_no_bet": "Draw No Bet", "double_chance": "Double Chance"}


def _side(market: str, name: str, home: str, away: str) -> str | None:
    if market in ("h2h", "spreads", "draw_no_bet"):
        return {home: "home", away: "away", "Draw": "draw"}.get(name)
    if market == "totals":
        return name.lower() if name in ("Over", "Under") else None
    if market == "btts":
        return {"Yes": "yes", "No": "no"}.get(name)
    if market == "double_chance":
        return {f"{home} or Draw": "home_draw", f"{away} or Draw": "away_draw",
                f"{home} or {away}": "home_away"}.get(name)
    return None


def selection_text(market: str, side: str, point, home: str, away: str) -> str:
    """In de vorm die `closing.parse_selection` leest, zodat de slotkoers later op te halen is."""
    if market == "h2h":
        return {"home": f"1 ({home} wint)", "draw": "X (gelijkspel)", "away": f"2 ({away} wint)"}[side]
    if market == "totals":
        return f"{side.capitalize()} {point:g}"
    if market == "spreads":
        return f"{home if side == 'home' else away} {point:+g}"
    if market == "btts":
        return "Beide ploegen scoren — " + ("ja" if side == "yes" else "nee")
    if market == "draw_no_bet":
        return f"DNB — {home if side == 'home' else away}"
    if market == "double_chance":
        return {"home_draw": f"1X — {home} of gelijkspel", "away_draw": f"X2 — {away} of gelijkspel",
                "home_away": f"12 — {home} of {away}"}[side]
    raise ValueError(market)


def _pinnacle_direct(event: dict, market: str, side: str, point, price: float) -> float | None:
    """EV tegen Pinnacle zelf als die exact deze markt en lijn noteert, anders None."""
    pin = vertaler._book(event, vertaler.PINNACLE).get(market)
    if not pin:
        return None
    home, away = event["home_team"], event["away_team"]
    if market in ("h2h", "double_chance"):
        names = ([home, "Draw", away] if market == "h2h" else
                 [f"{home} or Draw", f"{away} or Draw", f"{home} or {away}"])
        by = {o["name"]: o["price"] for o in pin}
        f = vertaler._devig([by.get(n) for n in names])
        if not f:
            return None
        if market == "double_chance":
            f = [x * 2 for x in f]       # drie overlappende uitkomsten tellen op tot 2
        idx = {"home": 0, "draw": 1, "away": 2, "home_draw": 0, "away_draw": 1, "home_away": 2}[side]
        return price * f[idx] - 1
    if market in ("btts", "draw_no_bet"):
        names = ["Yes", "No"] if market == "btts" else [home, away]
        by = {o["name"]: o["price"] for o in pin}
        f = vertaler._devig([by.get(n) for n in names])
        if not f:
            return None
        return price * f[0 if side in ("yes", "home") else 1] - 1
    # spreads/totals: zelfde lijn aan beide kanten
    if market == "totals":
        a = next((o["price"] for o in pin if o["name"] == "Over" and o.get("point") == point), None)
        b = next((o["price"] for o in pin if o["name"] == "Under" and o.get("point") == point), None)
        ours = 0 if side == "over" else 1
    else:
        mine = home if side == "home" else away
        other = away if side == "home" else home
        a = next((o["price"] for o in pin if o["name"] == mine and o.get("point") == point), None)
        b = next((o["price"] for o in pin if o["name"] == other and o.get("point") == -point), None)
        ours = 0
    f = vertaler._devig([a, b])
    if not f:
        return None
    # een eerlijke prijs op een kwart- of hele lijn: gebruik prijsverhouding (push valt weg)
    return price / (1 / f[ours]) - 1


def signals(event: dict, books=BOOKS, min_ev: float = MIN_EV) -> list[dict]:
    """Alle uitkomsten waar een van `books` minstens `min_ev` boven de eerlijke prijs zit."""
    fit = vertaler.fit_event(event)
    home, away = event.get("home_team"), event.get("away_team")
    out = []
    for b in event.get("bookmakers", []):
        if b["key"] not in books:
            continue
        for m in b.get("markets", []):
            mk = m["key"]
            if mk not in MARKET_BASE:
                continue
            for o in m["outcomes"]:
                side = _side(mk, o["name"], home, away)
                price, point = o["price"], o.get("point")
                if not side or not (ODDS_BAND[0] <= price <= ODDS_BAND[1]):
                    continue
                ev = _pinnacle_direct(event, mk, side, point, price)
                bron = "Pinnacle"
                if ev is None:
                    if not fit or fit.residual > MAX_RESIDUAL:
                        continue
                    ev, bron = fit.ev(mk, side, point, price), "vertaler"
                if ev >= min_ev:
                    out.append({"book": b["key"], "market": mk, "market_base": MARKET_BASE[mk],
                                "side": side, "point": point, "price": price, "ev": round(ev, 4),
                                "my_prob": round((ev + 1) / price, 4), "bron_eerlijk": bron,
                                "selection": selection_text(mk, side, point, home, away),
                                "home": home, "away": away, "kickoff": event.get("commence_time"),
                                "event_id": event.get("id")})
    return sorted(out, key=lambda s: -s["ev"])


def best_per_event(sigs: list[dict]) -> list[dict]:
    """Hoogstens één signaal per duel (de hoogste EV), zoals §1 voor elke bet eist."""
    seen, out = set(), []
    for s in sorted(sigs, key=lambda s: -s["ev"]):
        if s["event_id"] in seen:
            continue
        seen.add(s["event_id"])
        out.append(s)
    return out


# Per run hoogstens zoveel prijsjachtrijen met een slotkoers (`meten: true`). Prijsjacht is sinds
# 16 dec 2026 het hoofdexperiment van de meetstand; schoten-xG gaat daarom terug naar
# `meetstand.MAX_METEN_PER_RUN` = 3. Een 1X2-rij kost ~11 credits slotkoers, een totaal ~21.
MAX_METEN_PER_RUN = 8


def shadow_rows(sigs: list[dict], *, day, run: str, competition: str) -> list[dict]:
    """Schaduwrijen in de meetstandvorm (`meetstand.shadow_row`), max. één per duel."""
    try:
        from . import meetstand
    except ImportError:
        import meetstand    # type: ignore[no-redef]
    rows = []
    for s in best_per_event(sigs):
        r = meetstand.shadow_row(day=day, run=run, competition=competition, home=s["home"],
                                 away=s["away"], kickoff=s["kickoff"], market_base=s["market_base"],
                                 selection=s["selection"], odds=s["price"], my_prob=s["my_prob"],
                                 data_tier="FULL", method="prijsjacht",
                                 notes=f"{s['book']} {s['ev']:+.1%} boven eerlijk ({s['bron_eerlijk']})")
        r["id"] = r["id"].replace("-meet-", "-prijs-")
        r["book"], r["ev"], r["bron_eerlijk"] = s["book"], s["ev"], s["bron_eerlijk"]
        rows.append(r)
    return rows


def mark_top(rows: list[dict], n: int = MAX_METEN_PER_RUN) -> list[dict]:
    """`meten: true` op de n rijen met de hoogste EV."""
    top = sorted(rows, key=lambda r: -r["ev"])[:n]
    for r in top:
        r["meten"] = True
    return top


# ------------------------------------------------------------------ echte bets
#
# Besluit van de gebruiker, 16 dec 2026: *"Direct. Dat wil ik. Zodat we in het restant van december
# gaan testen met echte bets."* De sterkste prijsjachtsignalen worden echte picks, met een vaste
# inzet van 1 eenheid (wat een eenheid in euro is, bepaalt de gebruiker zelf; voorstel 1% van het
# testbudget). De rest blijft schaduw met slotkoersmeting, zoals in regel 10–13 van de meetstand.

BETS_PER_RUN = 3          # maximaal 6 per dag over Run A en Run B
MAX_UUR = 36              # alleen duels die binnen 36 uur na het meten beginnen
INZET_EENHEDEN = 1.0
EURO_VANAF_2027 = 1.0     # besluit van de gebruiker, 30 dec 2026: €1 per bet, voor prijs én analyse
EURO_IN_2026 = 5.0        # testbudget €500, eenheid 1% (besluit van de gebruiker, 16 dec 2026)


def eenheid_euro(dag) -> float:
    """Wat één eenheid waard is op een rundag (date of "YYYY-MM-DD"). Oude bets houden hun €5."""
    return EURO_VANAF_2027 if str(dag)[:10] >= "2027-01-01" else EURO_IN_2026


CLUSTER_ADVIES = ("Ook te zetten bij Betcity, Hommerson en Oranje Casino (lopen meestal gelijk met "
                  "Unibet, volgens de gebruiker). Bij Holland Casino, bet365, Circus en Toto zelf de "
                  "prijs vergelijken. Prijs gemeten om {tijd}; hij kan sindsdien bewogen zijn.")


def to_picks(sigs: list[dict], *, day, run: str, competition_of, captured_at: str,
             n: int = BETS_PER_RUN) -> list[dict]:
    """De n sterkste signalen (max. één per duel) als picks in de vorm van `schema/pick.schema.json`.

    `competition_of(signal)` geeft de competitienaam zoals de runlijst hem schrijft.
    """
    try:
        from . import teamnames
    except ImportError:
        import teamnames    # type: ignore[no-redef]
    from datetime import datetime, timedelta
    t0 = datetime.fromisoformat(captured_at.replace("Z", "+00:00"))
    # Alleen het inzetvenster: een prijs voor een duel over twee weken beweegt nog alle kanten op en
    # is geen bet van vandaag. 36 uur dekt vandaag en morgen vanaf een nachtelijke run.
    binnen = [s for s in best_per_event(sigs)
              if t0 < datetime.fromisoformat(s["kickoff"].replace("Z", "+00:00")) <= t0 + timedelta(hours=MAX_UUR)]
    out = []
    for s in binnen[:n]:
        comp = competition_of(s)
        implied = round(1 / s["price"], 4)
        my_prob = s["my_prob"]
        slug = teamnames.norm(f"{comp} {s['home']} {s['away']} {s['selection']}").replace(" ", "-")[:110]
        out.append({
            "id": f"{day.isoformat()}-prijsjacht-{slug}",
            "run": run.upper(), "run_date": day.isoformat(), "kickoff": s["kickoff"],
            "competition": comp, "home": s["home"], "away": s["away"],
            "market": s["market_base"], "selection": s["selection"], "odds": s["price"],
            "odds_source": f"The Odds API ({'Unibet NL' if s['book'] == 'unibet_nl' else s['book']})",
            "odds_captured_at": captured_at, "implied_prob": implied, "my_prob": my_prob,
            "edge_pp": round((my_prob - implied) * 100, 2), "data_tier": "FULL", "confidence": "Medium",
            "prob_sources": [f"Eerlijke prijs: {'Pinnacle zonder marge' if s['bron_eerlijk'] == 'Pinnacle' else 'scripts/vertaler.py op Pinnacle-prijzen'}"
                             " (prijsjacht, geen eigen voorspelling; §2 uitzondering prijsjacht)"],
            "shortlisted": True, "result": "pending", "settled_at": None,
            "strategie": "prijsjacht", "ev": s["ev"], "book": s["book"], "bron_eerlijk": s["bron_eerlijk"],
            "notes": (f"Prijsjacht: {s['book']} {s['price']:.2f} is {s['ev']:+.1%} boven eerlijk "
                      f"({s['bron_eerlijk']}). Inzet {INZET_EENHEDEN:g} eenheid (€{INZET_EENHEDEN * eenheid_euro(day):g}). "
                      + CLUSTER_ADVIES.format(tijd=captured_at)),
        })
    return out


def _selftest() -> int:
    ev = {"id": "x", "home_team": "H", "away_team": "A", "commence_time": "2026-12-20T15:00:00Z",
          "bookmakers": [
              {"key": "pinnacle", "markets": [
                  {"key": "h2h", "outcomes": [{"name": "H", "price": 2.00}, {"name": "Draw", "price": 3.60},
                                              {"name": "A", "price": 3.90}]},
                  {"key": "totals", "outcomes": [{"name": "Over", "point": 2.5, "price": 1.95},
                                                 {"name": "Under", "point": 2.5, "price": 1.95}]}]},
              {"key": "unibet_nl", "markets": [
                  {"key": "h2h", "outcomes": [{"name": "H", "price": 2.15}, {"name": "Draw", "price": 3.30},
                                              {"name": "A", "price": 3.50}]},
                  {"key": "spreads", "outcomes": [{"name": "H", "point": -0.75, "price": 2.60},
                                                  {"name": "A", "point": 0.75, "price": 1.45}]}]}]}
    s = signals(ev)
    for x in s:
        print(f"  {x['selection']:28} {x['price']:.2f}  EV {x['ev']:+.1%}  ({x['bron_eerlijk']})")
    fails = 0
    fails += not any(x["selection"] == "1 (H wint)" and x["bron_eerlijk"] == "Pinnacle" for x in s)
    fails += not any(x["market"] == "spreads" and x["bron_eerlijk"] == "vertaler" for x in s)
    fails += any(x["selection"] == "2 (A wint)" for x in s)
    from datetime import date
    rows = shadow_rows(s, day=date(2026, 12, 20), run="A", competition="Test")
    top = mark_top(rows)
    fails += len(rows) != 1 or not top[0]["meten"] or top[0]["methode"] != "prijsjacht"
    try:
        from . import ledger
    except ImportError:
        import ledger    # type: ignore[no-redef]
    picks = to_picks(s, day=date(2026, 12, 20), run="A", competition_of=lambda x: "Test (TST)",
                     captured_at="2026-12-20T03:00:00+00:00")
    schema = json.loads(ledger.SCHEMA.read_text())
    errs = [e for p in picks for e in ledger.validate_pick(p, schema, "test") + ledger.semantic_checks(p, "test")]
    for e in errs:
        print("  ", e)
    fails += bool(errs) or len(picks) != 1
    print(f"selftest: {'goed' if not fails else f'{fails} fout(en)'}")
    return 1 if fails else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("selftest")
    sc = sub.add_parser("scan")
    sc.add_argument("--file", required=True, help="JSON-lijst van events (The Odds API, regio eu)")
    sc.add_argument("--min-ev", type=float, default=MIN_EV)
    args = ap.parse_args()
    if args.cmd == "selftest":
        return _selftest()
    events = json.load(open(args.file))
    alle = [s for e in events for s in signals(e, min_ev=args.min_ev)]
    best = best_per_event(alle)
    print(f"{len(events)} duels, {len(alle)} signalen, {len(best)} na max. één per duel")
    for s in best:
        print(f"  {s['kickoff'][:16]}  {s['home']} – {s['away']}: {s['selection']} @ {s['price']:.2f}  "
              f"EV {s['ev']:+.1%}  ({s['bron_eerlijk']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
