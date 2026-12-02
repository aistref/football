#!/usr/bin/env python3
"""Klopt de vórm van de uitslagenverdeling, en niet alleen wie er wint?

`calibration.py` meet of `my_prob` scheef staat op de 1X2-uitkomsten. `ledger.py` en `shadow.py`
meten of de bets winnen. Geen van drieën beantwoordt de vraag die op 19 sep 2026 door de gebruiker
werd gesteld, en die vraag ging over de handicapmarkt:

    "Je bet voor Barcelona (en Bayern gisteren) verraadt eigenlijk de manier waarop je naar
     voetbal kijkt. Op dit moment zijn Barcelona en Bayern echt niet te stoppen. Je hebt meerdere
     handicap-bets voorgesteld. Ik heb het idee dat je rekenmodel nog te simpel is: niet wat valt
     er te halen uit alle markten rondom zo'n wedstrijd, maar gewoon 'de historische kans op een
     monsterscore is laag'."

Dat is een toetsbare bewering, en ze bleek te kloppen. De routine bouwt uit twee lambdas een
scoregrid met ónafhankelijke Poisson-verdelingen (plus de Dixon-Coles-correctie, die alleen de
lage standen bijstelt). Onafhankelijkheid betekent dat een sterke ploeg tegen een zwakke niet
"doorloopt": het grid kent geen wedstrijdverloop waarin de ene ploeg wordt vastgezet. Gemeten over
671 wedstrijden met een opgeslagen lambdapaar én een uitslag:

    alle wedstrijden          voorspeld   werkelijk
    wint met 3 of meer            17.4%       19.5%   (+2.2 pp)
    wint met 4 of meer             6.6%        8.9%   (+2.3 pp)

    duidelijke favoriet (lambda-ratio >= 1.8, n=155)
    favoriet wint                 65.5%       73.5%   (+8.0 pp)
    favoriet wint met 3+          24.1%       29.0%   (+4.9 pp)
    favoriet wint met 4+          11.6%       17.4%   (+5.8 pp)

Het TOTAAL aantal doelpunten klopt wél (0-1 doelpunten 19.8% voorspeld tegen 19.5% werkelijk;
6 of meer 9.7% tegen 8.2%). Het model weet dus prima hoeveel er gescoord wordt — het weet niet hoe
scheef die doelpunten verdeeld raken zodra één ploeg veel sterker is. Dat is precies waarom er
handicapbets op de underdog uit kwamen: `Sevilla +2.5` tegen Barcelona stond op een modelkans van
77.6% tegen 58.5% bij de markt, en dat hele verschil zit in de staart van de margeverdeling.

LET OP BIJ HET LEZEN — de lambdas in `data/run-state/` van vóór 19 sep 2026 zijn berekend met
`shrink = 0.80`. Die parameter is op die datum op 1.00 gezet (§0, §6e) en dat verbreedt het
lambdaverschil met mediaan factor 1.15, wat op zichzelf al ongeveer tweederde van het gat bij "3 of
meer" en veertig procent van het gat bij "4 of meer" dicht. Een tweede correctie bovenop die eerste
is daarom NIET ingevoerd: dat zou dezelfde dubbeltelling zijn waar het openstaande punt over
`early_season_uplift` voor waarschuwt. Wat dit script doet is de vraag meetbaar houden, zodat ze
over enkele weken op lambdas van ná de overstap opnieuw te beantwoorden is.

    python3 scripts/margins.py stats
    python3 scripts/margins.py stats --since 2026-09-20     # alleen shrink=1.00-runs
    python3 scripts/margins.py stats --min-ratio 2.0

Alleen de standaardbibliotheek plus `scripts/model.py` en `scripts/settling.py`.
"""

from __future__ import annotations

import argparse
import collections
import json
import math
from datetime import date, timedelta
from pathlib import Path

try:
    from . import model, settling
except ImportError:
    import model          # type: ignore[no-redef]
    import settling       # type: ignore[no-redef]

ROOT = Path(__file__).resolve().parent.parent
STATE_DIR = ROOT / "data" / "run-state"

# Vanaf welk lambdaverschil een duel "een duidelijke favoriet" heet. 1.8 is geen gemeten optimum
# maar de waarde waarbij de bak groot genoeg blijft om iets te zien (155 van 671 wedstrijden).
DEFAULT_MIN_RATIO = 1.8


