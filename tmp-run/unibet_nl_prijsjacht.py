"""Prijsjacht met Unibet NL: hoe vaak geeft Unibet NL meer dan de eerlijke Pinnacle-prijs, en wat
was zo'n bet waard tegen de slotkoers?

Aanleiding (16 dec 2026): de gebruiker heeft accounts bij vrijwel alle Nederlandse bookmakers, maar
van die lijst staat alleen `unibet_nl` in The Odds API (regio eu). Dit is dus de enige Nederlandse
prijs die we kunnen meten.

Werkwijze per (competitie, speeldag):
  1. historische momentopname om 08:00 UTC, markten h2h + totals, regio eu   (20 credits)
  2. eerlijke kans = Pinnacle zonder marge (twee- of driewegs genormaliseerd)
  3. signaal als Unibet NL × eerlijke kans − 1 ≥ DREMPEL, koers 1,30–6,00, zelfde lijn
  4. voor elk aftraptijdstip met een signaal: momentopname 1 min vóór de aftrap (20 credits)
  5. CLV = Unibet-prijs × eerlijke Pinnacle-slotkans − 1

Plafond: 2.000 credits (besluit in het gesprek van 16 dec: runs staan stil, de credits verlopen op
1 januari, en `closing.DEFAULT_RESERVE` blijft ruim gehaald).

    python3 tmp-run/unibet_nl_prijsjacht.py     # schrijft tmp-run/unibet_nl_prijsjacht.json
"""
import json, math, statistics as S, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from scripts import oddsapi  # noqa: E402

CAP = 2000
DREMPEL = 0.02
LEAGUES = ["soccer_epl", "soccer_spain_la_liga", "soccer_italy_serie_a", "soccer_germany_bundesliga",
           "soccer_france_ligue_one", "soccer_netherlands_eredivisie", "soccer_efl_champ",
           "soccer_portugal_primeira_liga"]
DAGEN = ["2026-10-04", "2026-10-25", "2026-11-08", "2026-11-29", "2026-12-06"]   # zondagen
guard = oddsapi.CreditGuard(cap=CAP)


def hist(sk, ts):
    cost = 20
    guard.require(cost, sk)
    key = oddsapi._api_key()
    st, hd, body = oddsapi._get(f"{oddsapi.BASE}/historical/sports/{sk}/odds?apiKey={key}&date={ts}"
                                f"&regions=eu&markets=h2h,totals&oddsFormat=decimal")
    if st != 200:
        raise oddsapi.OddsApiError(f"HTTP {st}: {body[:120]}")
    rem = hd.get("x-requests-remaining")
    guard.record(oddsapi.OddsResponse(None, int(float(rem)) if rem else None, None,
                                      int(hd.get("x-requests-last", 0) or 0)), sk)
    return json.loads(body).get("data") or []


def prices(ev, book):
    """{(markt, uitkomst, lijn): prijs} voor één boek."""
    out = {}
    for b in ev.get("bookmakers", []):
        if b["key"] != book:
            continue
        for m in b["markets"]:
            for o in m["outcomes"]:
                out[(m["key"], o["name"], o.get("point"))] = o["price"]
    return out


def fair(pin, mk, name, point, ev):
    if mk == "h2h":
        grp = [(mk, ev["home_team"], None), (mk, "Draw", None), (mk, ev["away_team"], None)]
    else:
        grp = [(mk, "Over", point), (mk, "Under", point)]
    if any(g not in pin for g in grp):
        return None
    tot = sum(1 / pin[g] for g in grp)
    return (1 / pin[(mk, name, point)]) / tot


def main():
    signals, all_edges, n_events = [], [], 0
    for sk in LEAGUES:
        for dag in DAGEN:
            try:
                evs = hist(sk, f"{dag}T08:00:00Z")
            except oddsapi.BudgetExhausted:
                break
            except Exception as e:
                print(f"  {sk} {dag}: {e}")
                continue
            day0 = datetime.fromisoformat(dag + "T08:00:00+00:00")
            for ev in evs:
                ko = datetime.fromisoformat(ev["commence_time"].replace("Z", "+00:00"))
                if not (day0 < ko < day0 + timedelta(hours=20)):
                    continue
                pin, uni = prices(ev, "pinnacle"), prices(ev, "unibet_nl")
                if not pin or not uni:
                    continue
                n_events += 1
                for (mk, name, point), up in uni.items():
                    if (mk, name, point) not in pin:
                        continue
                    p = fair(pin, mk, name, point, ev)
                    if p is None:
                        continue
                    e = up * p - 1
                    all_edges.append(e)
                    if e >= DREMPEL and 1.30 <= up <= 6.0:
                        signals.append({"sk": sk, "ko": ev["commence_time"], "id": ev["id"],
                                        "match": f"{ev['home_team']} – {ev['away_team']}",
                                        "mk": mk, "name": name, "point": point, "uni": up,
                                        "edge": e, "home": ev["home_team"], "away": ev["away_team"]})
            print(f"  {sk:32} {dag}: tot nu {n_events} duels, {len(signals)} signalen, "
                  f"{guard.spent} credits", flush=True)
    # slotkoersen, per (competitie, aftrap) één momentopname
    slots = sorted({(s["sk"], s["ko"]) for s in signals})
    closes = {}
    for sk, ko in slots:
        ts = (datetime.fromisoformat(ko.replace("Z", "+00:00")) - timedelta(minutes=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
        try:
            closes[(sk, ko)] = {e["id"]: e for e in hist(sk, ts)}
        except oddsapi.BudgetExhausted:
            print("  plafond bereikt bij de slotkoersen")
            break
        except Exception as e:
            print(f"  slot {sk} {ko}: {e}")
    for s in signals:
        ev = closes.get((s["sk"], s["ko"]), {}).get(s["id"])
        if not ev:
            continue
        pin = prices(ev, "pinnacle")
        if (s["mk"], s["name"], s["point"]) in pin:
            p = fair(pin, s["mk"], s["name"], s["point"], ev)
            if p:
                s["clv"] = s["uni"] * p - 1
    got = [s for s in signals if "clv" in s]

    def summ(v):
        if len(v) < 2:
            return f"n={len(v)}"
        m = S.mean(v)
        return f"n={len(v):4}  gem. {m:+.2%}  t={m / (S.stdev(v) / math.sqrt(len(v))):+.1f}"
    print(f"\n{n_events} duels met Pinnacle én Unibet NL om 08:00 UTC; {len(all_edges)} vergelijkbare prijzen")
    print(f"  Unibet NL tegen eerlijke Pinnacle-prijs, alle uitkomsten: {summ(all_edges)}")
    print(f"  aandeel waar Unibet NL ≥ {DREMPEL:.0%} boven eerlijk zit: "
          f"{sum(e >= DREMPEL for e in all_edges) / max(len(all_edges), 1):.1%}")
    print(f"\nSIGNALEN (≥ {DREMPEL:.0%}, koers 1,30–6,00): {len(signals)}, met slotkoers: {len(got)}")
    print(f"  CLV tegen eerlijke Pinnacle-slot   {summ([s['clv'] for s in got])}")
    for mk in ("h2h", "totals"):
        print(f"    {mk:7} {summ([s['clv'] for s in got if s['mk'] == mk])}")
    print(f"  edge op het moment zelf (08:00)  {summ([s['edge'] for s in got])}")
    print(f"\n{guard.report()}")
    (ROOT / "tmp-run" / "unibet_nl_prijsjacht.json").write_text(
        json.dumps({"duels": n_events, "vergelijkbaar": len(all_edges), "signalen": signals,
                    "credits": guard.spent}, ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    main()
