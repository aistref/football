#!/usr/bin/env python3
"""Kalibratielogboek: zit het model systematisch scheef, en waar precies?

Bestaansreden (22 aug 2026). Run A publiceerde die dag dertien bets, en de vraag was of dat
dertien vondsten waren of één afwijking die dertien keer terugkwam. Nameten gaf het tweede: over
alle dertig doorgerekende duels lag het model **+4.19 pp boven** de de-vigde marktkans op
uitkomsten die de markt onder de 25% zet, en **-6.67 pp eronder** bij favorieten. Tien van de
dertien bets lagen daardoor in dezelfde hoek.

Belangrijker nog was wat de uitsplitsing liet zien, want die wees een andere oorzaak aan dan
verwacht:

    shrink 1.0 (compressie uit)  ->  longshots +3.11   favorieten -4.66
    shrink 0.8 (de standaard)    ->  longshots +4.19   favorieten -6.67

`shrink` versterkt de afwijking dus wel, maar veroorzaakt hem niet: hem helemaal uitzetten haalt
er 1.1 van de 4.2 pp af. Bij shrink=1.0 apart per methode gemeten:

    analyze_match (xG)           ->  longshots +0.47   favorieten +0.55   (vlak)
    analyze_match_from_splits    ->  longshots +5.75   favorieten -9.87   (hier zit het)

De oorzaak is rekenkundig en niet seizoensgebonden: `analyze_match` **vermenigvuldigt**
sterkteverhoudingen, terwijl `analyze_match_from_splits` twee doelpuntgemiddelden **optelt en door
twee deelt**. Middelen trekt naar het midden. Gemeten over die dertig duels gebruikte de
splitsmethode 62% van de spreiding in verwacht doelsaldo van de xG-methode.

DIT SCRIPT VERANDERT NIETS AAN DE REKENKERN OF AAN EEN DREMPEL. Het legt alleen vast, elke run,
zodat er over enkele weken genoeg waarnemingen zijn om met cijfers te besluiten of die
splitsmethode hersteld moet worden. Dat is precies wat §6d voorschrijft: één dag is geen bevinding.

    python3 scripts/calibration.py collect --run a --date 2026-08-22
    python3 scripts/calibration.py stats
    python3 scripts/calibration.py stats --since 2026-08-25 --run a

Wat de run moet vastleggen: per doorgerekende wedstrijd een `calibration`-blok in
`data/run-state/`, met de **de-vigde** marktkans en de modelkansen voor de drie 1X2-uitkomsten.
1X2 is met opzet de markt waarop dit gemeten wordt: die is er via BetExplorer elke run gratis voor
vrijwel elke wedstrijd, en de drie uitkomsten sommeren tot 1, zodat de marge proportioneel weg te
delen is.

    "calibration": {
      "market": [0.45, 0.27, 0.28],        # de-vigd, [thuis, gelijk, uit]
      "p_xg":   [0.41, 0.28, 0.31],        # analyze_match op de standaard-shrink (sinds 19 sep: 1.00)
      "p_xg_noshrink": [0.43, 0.28, 0.29], # analyze_match met shrink=1.0
      "p_xg_shrink08": [0.41, 0.28, 0.31], # analyze_match met shrink=0.8 (de oude standaard)
      "p_split": [0.38, 0.29, 0.33]        # analyze_match_from_splits
    }

`p_xg_noshrink` is één extra `analyze_match`-aanroep per wedstrijd en kost dus vrijwel niets; hij
is nodig om het aandeel van `shrink` van het aandeel van de splitsmethode te kunnen scheiden.

SINDS 19 SEP 2026 staat `model.DEFAULT_SHRINK` op 1.00, dus `p_xg` en `p_xg_noshrink` zijn
voortaan hetzelfde getal. Leg daarom vanaf die datum óók `p_xg_shrink08` vast — één extra
aanroep met `shrink=model.LEGACY_SHRINK`. Zonder dat veld vergelijkt de regel "aandeel van
shrink" hieronder 1.0 met zichzelf en staat er stilzwijgend +0.00 pp, precies het soort stille
administratiefout dat §6b-5b moest wegnemen. De historische reeks van vóór die datum blijft
ongewijzigd leesbaar: daar was `p_xg` de 0.8-arm.
Ontbreekt een veld, dan slaat dit script die methode gewoon over — een run die alleen `market` en
`p_xg` heeft, levert nog steeds een bruikbare regel.

LET OP BIJ HET LEZEN. De marge is hier **proportioneel** weggedeeld, en dat overschat juist
longshotkansen: bookmakers laden meer marge op lange koersen dan op korte. Een gemeten
positieve afwijking op longshots is daardoor eerder een ondergrens dan een overschatting.

Alleen de standaardbibliotheek.
"""