def load_matches(since: str | None = None, until: str | None = None) -> list[dict]:
    """Elke wedstrijd uit `data/run-state/` met een opgeslagen lambdapaar, ontdubbeld over runs."""
    seen: dict[tuple[str, str], dict] = {}
    for path in sorted(STATE_DIR.glob("*.json")):
        try:
            state = json.loads(path.read_text())
        except Exception:
            continue
        day = state.get("date")
        if not day or (since and day < since) or (until and day > until):
            continue
        for comp, block in (state.get("competitions") or {}).items():
            if not isinstance(block, dict):
                continue
            for m in block.get("matches") or []:
                if not isinstance(m, dict):
                    continue
                lam = (m.get("lambdas") or {}).get("xg")
                naam = m.get("match") or ""
                if not lam or len(lam) != 2 or " – " not in naam:
                    continue
                seen[(day, naam)] = {"date": day, "match": naam, "competition": comp,
                                     "tier": m.get("tier"), "lam": lam,
                                     # Weggeschreven eindstand, als een eerdere run hem al had
                                     # (zie `attach_results`). Vorm: "2-1".
                                     "eindstand": m.get("eindstand"),
                                     "_state_path": str(path)}
    return list(seen.values())


def _parse_score(raw: str) -> tuple[int, int] | None:
    """`"2-1"` -> `(2, 1)`; None zodra het geen twee gehele getallen zijn."""
    try:
        hg, ag = [int(x) for x in str(raw).replace("−", "-").split("-")]
    except Exception:
        return None
    return hg, ag


def _persist_scores(gevonden: dict[str, dict[str, str]]) -> int:
    """Schrijf gevonden eindstanden weg in `data/run-state/`, naast de lambdas.

    Toegevoegd 2 dec 2026 (Run B), naar aanleiding van bevinding 3 van Run A van diezelfde dag.
    Op 1 december rekenden `stats`, `goalbias` en `gridfit.py measure` over 2712 duels; op
    2 december gaven ze alle drie **nul**, met als enige toelichting "2834 wedstrijd(en) zonder
    bruikbare eindstand overgeslagen". Er was niets verloren — Fotmob gaf HTTP 401, en deze drie
    halen de eindstand van élke oude wedstrijd élke run opnieuw op via `settling.DayIndex`.

    `calibration.py settle` doet het andersom en schrijft `won` wég in `data/calibration.jsonl`;
    daarom bleef die reeks op 2 december wél leesbaar (10.005 uitkomsten) en deze niet. Dit is
    dezelfde correctie voor deze drie, op de plek die §6b-5f zelf aanwijst: de eindstand hoort bij
    de lambdas waarmee hij vergeleken wordt.

    Wat dit NIET doet: het haalt geen uitslag van vóór vandaag terug. Een eindstand die nooit is
    weggeschreven en nu niet op te halen is, blijft weg. De reeks wordt pas robuust naarmate hij
    vooruit groeit — en dat is de reden dat dit meteen is gedaan en niet is uitgesteld tot de
    storing voorbij is.

    Alleen aanvullen, nooit overschrijven: een al weggeschreven eindstand is de stand waarmee
    eerdere metingen zijn gedaan, en die met terugwerkende kracht wijzigen zou dezelfde fout zijn
    als een gepubliceerd dagrapport opnieuw renderen (§6c).
    """
    weg = 0
    for pad, per_match in gevonden.items():
        try:
            state = json.loads(Path(pad).read_text())
        except Exception:
            continue
        geraakt = False
        for block in (state.get("competitions") or {}).values():
            if not isinstance(block, dict):
                continue
            for m in block.get("matches") or []:
                if not isinstance(m, dict) or m.get("eindstand"):
                    continue
                score = per_match.get(m.get("match") or "")
                if score:
                    m["eindstand"] = score
                    geraakt = True
                    weg += 1
        if geraakt:
            Path(pad).write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
    return weg


