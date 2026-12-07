"""Stage 6 — het voortgangsbestand van Run A, 7 dec 2026 (MEETSTAND).

Let op twee bewuste keuzes, beide om populaties gescheiden te houden (§1e, §5a, §5b):

1. GEEN `near_miss`-blokken. `shadow.py collect` zou die als schaduwrij wegschrijven onder hun
   eigen poortnaam, en dan belandt een kandidaat van EEN methode (schoten-xG op
   football-data.co.uk) in dezelfde reeks als de kandidaten van TWEE methodes op Fotmob-xG.
   Dat is precies de vermenging die §5b bij `lijstlengte` en §1e bij `underdog_ruw` verbieden.
   Bijkomend: Fotmob geeft 401, dus zo'n rij zou niet afgewikkeld kunnen worden en als
   `te lang open` bij Run D terugkomen. De kandidaten staan wel volledig in `all_candidates`,
   waaruit `report.py` zowel de rangschikking van §5 als de lege stand van "Net niet" rendert.
2. De schoten-xG-kans gaat in het kalibratieblok NIET als `p_xg` mee, maar als een eigen sleutel
   `p_xg_schoten`. `p_xg` is in `data/calibration.jsonl` de Fotmob-xG-methode; een andere
   methode onder diezelfde naam wegschrijven maakt die reeks van 10.005 waarnemingen stil
   onleesbaar.
"""
import json
from datetime import date, datetime, timezone
from scripts import calibration, meetstand, model, ranking, teamnames

DAY = date(2026, 12, 7)
STATE = f"data/run-state/{DAY}-run-a.json"

rl = json.load(open("tmp-run/ra_dec07_runlist.json"))
probs = json.load(open("tmp-run/ra_dec07_probs.json"))
sel = json.load(open("tmp-run/ra_dec07_select.json"))
bx = json.load(open("tmp-run/ra_dec07_bx.json"))
odds_all = json.load(open("tmp-run/ra_dec07_odds.json"))
TIER = sel["tier"]

state = json.load(open(STATE))
state["parameters"] = {
    "MAX_DEEP_ANALYSES": ranking.max_deep_analyses(DAY),
    "MAX_SHORTLIST": ranking.max_shortlist(DAY),
    "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
    "MIN_ODDS": 1.30, "MAX_ODDS": 6.00, "dagsoort": "maandag",
    "meetstand_LAT_PP": meetstand.LAT_PP,
    "meetstand_MAX_METEN_PER_RUN": meetstand.MAX_METEN_PER_RUN,
    "opmerking": "MAX_SHORTLIST en de twee drempels staan hier voor de volledigheid; de "
                 "meetstand publiceert niets en selecteert op meetstand_LAT_PP.",
}
state["meetstand"] = {
    "actief": True, "sinds": str(meetstand.MEETSTAND_SINDS),
    "besluit": "gebruiker, 6 dec 2026 (§3 'Meetstand')",
    "methode_selecteert": "schoten-xG op football-data.co.uk (meetstand.xg_proxy_probs, uitweg c)",
    "methode_gelogd": "splitsmethode (meetstand.split_probs, uitweg b) — telt niet mee voor de selectie",
    "lat_pp": meetstand.LAT_PP,
    "in_picks_jsonl": 0,
    "schaduwrijen_geschreven": 0,
    "gemarkeerd_voor_slotkoers": 0,
    "waarom_nul": "77 selecties in de koersband over 6 duels; de hoogste edge is +9,60 pp "
                  "(Málaga +1 @2,20) en dat is 2,40 pp onder de lat van 12,0.",
    "poort_5": "niet meetbaar (meetstand) — één methode, dus geen bevestiging door een tweede",
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 401, dus geen contextblok",
    "poorten_6_8_9": "niet toegepast: de backtest van 6 dec waartegen deze reeks wordt gelegd "
                     "selecteerde op dezelfde vier regels zonder die remmen.",
}
state["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 401 — vandaag opnieuw gemeten, niet overgenomen",
    "sinds": "2026-12-02",
    "gemeten": {"api/data/matches?date=20261207": "HTTP 401",
                "api/data/leagues?id=47&season=2026/2027": "HTTP 401"},
    "gevolg": "geen xG, geen context, geen uitslagen, geen fixtures; §3 Meetstand is daarop het antwoord",
    "fixtures_deze_run": "The Odds API /events (0 credits), bevestigd door BetExplorer",
    "uitslagen_deze_run": "niet nodig — 0 open picks en 0 open schaduwrijen",
}

