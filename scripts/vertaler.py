#!/usr/bin/env python3
"""De vertaler: van Pinnacle-prijzen naar een eerlijke prijs op élke lijn en élke markt.

Gebouwd 16 dec 2026, op verzoek van de gebruiker ("Bouw je dan ook de vertaler?"), als onderdeel van
de nieuwe opzet: de markt is de basis, prijsjacht is de motor, en het Poisson-model van deze repo
voorspelt niet meer zelf maar **vertaalt**. Zie `runs/2026-12-16-bronnentest-en-keuzes.md`.

Het idee in drie stappen:

1. Neem de prijzen van Pinnacle die er zijn: 1X2, het hoofdtotaal (bijv. Over/Under 2.75) en zo
   mogelijk de hoofdhandicap. Haal de marge eruit.
2. Zoek de twee doelverwachtingen (λ thuis, λ uit) waarvan het scoregrid van `model.score_grid`
   precies die eerlijke prijzen oplevert. Voor kwart- en hele lijnen telt de push mee via
   `model.expected_return`: een eerlijke prijs heeft een verwachte uitbetaling van exact 1.
3. Met dat grid rekent `ev(...)` de verwachte waarde uit van élke prijs op élke lijn: een andere
   Asian Handicap, een ander totaal, BTTS, Draw No Bet, Double Chance. Ook waar Pinnacle die lijn
   zelf niet noteert.

Wat het NIET is: een kansbron in de zin van §2. Alles wat erin gaat zijn marktprijzen. Het is een
rekenhulp om marktprijzen op verschillende lijnen met elkaar te vergelijken.

    from scripts.vertaler import fit_event, ev
    fit = fit_event(event)              # één event uit een The Odds API-respons
    fit.ev("spreads", "home", -0.75, 2.10)  # verwachte waarde van 2.10 op thuis -0.75

    python3 scripts/vertaler.py selftest

Alleen de standaardbibliotheek.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field

try:
    from . import model
except ImportError:
    import model    # type: ignore[no-redef]

PINNACLE = "pinnacle"


def _book(event: dict, key: str) -> dict[str, list[dict]]:
    for b in event.get("bookmakers", []):
        if b["key"] == key:
            return {m["key"]: m["outcomes"] for m in b.get("markets", [])}
    return {}


def _devig(prices: list[float]) -> list[float] | None:
    if any(not p or p <= 1 for p in prices):
        return None
    inv = [1 / p for p in prices]
    s = sum(inv)
    return [x / s for x in inv]


@dataclass
class Fit:
    lam_home: float
    lam_away: float
    grid: list[list[float]]
    targets: int                      # aantal Pinnacle-prijzen waarop gefit is
    residual: float                   # wortel van de gemiddelde kwadratische fout (in kans/EV)
    used: list[str] = field(default_factory=list)

    # -------- kansen uit het grid
    def p(self, what: str) -> float:
        g, n = self.grid, len(self.grid)
        if what == "home":
            return sum(g[i][j] for i in range(n) for j in range(n) if i > j)
        if what == "draw":
            return sum(g[i][i] for i in range(n))
        if what == "away":
            return sum(g[i][j] for i in range(n) for j in range(n) if i < j)
        if what == "btts_yes":
            return sum(g[i][j] for i in range(1, n) for j in range(1, n))
        if what == "btts_no":
            return 1 - self.p("btts_yes")
        raise ValueError(what)

    def ev(self, market: str, side: str, point: float | None, price: float) -> float:
        """Verwachte winst per ingezette eenheid (0.02 = 2% boven eerlijk).

        market: h2h | spreads | totals | btts | draw_no_bet | double_chance
        side:   home|draw|away · home|away · over|under · yes|no · home|away · home_draw|away_draw|home_away
        point:  de lijn bij spreads/totals, vanuit `side` gezien; anders None
        """
        if market == "h2h":
            return price * self.p(side) - 1
        if market == "btts":
            return price * self.p("btts_" + side) - 1
        if market == "double_chance":
            a, b = {"home_draw": ("home", "draw"), "away_draw": ("away", "draw"),
                    "home_away": ("home", "away")}[side]
            return price * (self.p(a) + self.p(b)) - 1
        if market == "draw_no_bet":
            return model.expected_return(self.grid, 0.0, side, price) - 1
        if market == "spreads":
            return model.expected_return(self.grid, point, side, price) - 1
        if market == "totals":
            return model.expected_return(self.grid, point, side, price, totals=True) - 1
        raise ValueError(market)

    def fair_price(self, market: str, side: str, point: float | None = None) -> float:
        """De prijs waarbij `ev` precies 0 is (bisectie; EV stijgt monotoon met de prijs)."""
        lo, hi = 1.0001, 200.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if self.ev(market, side, point, mid) > 0:
                hi = mid
            else:
                lo = mid
        return (lo + hi) / 2


def _targets(event: dict) -> tuple[list, list[str]]:
    """Fitdoelen uit de Pinnacle-prijzen van één event: (soort, kant, lijn, eerlijke prijs)."""
    pin = _book(event, PINNACLE)
    home, away = event.get("home_team"), event.get("away_team")
    out, used = [], []
    h2h = {o["name"]: o["price"] for o in pin.get("h2h", [])}
    f = _devig([h2h.get(home), h2h.get("Draw"), h2h.get(away)])
    if f:
        out += [("h2h", "home", None, f[0]), ("h2h", "draw", None, f[1]), ("h2h", "away", None, f[2])]
        used.append("1X2")
    tot = pin.get("totals", [])
    for pt in sorted({o.get("point") for o in tot if o.get("point") is not None}):
        ov = next((o["price"] for o in tot if o["name"] == "Over" and o.get("point") == pt), None)
        un = next((o["price"] for o in tot if o["name"] == "Under" and o.get("point") == pt), None)
        d = _devig([ov, un])
        if d:
            # eerlijke PRIJS (niet kans) — bij kwart- en hele lijnen is dat de juiste grootheid
            out += [("totals", "over", pt, 1 / d[0]), ("totals", "under", pt, 1 / d[1])]
            used.append(f"O/U {pt:g}")
    spr = pin.get("spreads", [])
    hs = next((o for o in spr if o["name"] == home), None)
    as_ = next((o for o in spr if o["name"] == away), None)
    if hs and as_ and abs(hs.get("point", 0) + as_.get("point", 0)) < 1e-9:
        d = _devig([hs["price"], as_["price"]])
        if d:
            out += [("spreads", "home", hs["point"], 1 / d[0]), ("spreads", "away", as_["point"], 1 / d[1])]
            used.append(f"AH {hs['point']:+g}")
    return out, used


def _loss(lh: float, la: float, targets: list) -> float:
    g = model.score_grid(lh, la, model.DEFAULT_RHO)
    fit = Fit(lh, la, g, 0, 0.0)
    err = 0.0
    for kind, side, pt, val in targets:
        if kind == "h2h":
            err += (fit.p(side) - val) ** 2
        else:
            err += fit.ev(kind, side, pt, val) ** 2       # eerlijke prijs ⇒ EV = 0
    return err


def fit_event(event: dict) -> Fit | None:
    """Fit λ thuis/uit op de Pinnacle-prijzen van één event, of None zonder Pinnacle-1X2."""
    targets, used = _targets(event)
    if not any(t[0] == "h2h" for t in targets):
        return None
    # Nelder-Mead in twee dimensies, start op een gangbaar duel
    pts = [(1.4, 1.1), (1.8, 1.1), (1.4, 1.5)]
    clamp = lambda p: (min(max(p[0], 0.05), 6.0), min(max(p[1], 0.05), 6.0))  # noqa: E731
    vals = [_loss(*p, targets) for p in pts]
    for _ in range(200):
        order = sorted(range(3), key=lambda i: vals[i])
        pts, vals = [pts[i] for i in order], [vals[i] for i in order]
        if vals[2] - vals[0] < 1e-12:
            break
        cx, cy = (pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2
        r = clamp((2 * cx - pts[2][0], 2 * cy - pts[2][1]))
        fr = _loss(*r, targets)
        if fr < vals[0]:
            e = clamp((3 * cx - 2 * pts[2][0], 3 * cy - 2 * pts[2][1]))
            fe = _loss(*e, targets)
            pts[2], vals[2] = (e, fe) if fe < fr else (r, fr)
        elif fr < vals[1]:
            pts[2], vals[2] = r, fr
        else:
            c = clamp(((cx + pts[2][0]) / 2, (cy + pts[2][1]) / 2))
            fc = _loss(*c, targets)
            if fc < vals[2]:
                pts[2], vals[2] = c, fc
            else:
                pts = [pts[0]] + [clamp(((pts[0][0] + p[0]) / 2, (pts[0][1] + p[1]) / 2)) for p in pts[1:]]
                vals = [vals[0]] + [_loss(*p, targets) for p in pts[1:]]
    best = min(range(3), key=lambda i: vals[i])
    lh, la = pts[best]
    return Fit(lh, la, model.score_grid(lh, la, model.DEFAULT_RHO), len(targets),
               (vals[best] / len(targets)) ** 0.5, used)


def _selftest() -> int:
    # Een duel met bekende λ: maak er "Pinnacle-prijzen" van met 3% marge en kijk of de fit ze terugvindt.
    lh, la = 1.65, 0.95
    g = model.score_grid(lh, la, model.DEFAULT_RHO)
    true = Fit(lh, la, g, 0, 0.0)
    m = 1.03
    ev = {"home_team": "H", "away_team": "A", "bookmakers": [{"key": "pinnacle", "markets": [
        {"key": "h2h", "outcomes": [{"name": "H", "price": 1 / (true.p("home") * m)},
                                    {"name": "Draw", "price": 1 / (true.p("draw") * m)},
                                    {"name": "A", "price": 1 / (true.p("away") * m)}]},
        {"key": "totals", "outcomes": [
            {"name": "Over", "point": 2.5, "price": true.fair_price("totals", "over", 2.5) / m},
            {"name": "Under", "point": 2.5, "price": true.fair_price("totals", "under", 2.5) / m}]},
    ]}]}
    fit = fit_event(ev)
    fails = 0
    print(f"λ terug: {fit.lam_home:.3f}/{fit.lam_away:.3f} (waar: {lh}/{la}), fout {fit.residual:.5f}, op {fit.used}")
    fails += abs(fit.lam_home - lh) > 0.03 or abs(fit.lam_away - la) > 0.03
    # een lijn die NIET in de fit zat: AH -0.75 thuis
    fp_true, fp_fit = true.fair_price("spreads", "home", -0.75), fit.fair_price("spreads", "home", -0.75)
    print(f"AH -0.75 thuis: eerlijke prijs {fp_fit:.3f} (waar {fp_true:.3f})")
    fails += abs(fp_true - fp_fit) > 0.02
    # ev op de eerlijke prijs is 0
    fails += abs(fit.ev("totals", "over", 3.25, fit.fair_price("totals", "over", 3.25))) > 1e-6
    print(f"selftest: {'goed' if not fails else f'{fails} fout(en)'}")
    return 1 if fails else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=["selftest"])
    ap.parse_args()
    return _selftest()


if __name__ == "__main__":
    raise SystemExit(main())