def attach_results(rows: list[dict], *, persist: bool = True) -> tuple[list[dict], int]:
    """Werkelijke eindstanden erbij: eerst de weggeschreven stand, dan de bron.

    Een duel waarvan de eindstand al in `data/run-state/` staat kost geen enkel verzoek. Alleen
    voor de rest wordt `settling.DayIndex` aangesproken (één Fotmob-verzoek per kalenderdag, geen
    credits), en wat die oplevert wordt meteen weggeschreven, zodat een volgende run er niet meer
    van een live bron afhangt. Zie `_persist_scores` voor waarom.
    """
    out, miss, index = [], 0, None
    gevonden: dict[str, dict[str, str]] = {}
    for r in rows:
        paar = _parse_score(r["eindstand"]) if r.get("eindstand") else None
        if paar is None:
            if index is None:
                index = settling.DayIndex()
            home, away = r["match"].split(" – ", 1)
            # Drie daglijsten, in dezelfde volgorde als `settling._days_to_try` en
            # `calibration.py settle`: de rundag zelf, dan de dag erna, dan de dag ervoor.
            #
            # Hier stond tot 2 dec 2026 alleen de rundag, en dat lekte precies één soort
            # wedstrijd weg. Sinds `runwindow.py` (24 sep 2026) hoort een duel bij de run wiens
            # inzetvenster hem nog kan bedienen, `[08:00 NL, 08:00 NL + 1 dag)`, en dat venster
            # loopt door over middernacht UTC: een duel in een Amerikaanse tijdzone staat dan op
            # de Fotmob-daglijst van de dág ná de rundag. Gemeten op 2 dec 2026 over
            # `data/run-state/`: **84 van de 2834 duels met een lambdapaar** (69 MLS en
            # 15 Série A (BRA)) hebben een `kickoff_utc` op een andere kalenderdag dan de rundag
            # en waren met één daglijst dus onvindbaar — niet als foutmelding maar als
            # "zonder bruikbare eindstand overgeslagen".
            #
            # Dit is dezelfde lek die `calibration.py settle` op 3 okt 2026 heeft gerepareerd,
            # met dezelfde oorzaak en in hetzelfde logboek-ecosysteem; hij stond hier nog open
            # omdat deze twee scripts hun eigen opzoeking hadden. `DayIndex` cachet per
            # kalenderdag, dus dit kost hooguit één extra Fotmob-verzoek per dag en nul credits.
            #
            # LET OP BIJ HET LEZEN: de reeks van `stats`, `goalbias` en `gridfit.py measure`
            # groeit hierdoor met maximaal die 84 duels zodra de bron weer antwoordt. Dat is geen
            # drift in de meting maar een gat dat dichtgaat; noem het in het runrapport van de
            # eerste run die het ziet.
            d0 = date.fromisoformat(r["date"])
            hit = None
            for d in (d0, d0 + timedelta(days=1), d0 - timedelta(days=1)):
                hit = index.lookup(d, home, away)
                if hit is not None:
                    break
            if not hit or not hit.get("finished") or not hit.get("score"):
                miss += 1
                continue
            paar = _parse_score(hit["score"])
            if paar is None:
                miss += 1
                continue
            if r.get("_state_path"):
                gevonden.setdefault(r["_state_path"], {})[r["match"]] = f"{paar[0]}-{paar[1]}"
        out.append({**r, "hg": paar[0], "ag": paar[1]})
    if persist and gevonden:
        weg = _persist_scores(gevonden)
        if weg:
            print(f"({weg} eindstand(en) weggeschreven in data/run-state/ — "
                  f"een volgende run hoeft ze niet opnieuw op te halen)")
    return out, miss


def margin_and_total(lam: list[float]) -> tuple[collections.Counter, collections.Counter]:
    """Voorspelde kansverdeling over (doelsaldo) en (totaal aantal doelpunten)."""
    grid = model.score_grid(lam[0], lam[1])
    marge: collections.Counter = collections.Counter()
    totaal: collections.Counter = collections.Counter()
    for i, row in enumerate(grid):
        for j, p in enumerate(row):
            marge[i - j] += p
            totaal[i + j] += p
    return marge, totaal


def _line(label: str, pred: float, act: float, n: int) -> str:
    # Binomiale standaardfout op de voorspelde kans; puur als leeshulp, geen toets.
    se = math.sqrt(max(pred * (1 - pred), 1e-9) / n) * 100 if n else 0.0
    ster = "  <--" if abs(act - pred) * 100 > 2 * se else ""
    return (f"  {label:34s} voorspeld {pred*100:5.1f}%   werkelijk {act*100:5.1f}%   "
            f"{(act-pred)*100:+5.1f} pp{ster}")