from __future__ import annotations

import argparse
import json
import statistics
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE_DIR = ROOT / "data" / "run-state"
LOG = ROOT / "data" / "calibration.jsonl"

OUTCOMES = ("thuis", "gelijk", "uit")
METHODS = (("p_xg", "xG-methode (standaard shrink)"),
           ("p_xg_noshrink", "xG-methode (shrink 1.0)"),
           ("p_xg_shrink08", "xG-methode (shrink 0.8, oude standaard)"),
           ("p_split", "splitsmethode"),
           ("p_xg_understat", "xG-methode op Understat (2e xG-model)"),
           # Toegevoegd 7 dec 2026, de eerste dag van de meetstand (§3). Dit is de schoten-xG-
           # methode op football-data.co.uk (`meetstand.xg_proxy_probs`), en ze krijgt met opzet
           # een EIGEN sleutel in plaats van onder `p_xg` mee te liften. `p_xg` is in dit logboek
           # de Fotmob-xG-methode over 10.005 waarnemingen sinds 22 aug; een andere methode onder
           # die naam wegschrijven maakt die reeks stil onleesbaar — dezelfde fout die §1e bij
           # `underdog_ruw` en §5b bij `lijstlengte` benoemen, nu op een kalibratiearm. Zolang
           # Fotmob 401 geeft is dit de enige arm die een run nog kan vullen.
           ("p_xg_schoten", "schoten-xG op football-data.co.uk (meetstand)"),
           ("p_mean", "gemiddelde van beide (= my_prob)"))

# De dag waarop `model.DEFAULT_SHRINK` van 0.80 naar 1.00 ging. Daarvóór is de 0.8-arm het veld
# `p_xg` en de 1.0-arm `p_xg_noshrink`; daarna is `p_xg` de 1.0-arm en levert de run de oude
# waarde apart aan als `p_xg_shrink08`. Zonder dit onderscheid vergelijkt de regel hieronder
# vanaf de overstap 1.0 met zichzelf en staat er stilzwijgend +0.00 pp.
SHRINK_SWITCH = "2026-09-19"


def _shrink_arms(row: dict) -> tuple[float, float] | None:
    """(kans bij shrink 0.8, kans bij shrink 1.0) voor één waarneming, of None."""
    if row["date"] > SHRINK_SWITCH:
        lo, hi = row.get("p_xg_shrink08"), row.get("p_xg")
    else:
        lo, hi = row.get("p_xg"), row.get("p_xg_noshrink")
    return (lo, hi) if lo is not None and hi is not None else None

# De grenzen waarop gebucket wordt. Longshot/favoriet is bewust ruim genomen: bij smallere
# buckets is er per run te weinig in elke bak om iets te zien.
BUCKETS = (("longshot (<25%)", 0.0, 0.25),
           ("middenmoot (25-50%)", 0.25, 0.50),
           ("favoriet (>50%)", 0.50, 1.01))


def devig(odds: list[float]) -> list[float]:
    """Marktkansen zonder marge, proportioneel geschaald. Zie de waarschuwing in de kop."""
    inv = [1.0 / o for o in odds]
    total = sum(inv)
    return [x / total for x in inv]