BUITEN = {c: "BUITEN DE RUNLIJST" for c in rl["buiten"]}
comps = {}
for naam in list(rl["mee"]) + list(rl["buiten"]):
    rows = rl["per_comp"].get(naam, [])
    if naam in BUITEN:
        from scripts import cups
        comps[naam] = {"status": "BUITEN DE RUNLIJST", "matches": [], "note": cups.reason(naam, DAY)}
        continue
    if not rows:
        comps[naam] = {"status": "GEEN WEDSTRIJD", "matches": [],
                       "note": "niets in het inzetvenster [08:00 NL 7 dec, 08:00 NL 8 dec); "
                               "bevestigd door The Odds API /events en BetExplorer"}
        continue
    matches = []
    for r in rows:
        key = f"{naam}|{r['home']} – {r['away']}"
        prec = probs[key]
        d = sel["per_duel"].get(key)
        # Koppel op BEIDE ploegnamen en met `meetstand.resolve` als terugval. Alleen op de
        # thuisnaam koppelen liet Kasimpasa SK – Goztepe vallen ("Kasimpasa" bij BetExplorer),
        # en dan mist dat duel stil zijn marktoordeel en zijn kalibratierij.
        kand = [b for b in bx.get(naam, {}).get("rows", []) if b["vandaag"]]
        bxrow = next((b for b in kand
                      if teamnames.norm(b["home"]) == teamnames.norm(r["home"])
                      and teamnames.norm(b["away"]) == teamnames.norm(r["away"])), None)
        if bxrow is None and kand:
            h = meetstand.resolve(r["home"], [b["home"] for b in kand])
            a = meetstand.resolve(r["away"], [b["away"] for b in kand])
            bxrow = next((b for b in kand if b["home"] == h and b["away"] == a), None)
        m = {"competition": naam, "match": f"{r['home']} – {r['away']}",
             "home": r["home"], "away": r["away"],
             "kickoff_utc": r["kickoff_utc"], "kickoff_nl": r["kickoff_nl"].split(" ")[1],
             "fixture_bron": "The Odds API /events" + (" + BetExplorer" if bxrow else ""),
             "bet": False, "tier": TIER if d else "NONE",
             "meetstand_methode": "schoten-xG" if prec["xg_proxy"] else "geen schoten",
             "lambdas": ({"schoten_xg": [prec["xg_proxy"]["lambda_home"], prec["xg_proxy"]["lambda_away"]]}
                         if prec["xg_proxy"] else {}),
             "p_split_1x2": ([prec["split"]["home"], prec["split"]["draw"], prec["split"]["away"]]
                             if prec["split"] else None),
             "markets_checked": sel["markets_checked"].get(key, {}),
             "odds_1x2": bxrow["odds"] if bxrow else None,
             "odds_1x2_bron": ("BetExplorer — marktgemiddelde, bookmaker niet herleidbaar"
                               if bxrow else "niet gevonden bij BetExplorer"),
             }
        if d:
            m["all_candidates"] = [
                {"market": c["market_base"], "selection": c["selection"], "odds": c["odds"],
                 "odds_raw": c["odds_raw"],
                 "odds_source": f"The Odds API — beste prijs {c['book']}"
                                + (f", beurs: {c['odds_raw']} bruto / {c['odds']} na 2% commissie"
                                   if c["is_exchange"] else ""),
                 "my_prob": c["my_prob"], "implied": round(1 / c["odds"], 5),
                 "edge_pp": c["edge_pp"], "edge_xg": c["edge_pp"], "edge_split": c["edge_split"],
                 "p_split": c["p_split"], "edge_robust_min": None,
                 "score": c["score"], "line": c["line"],
                 "failed_gate": "meetstand_lat",
                 "in_backtest_populatie": c["in_backtest_populatie"],
                 "poorten": {"odds": True, "tweede_methode": None, "context": None,
                             "robuustheid": None, "meetstand_lat": c["edge_pp"] >= meetstand.LAT_PP},
                 } for c in d["alle"]]
            m["candidates_evaluated"] = d["n_selecties"]
            m["reason"] = (f"MEETSTAND — geen bet: de sterkste van {d['n_selecties']} selecties is "
                           f"{d['beste']['market_base']} {d['beste']['selection']} @{d['beste']['odds']:.4f} "
                           f"op +{d['beste']['edge_pp']:.2f} pp, onder de lat van {meetstand.LAT_PP} pp.")
            if bxrow and prec["xg_proxy"] and prec["split"]:
                mk = calibration.devig(tuple(bxrow["odds"]))
                m["calibration"] = {
                    "market": [round(x, 5) for x in mk],
                    "p_xg_schoten": [prec["xg_proxy"]["home"], prec["xg_proxy"]["draw"], prec["xg_proxy"]["away"]],
                    "p_split": [prec["split"]["home"], prec["split"]["draw"], prec["split"]["away"]],
                    "bron_markt": "BetExplorer-marktgemiddelde, de-vigd (§6e)",
                    "let_op": "p_xg ONTBREEKT met opzet: Fotmob geeft 401, dus de gewone xG-methode "
                              "is deze run niet gedraaid. p_xg_schoten is de meetstandmethode en een "
                              "andere populatie.",
                }
        else:
            m["reason"] = (f"MEETSTAND — niet doorgerekend: {prec['xg_proxy_reden']}. "
                           "Dat is een gat in de meting, geen storing en geen actiepunt (§3 Meetstand, punt 2).")
        matches.append(m)
    if any(m.get("all_candidates") for m in matches):
        n = len(matches)
        comps[naam] = {"status": "GEANALYSEERD", "matches": matches,
                       "note": f"{n} duel, meetstand op schoten-xG, 0 bets (de meetstand publiceert niets)"
                               if n == 1 else
                               f"{n} duels, meetstand op schoten-xG, 0 bets (de meetstand publiceert niets)"}
    else:
        comps[naam] = {"status": "BUITEN DATADEKKING", "matches": matches,
                       "note": "football-data.co.uk heeft voor deze competitie geen schoten "
                               "(extra-bestand), en Fotmob geeft 401 — dus geen kansinput voor de "
                               "meetstandmethode. Prijzen zijn daarom niet ingekocht."}
state["competitions"] = comps
state["credits"] = {
    "markten_gekocht": {"h2h": 5, "spreads": 5, "totals": 5, "btts": 0, "double_chance": "uit de ±0.5-lijn van spreads"},
    "uitgegeven": 18, "waaraan": "5 bulk-aanroepen (h2h+spreads+totals) à 3 credits, plus 3 "
                                  "verspild aan een herstart na een AttributeError in het eigen runscript",
    "over": 9333, "plafond": 186, "plafond_bereikt": False,
    "niet_gekocht": odds_all["niet_gekocht"],
}
state["selectie_5b"] = {
    "kandidaten": sum(v["n_selecties"] for v in sel["per_duel"].values()),
    "boven_drempel": 0, "gepubliceerd": 0,
    "reden": "meetstand: §3 verbiedt publiceren, en bovendien haalde geen selectie de lat van 12,0 pp",
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("weggeschreven:", STATE)
for naam, c in comps.items():
    print(f"  {c['status']:22s} {naam:30s} {len(c['matches'])} duel(s)")