def report(rows: list[dict], min_ratio: float) -> None:
    n = len(rows)
    if not n:
        print("Geen wedstrijden met zowel een lambdapaar als een uitslag.")
        return

    pred_m: collections.Counter = collections.Counter()
    pred_t: collections.Counter = collections.Counter()
    act_m: collections.Counter = collections.Counter()
    act_t: collections.Counter = collections.Counter()
    for r in rows:
        mg, tt = margin_and_total(r["lam"])
        for k, v in mg.items():
            pred_m[k] += v
        for k, v in tt.items():
            pred_t[k] += v
        act_m[r["hg"] - r["ag"]] += 1
        act_t[r["hg"] + r["ag"]] += 1

    dagen = sorted({r["date"] for r in rows})
    print(f"MARGEKALIBRATIE — {n} wedstrijden, {len(dagen)} dag(en) "
          f"van {dagen[0]} t/m {dagen[-1]}")
    print("Voorspeld = het scoregrid van `model.score_grid` op de opgeslagen lambdas.")
    print("`<--` betekent: meer dan twee standaardfouten van de voorspelling af.\n")

    print("DOELSALDO (beide kanten samengenomen)")
    for label, keep in (("wint met 3 of meer", lambda k: abs(k) >= 3),
                        ("wint met 4 of meer", lambda k: abs(k) >= 4),
                        ("wint met 5 of meer", lambda k: abs(k) >= 5),
                        ("gelijkspel", lambda k: k == 0)):
        p = sum(v for k, v in pred_m.items() if keep(k)) / n
        a = sum(v for k, v in act_m.items() if keep(k)) / n
        print(_line(label, p, a, n))

    print("\nTOTAAL AANTAL DOELPUNTEN (de controle: hier hoort het wél te kloppen)")
    for label, keep in (("0 of 1 doelpunt", lambda k: k <= 1),
                        ("4 of meer", lambda k: k >= 4),
                        ("6 of meer", lambda k: k >= 6)):
        p = sum(v for k, v in pred_t.items() if keep(k)) / n
        a = sum(v for k, v in act_t.items() if keep(k)) / n
        print(_line(label, p, a, n))

    sub = [r for r in rows if max(r["lam"]) / min(r["lam"]) >= min_ratio]
    print(f"\nDUELS MET EEN DUIDELIJKE FAVORIET (lambda-ratio >= {min_ratio}, n={len(sub)})")
    if len(sub) < 20:
        print("  te weinig waarnemingen om te lezen.")
        return
    pf: collections.Counter = collections.Counter()
    af: collections.Counter = collections.Counter()
    for r in sub:
        mg, _ = margin_and_total(r["lam"])
        thuis_favoriet = r["lam"][0] > r["lam"][1]
        teken = 1 if thuis_favoriet else -1
        for k, v in mg.items():
            pf[teken * k] += v
        af[teken * (r["hg"] - r["ag"])] += 1
    m = len(sub)
    for label, keep in (("favoriet wint", lambda k: k >= 1),
                        ("favoriet wint met 2 of meer", lambda k: k >= 2),
                        ("favoriet wint met 3 of meer", lambda k: k >= 3),
                        ("favoriet wint met 4 of meer", lambda k: k >= 4),
                        ("underdog wint of speelt gelijk", lambda k: k <= 0)):
        p = sum(v for k, v in pf.items() if keep(k)) / m
        a = sum(v for k, v in af.items() if keep(k)) / m
        print(_line(label, p, a, m))

    print("\nLEESWIJZER. Staat hier een positief verschil bij 'favoriet wint met 3 of meer', dan")
    print("onderschat het scoregrid hoe scheef een duel met een duidelijke favoriet afloopt, en")
    print("ziet de routine daardoor waarde in een handicap op de underdog die er niet is. Lambdas")
    print("van vóór 2026-09-19 komen van `shrink = 0.80`; draai `--since 2026-09-20` voor een")
    print("meting op de nieuwe instelling, en lees die pas vanaf ~150 duels met een favoriet.")