def load_log() -> list[dict]:
    if not LOG.exists():
        return []
    return [json.loads(line) for line in LOG.read_text().splitlines() if line.strip()]


def _rows_from_state(state: dict, run: str, day: str) -> list[dict]:
    rows = []
    for comp, block in (state.get("competitions") or {}).items():
        if not isinstance(block, dict):
            continue
        for match in block.get("matches", []):
            if not isinstance(match, dict):
                continue
            cal = match.get("calibration")
            if not cal or not cal.get("market"):
                continue
            market = cal["market"]
            if len(market) != 3:
                continue
            probs = {k: cal[k] for k in ("p_xg", "p_xg_noshrink", "p_xg_shrink08",
                                         "p_split", "p_xg_understat", "p_xg_schoten")
                     if isinstance(cal.get(k), list) and len(cal[k]) == 3}
            if "p_xg" in probs and "p_split" in probs:
                probs["p_mean"] = [(a + b) / 2 for a, b in zip(probs["p_xg"], probs["p_split"])]
            for i, naam in enumerate(OUTCOMES):
                rows.append({
                    "date": day, "run": run.upper(), "competition": comp,
                    "match": match.get("match", "?"), "tier": match.get("tier"),
                    "outcome": naam, "market": market[i],
                    **{k: v[i] for k, v in probs.items()},
                })
    return rows