# ---------------------------------------------------------------------------------------------
# `goalbias` — de doelpuntenkant, GESELECTEERD tegen ONGESELECTEERD (toegevoegd 11 okt 2026)
# ---------------------------------------------------------------------------------------------
# Aanleiding: de gebruiker vroeg op 11 oktober 2026 waarom AIK - Brommapojkarna (Under 3,5 @1,55)
# op 5-6 uitkwam en waarom er diezelfde dag opnieuw vier Unders op de lijst stonden. Dat is
# nagerekend en het bleek geen uitschieter maar twee fouten die op elkaar stapelen:
#
# 1. EEN VORMFOUT IN HET GRID, aanwezig in de HELE populatie. Over 1076 doorgerekende duels
#    klopt het GEMIDDELDE aantal doelpunten (voorspeld 3,061 / werkelijk 3,040, z=-0,40) maar de
#    VERDELING niet: bij 2 doelpunten zit 2,0 pp te veel massa en bij 4 en 5 samen 4,0 pp te
#    weinig, met 4 doelpunten boven twee standaardfouten. Gevolg: P(Under 2.5) staat structureel
#    2,4 pp te hoog en P(Under 3/3.5) 1,6 pp. Dat is geen selectie-effect - het geldt voor elk
#    duel, voordat er iets gekozen is. `report()` hierboven ziet dit NIET, want die toetst "4 of
#    meer" en "6 of meer" en de verschuiving zit tussen die twee bakken in.
#
# 2. HET SELECTIE-EFFECT ER BOVENOP. In de duels waarin de routine werkelijk een Under speelde
#    vallen er +0,68 doelpunt per duel meer dan haar eigen lambda zei: 49 duels, z=+2,91 (en
#    z=+1,96 zonder de twee grootste uitschieters, dus niet door AIK - Brommapojkarna gedragen).
#    Op de Over-kant gebeurt dat niet: n=38, z=-0,54.
#
# Samen verklaren die twee het rendement: Under -16,5% over 76 afgerekende picks tegen Over
# +10,6% over 62, en in kansen 63,0% geclaimd tegen 44,7% werkelijk. DEZELFDE vormfout die de
# Under-kant geld kost, betaalt de Over-kant - dat is waarom het verschil tussen de twee kanten
# zo groot is en waarom dit geen algemene winner's curse is (die zou beide kanten raken).
#
# Deze functie meet beide lagen apart, want dat onderscheid bepaalt wat je eraan zou doen: laag 1
# is een modelfout die je op UITKOMSTEN mag corrigeren (6e staat dat toe, 2 verbiedt alleen
# corrigeren tegen de MARKT), laag 2 is een selectie-effect waar alleen een strengere lat of een
# andere weging tegen helpt. Welke van de twee je aanpakt is een keuze van de gebruiker en niet
# van een run.
#
# REPORT-ONLY: deze functie verandert niets aan een kans, een poort of een lat.


def _published_sides() -> dict[tuple[str, str], str]:
    """{(rundag, wedstrijd): 'Under'|'Over'} voor elke gepubliceerde Over/Under-pick."""
    uit: dict[tuple[str, str], str] = {}
    pad = ROOT / "data" / "picks.jsonl"
    if not pad.exists():
        return uit
    for regel in pad.read_text().splitlines():
        if not regel.strip():
            continue
        try:
            d = json.loads(regel)
        except Exception:
            continue
        if d.get("market") != "Over/Under":
            continue
        naam = "{} - {}".format(d.get("home"), d.get("away")).replace(" - ", " – ", 1)
        kant = "Under" if str(d.get("selection", "")).startswith("Under") else "Over"
        uit[(d.get("run_date"), naam)] = kant
    return uit


def goalbias(rows: list[dict]) -> None:
    """Voorspelde tegen werkelijke doelpunten, apart voor de hele populatie en voor de picks."""
    if not rows:
        print("Geen wedstrijden met zowel een lambdapaar als een uitslag.")
        return
    kant = _published_sides()
    groepen: dict[str, list[dict]] = {"ALLE DOORGEREKENDE DUELS": rows,
                                      "Under gespeeld": [], "Over gespeeld": []}
    for r in rows:
        k = kant.get((r["date"], r["match"]))
        if k == "Under":
            groepen["Under gespeeld"].append(r)
        elif k == "Over":
            groepen["Over gespeeld"].append(r)

    dagen = sorted({r["date"] for r in rows})
    print("DOELPUNTENKALIBRATIE - {} wedstrijden, van {} t/m {}".format(
        len(rows), dagen[0], dagen[-1]))
    print("Verwacht = de som van het opgeslagen lambdapaar; z is de Poisson-toets op het totaal.")
    print()
    print("  {:26s} {:>5s} {:>14s} {:>15s} {:>9s} {:>7s}".format(
        "groep", "n", "verwacht/duel", "werkelijk/duel", "verschil", "z"))
    for naam, sel in groepen.items():
        if not sel:
            continue
        S = sum(sum(r["lam"]) for r in sel)
        A = sum(r["hg"] + r["ag"] for r in sel)
        z = (A - S) / math.sqrt(S) if S > 0 else 0.0
        print("  {:26s} {:5d} {:13.3f}  {:14.3f} {:+9.3f} {:+7.2f}".format(
            naam, len(sel), S / len(sel), A / len(sel), (A - S) / len(sel), z))

    print()
    print("DE VORM VAN DE VERDELING, over alle doorgerekende duels")
    print("(het gemiddelde kan kloppen terwijl de verdeling dat niet doet - dat is hier zo)")
    n = len(rows)
    pred: collections.Counter = collections.Counter()
    act: collections.Counter = collections.Counter()
    for r in rows:
        _, tt = margin_and_total(r["lam"])
        for k, v in tt.items():
            pred[min(k, 9)] += v
        act[min(r["hg"] + r["ag"], 9)] += 1
    for t in range(0, 10):
        label = "9 of meer" if t == 9 else "{} doelpunt{}".format(t, "" if t == 1 else "en")
        print(_line(label, pred[t] / n, act[t] / n, n))

    print()
    print("WAT DAT MET DE GANGBARE UNDER-LIJNEN DOET")
    for lijn, k in ((2.5, 2), (3.0, 3), (3.5, 3)):
        pp_ = sum(v for kk, v in pred.items() if kk <= k) / n
        aa = sum(v for kk, v in act.items() if kk <= k) / n
        print(_line("P(Under {})".format(lijn), pp_, aa, n))

    print()
    print("LEESWIJZER. De bovenste tabel scheidt twee fouten die je NIET mag optellen: de regel")
    print("'ALLE DOORGEREKENDE DUELS' meet het MODEL (een z rond nul betekent dat de lambdas")
    print("kloppen), de regels eronder meten de SELECTIE (een positieve z op 'Under gespeeld'")
    print("betekent dat de routine juist daar Under speelt waar haar lambda te laag staat). De")
    print("tweede tabel meet de VORM: schuift er massa van 2 naar 4-5 doelpunten, dan staat elke")
    print("Under structureel te hoog, ook zonder selectie. Lees geen van beide onder ~30 gevallen")
    print("per groep (6d), en verzet nooit een lat op een enkele dag.")