def cmd_collect(args: argparse.Namespace) -> int:
    path = STATE_DIR / f"{args.date}-run-{args.run.lower()}.json"
    if not path.exists():
        print(f"Geen voortgangsbestand voor run {args.run} op {args.date}.")
        return 1
    rows = _rows_from_state(json.loads(path.read_text()), args.run, args.date)
    if not rows:
        print("Geen calibration-blokken gevonden in het voortgangsbestand — niets vastgelegd.\n"
              "Zie de kop van dit script voor de vorm die de run moet wegschrijven.")
        return 0

    existing = load_log()
    seen = {(r["date"], r["run"], r["match"], r["outcome"]) for r in existing}
    fresh = [r for r in rows if (r["date"], r["run"], r["match"], r["outcome"]) not in seen]
    if not fresh:
        print(f"Alle {len(rows)} waarnemingen stonden er al in; niets toegevoegd.")
        return 0
    with LOG.open("a") as fh:
        for r in fresh:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(fresh)} waarneming(en) toegevoegd ({len(fresh) // 3} wedstrijden); "
          f"totaal {len(existing) + len(fresh)} in data/calibration.jsonl.")
    return 0


def _bucket_means(rows: list[dict], key: str) -> list[tuple[str, int, float | None]]:
    out = []
    for label, lo, hi in BUCKETS:
        devs = [(r[key] - r["market"]) * 100 for r in rows
                if key in r and lo <= r["market"] < hi]
        out.append((label, len(devs), statistics.mean(devs) if devs else None))
    return out


def _table(rows: list[dict], titel: str) -> None:
    print(f"\n{titel}")
    header = f"  {'methode':<34}" + "".join(f"{lbl.split(' ')[0]:>14}" for lbl, _, _ in BUCKETS)
    print(header)
    print("  " + "-" * (len(header) - 2))
    for key, naam in METHODS:
        if not any(key in r for r in rows):
            continue
        cells = ""
        for _, n, mean in _bucket_means(rows, key):
            cells += f"{'—':>14}" if mean is None else f"{mean:>+13.2f}"
        print(f"  {naam:<34}{cells}")
    counts = "".join(f"{n:>14}" for _, n, _ in _bucket_means(rows, "market"))
    print(f"  {'aantal waarnemingen':<34}" + "".join(
        f"{sum(1 for r in rows if lo <= r['market'] < hi):>14}" for _, lo, hi in BUCKETS))


def cmd_stats(args: argparse.Namespace) -> int:
    rows = load_log()
    if args.since:
        rows = [r for r in rows if r["date"] >= args.since]
    if args.run:
        rows = [r for r in rows if r["run"] == args.run.upper()]
    if not rows:
        print("Nog geen waarnemingen in data/calibration.jsonl.")
        return 0

    dagen = sorted({r["date"] for r in rows})
    wedstrijden = len({(r["date"], r["run"], r["match"]) for r in rows})
    print(f"KALIBRATIE — {wedstrijden} wedstrijden, {len(rows)} uitkomsten, "
          f"{len(dagen)} dag(en) van {dagen[0]} t/m {dagen[-1]}")
    print("Afwijking van het model t.o.v. de de-vigde marktkans, in procentpunten.")
    print("Positief = het model geeft die uitkomst meer kans dan de markt.")

    _table(rows, "ALLE WAARNEMINGEN")

    armen = [(r, _shrink_arms(r)) for r in rows if r["market"] < 0.25]
    armen = [(r, a) for r, a in armen if a is not None]
    if armen:
        met = statistics.mean((a[0] - r["market"]) * 100 for r, a in armen)
        zonder = statistics.mean((a[1] - r["market"]) * 100 for r, a in armen)
        print(f"\n  Aandeel van `shrink=0.8` op longshots: {met - zonder:+.2f} pp van de "
              f"{met:+.2f} pp die de xG-methode daar afwijkt ({len(armen)} waarnemingen).")
        print("  De rest is niet aan shrink toe te schrijven; vergelijk de regels hierboven.")
        print(f"  Sinds {SHRINK_SWITCH} staat de standaard op 1.00 (§0) en is 0.8 de "
              f"vergelijkingsarm, niet andersom.")

    if len(dagen) > 1:
        print("\nPER DAG (gemiddelde van beide methodes, longshots <25%):")
        for dag in dagen:
            drows = [r for r in rows if r["date"] == dag and "p_mean" in r and r["market"] < 0.25]
            if drows:
                m = statistics.mean((r["p_mean"] - r["market"]) * 100 for r in drows)
                print(f"  {dag}  {m:>+7.2f} pp   ({len(drows)} waarnemingen)")

    n_low = sum(1 for r in rows if r["market"] < 0.25)
    print(f"\nLEESWIJZER. {n_low} waarnemingen in de longshotbak. Onder de ~150 (ruwweg vijf volle "
          "\nrundagen) is een verschil van een paar procentpunt nog ruis. Pas geen drempel en geen "
          "\nrekenstap aan op grond van één of twee dagen — zie §6d van _shared-rules.md.")
    print("De marge is proportioneel weggedeeld, wat longshotkansen van de markt overschat; een "
          "\ngemeten positieve afwijking op longshots is daarom eerder een ondergrens.")
    return 0


def cmd_settle(_args: argparse.Namespace) -> int:
    """Vul de werkelijke uitkomst in bij elke waarneming — de ONGESELECTEERDE ijksteekproef.

    Toegevoegd 20 sep 2026, en het repareert een fout die twee weken lang elke run stuurde.
    `recalibrate.py` fitte zijn correctie op `picks.jsonl` + `shadow.jsonl`, met als motivering
    dat dat "de volledige verzameling is waar de routine een mening over had". Dat is niet de
    populatie waarop de correctie wordt tóégepast: die loopt over élke doorgerekende selectie —
    773 in Run A op 19 sep — terwijl alleen de handvol die een logboek haalde in de fit zat. Dat
    zijn juist de selecties waar het model het verst van de markt af zat, en daar is een model per
    definitie het meest optimistisch: de winner's curse. Een correctie die op die staart wordt
    gefit en daarna op álles wordt losgelaten, haalt overal ruim tien procentpunt af.

    Gemeten op 2346 ongeselecteerde 1X2-uitkomsten: de fit op déze steekproef is a=1.03, b=0.02 —
    vrijwel de identiteit. Het ruwe model is goed gekalibreerd; de oude correctie maakte het
    méétbaar slechter (Brier 0.2057 tegen 0.1997 ruw, en uit-steekproef 0.2057 tegen 0.2002).
    Het ergst aan de bovenkant: op uitkomsten die de markt boven 65% zet, gebeurde het 86.0% van
    de tijd terwijl de herijkte schatting 53.8% zei — 32 procentpunt te laag. Daarom kon de
    routine nooit een favoriet spelen.

    Dit logboek is wél ongeselecteerd: elke doorgerekende wedstrijd levert drie 1X2-uitkomsten,
    of de routine er nu iets in zag of niet. Eén Fotmob-verzoek per kalenderdag, geen credits.
    """
    try:
        from . import settling
    except ImportError:
        import settling                                    # type: ignore[no-redef]
    rows = load_log()
    index = settling.DayIndex()
    gevuld = open_ = 0
    for r in rows:
        if r.get("won") is not None or " – " not in (r.get("match") or ""):
            continue
        home, away = r["match"].split(" – ", 1)
        # De rundag is niet altijd de UTC-dag van de aftrap. Sinds `runwindow.py` (24 sep 2026)
        # hoort een wedstrijd bij de run wiens inzetvenster hem nog kan bedienen — `[08:00 NL,
        # 08:00 NL + 1 dag)` — en dat venster loopt door over middernacht UTC. Een duel in een
        # Amerikaanse tijdzone (MLS, Série A (BRA), CONCACAF) staat daardoor op de Fotmob-daglijst
        # van de dag ná de rundag, en een opzoeking op alleen `r["date"]` vindt hem nooit.
        #
        # Gevolg, gemeten op 3 okt 2026: 195 waarnemingen van vóór vandaag stonden nog op
        # `won = None`, waaronder élke CONCACAF-rij van Run C en de MLS-rijen van Run B. Dat is
        # geen foutmelding en geen kapot logboek — het is een stille lek in de steekproef waarop
        # `recalibrate.load_fit()` sinds 20 september de herijking van §1g fit, en het lekt
        # systematisch één soort wedstrijd weg. Dit is openstaand punt 2 van
        # `runs/2026-09-27-run-a.md`, daar nog als voorstel ("geef DayIndex twee daglijsten").
        #
        # Dezelfde volgorde als `settling._days_to_try`: de dag zelf eerst, dan de dag erna, dan
        # de dag ervoor. `DayIndex` cachet per kalenderdag, dus dit kost hooguit één extra
        # Fotmob-verzoek per dag en nul credits.
        d0 = date.fromisoformat(r["date"])
        hit = None
        for d in (d0, d0 + timedelta(days=1), d0 - timedelta(days=1)):
            hit = index.lookup(d, home, away)
            if hit is not None:
                break
        if not hit or not hit.get("finished") or not hit.get("score"):
            open_ += 1
            continue
        try:
            hg, ag = [int(x) for x in hit["score"].replace("−", "-").split("-")]
        except Exception:
            open_ += 1
            continue
        werd = "thuis" if hg > ag else ("uit" if ag > hg else "gelijk")
        r["won"] = 1.0 if r["outcome"] == werd else 0.0
        gevuld += 1
    if gevuld:
        with LOG.open("w", encoding="utf-8") as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    klaar = sum(1 for r in rows if r.get("won") is not None)
    print(f"{gevuld} waarneming(en) afgewikkeld; {klaar} van {len(rows)} compleet, "
          f"{open_} nog open.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)

    col = sub.add_parser("collect", help="haal de calibration-blokken uit een voortgangsbestand")
    col.add_argument("--run", required=True, choices=["A", "B", "C", "a", "b", "c"])
    col.add_argument("--date", required=True, help="YYYY-MM-DD")
    col.set_defaults(func=cmd_collect)

    sub.add_parser("settle", help="werkelijke uitkomst per waarneming invullen").set_defaults(func=cmd_settle)

    st = sub.add_parser("stats", help="toon de afwijking per marktkans-bak")
    st.add_argument("--since", help="alleen dagen vanaf deze datum (YYYY-MM-DD)")
    st.add_argument("--run", choices=["A", "B", "C", "a", "b", "c"], help="alleen deze run")
    st.set_defaults(func=cmd_stats)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