def selftest() -> int:
    """Controleert de persistentietak zonder netwerk en zonder de echte run-state aan te raken.

    Vijf controles, en ze dekken precies waar deze tak fout kan gaan: dat een eindstand wordt
    weggeschreven waar hij werd gevonden en nergens anders, dat een tweede ronde er geen verzoek
    meer aan kost, en dat een al weggeschreven stand nooit wordt overschreven.
    """
    import json as _json
    import tempfile
    global STATE_DIR
    tmp = Path(tempfile.mkdtemp())
    state = {"run": "B", "date": "2026-11-15", "competitions": {"Testcomp": {"matches": [
        {"match": "Ajax – Feyenoord", "tier": "FULL", "lambdas": {"xg": [1.8, 1.1]}},
        {"match": "PSV – AZ", "tier": "FULL", "lambdas": {"xg": [2.0, 1.0]}},
    ]}}}
    pad = tmp / "2026-11-15-run-b.json"
    pad.write_text(_json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")

    bewaar_dir, bewaar_index = STATE_DIR, settling.DayIndex
    fouten, ok = [], 0
    try:
        STATE_DIR = tmp
        rows = load_matches()
        if len(rows) == 2 and all(r["eindstand"] is None for r in rows):
            ok += 1
        else:
            fouten.append(f"load_matches gaf {rows!r}")

        class _Fake:
            calls = 0
            def lookup(self, d, home, away):
                _Fake.calls += 1
                return {"finished": True, "score": "2-1"} if home == "Ajax" else None
        settling.DayIndex = lambda *a, **k: _Fake()

        out, miss = attach_results(rows)
        if len(out) == 1 and miss == 1 and (out[0]["hg"], out[0]["ag"]) == (2, 1):
            ok += 1
        else:
            fouten.append(f"attach_results gaf {len(out)} rij(en) en {miss} gemist")

        terug = _json.loads(pad.read_text())
        ms = {m["match"]: m.get("eindstand") for m in terug["competitions"]["Testcomp"]["matches"]}
        if ms == {"Ajax – Feyenoord": "2-1", "PSV – AZ": None}:
            ok += 1
        else:
            fouten.append(f"weggeschreven standen zijn {ms}")

        _Fake.calls = 0
        out2, miss2 = attach_results(load_matches())
        # Het weggeschreven duel kost NUL opzoekingen; het ontbrekende kost er drie, want
        # daarvoor worden alle drie de daglijsten geprobeerd (zie `attach_results`).
        if len(out2) == 1 and miss2 == 1 and _Fake.calls == 3:
            ok += 1
        else:
            fouten.append(f"tweede ronde: {len(out2)} rij(en), {miss2} gemist, {_Fake.calls} verzoek(en)")

        class _Volgende:
            dagen: list = []
            def lookup(self, d, home, away):
                _Volgende.dagen.append(d)
                if home == "PSV" and d == date(2026, 11, 16):
                    return {"finished": True, "score": "3-0"}
                return None
        settling.DayIndex = lambda *a, **k: _Volgende()
        rowsv = [r for r in load_matches() if r["match"] == "PSV – AZ"]
        outv, missv = attach_results(rowsv)
        if (len(outv) == 1 and missv == 0 and (outv[0]["hg"], outv[0]["ag"]) == (3, 0)
                and _Volgende.dagen[:2] == [date(2026, 11, 15), date(2026, 11, 16)]):
            ok += 1
        else:
            fouten.append(f"daglijst-volgorde: {_Volgende.dagen} gaf {outv!r} / {missv} gemist")
        settling.DayIndex = lambda *a, **k: _Fake()

        terug = _json.loads(pad.read_text())
        terug["competitions"]["Testcomp"]["matches"][0]["eindstand"] = "9-9"
        pad.write_text(_json.dumps(terug, indent=1, ensure_ascii=False), encoding="utf-8")
        out3, _ = attach_results(load_matches())
        na = _json.loads(pad.read_text())["competitions"]["Testcomp"]["matches"][0]["eindstand"]
        if (out3[0]["hg"], out3[0]["ag"]) == (9, 9) and na == "9-9":
            ok += 1
        else:
            fouten.append(f"bestaande stand werd {na} en gaf {out3[0].get('hg')}-{out3[0].get('ag')}")
    finally:
        STATE_DIR, settling.DayIndex = bewaar_dir, bewaar_index
    for f in fouten:
        print("FOUT:", f)
    print(f"{ok} controle(s) ok, {len(fouten)} fout")
    return 1 if fouten else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("stats", help="margekalibratie over data/run-state/")
    s.add_argument("--since")
    s.add_argument("--until")
    s.add_argument("--min-ratio", type=float, default=DEFAULT_MIN_RATIO)
    g = sub.add_parser("goalbias", help="doelpuntenkalibratie: geselecteerd tegen ongeselecteerd")
    g.add_argument("--since")
    g.add_argument("--until")
    sub.add_parser("selftest", help="controleer de persistentietak, zonder netwerk")
    args = ap.parse_args(argv)

    if args.cmd == "selftest":
        return selftest()

    rows = load_matches(args.since, args.until)
    rows, miss = attach_results(rows)
    if miss:
        print(f"({miss} wedstrijd(en) zonder bruikbare eindstand overgeslagen)\n")
    if args.cmd == "goalbias":
        goalbias(rows)
    else:
        report(rows, args.min_ratio)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
