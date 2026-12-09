"""Stage 6 — het voortgangsbestand van Run B, 9 dec 2026 (MEETSTAND).

Dezelfde twee bewuste keuzes als Run A van vandaag (zie tmp-run/ra_dec09_state.py):
 1. GEEN `near_miss`-blokken, zodat `shadow.py collect` geen kandidaat van EEN methode in de
    reeksen van TWEE methodes schrijft (§1e, §5b) en er geen rij ontstaat die tijdens de
    Fotmob-storing niet afgewikkeld kan worden. De kandidaten staan volledig in
    `all_candidates`, waaruit report.py de rangschikking van §5 rendert.
 2. De schoten-xG-kans gaat in het kalibratieblok als `p_xg_schoten` en niet als `p_xg`.
"""
import json
from datetime import date
from scripts import calibration, meetstand, oddsapi, ranking

DAY = date(2026, 12, 9)
STATE = f"data/run-state/{DAY}-run-b.json"

dl = json.load(open("tmp-run/rb_dec09_daylist.json"))
rl = json.load(open("tmp-run/rb_dec09_runlist.json"))
probs = json.load(open("tmp-run/rb_dec09_probs.json"))
sel = json.load(open("tmp-run/rb_dec09_select.json"))
odds_all = json.load(open("tmp-run/rb_dec09_odds.json"))
TIER = sel["tier"]

GEEN_SPORTKEY = {"Czech First League (CZE)", "Croatian HNL (CRO)", "Hungarian NB I (HUN)",
                 "Romanian SuperLiga (ROU)", "Keuken Kampioen Divisie (NED)"}

state = json.load(open(STATE))
state["parameters"] = {
    "MAX_DEEP_ANALYSES": ranking.max_deep_analyses(DAY),
    "MAX_SHORTLIST": ranking.max_shortlist(DAY),
    "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
    "MIN_ODDS": 1.30, "MAX_ODDS": 6.00, "dagsoort": "woensdag",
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
    "in_picks_jsonl": 0, "schaduwrijen_geschreven": 1, "gemarkeerd_voor_slotkoers": 1,
    "meetrij": {
        "id": "shadow-2026-12-09-b-meet-andorra-cf-mallorca-andorra-cf-dnb",
        "duel": "Andorra CF – Mallorca", "markt": "Draw No Bet — Andorra CF (DNB)",
        "koers": 1.8722, "koers_bruto": 1.91, "boek": "Matchbook (beurs, 2% commissie)",
        "eigen_kans": 0.6806, "edge_pp": 14.65, "edge_split": -11.51,
        "boven_de_lat_in_dit_duel": 3,
        "poort_5_zou_blokkeren": True, "poort_8_zou_blokkeren": False,
        "waarom": "3 selecties boven de lat in dit duel; deze heeft de hoogste selection_score "
                  "(4,986) terwijl 1X2 Andorra de hoogste edge heeft (+16,59 pp, score 4,534) — "
                  "§1a kiest op score en niet op edge.",
    },
    "poort_5": "niet meetbaar (meetstand) — één methode, dus geen bevestiging door een tweede",
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 401, dus geen contextblok",
    "poorten_6_8_9": "niet toegepast: de backtest van 6 dec waartegen deze reeks wordt gelegd "
                     "selecteerde op dezelfde vier regels zonder die remmen.",
    "methode_eens": {"selecties_met_beide": 91, "zelfde_teken": 40,
                     "gemiddeld_verschil_pp": 13.99,
                     "per_duel": {"US Catanzaro 1929 – Virtus Entella": "10/11",
                                  "Hellas Verona – Avellino": "9/13",
                                  "Palermo – Cremonese": "9/13",
                                  "Empoli – Südtirol": "5/10",
                                  "Arezzo – Cesena FC": "4/12",
                                  "CD Castellón – SD Eibar": "3/9",
                                  "Andorra CF – Mallorca": "0/10",
                                  "Granada CF – Tenerife": "0/13"},
                     "opmerking": "44% eens tegen 59% gisteren, en het gemiddelde absolute "
                                  "verschil is van 9,91 naar 13,99 pp gegaan. Twee duels staan op "
                                  "NUL van de selecties eens over het teken."},
    "conversie_andorra": {
        "vraag": "waarom lopen de twee methodes op dit duel maximaal uiteen",
        "andorra_schoten_op_doel": 91, "andorra_doelpunten": 21,
        "andorra_conversie": 0.231, "competitie_conversie": 0.308,
        "rang_conversie": "19e van 22 in de Segunda División",
        "andorra_schoten_totaal": 249, "andorra_duels": 16,
        "mallorca_uit": "4 tegendoelpunten in 8 uitduels, vijf keer de nul",
        "gevolg": "de schoten-xG-methode betaalt Andorra voor het volume (lambda 1,70 thuis), de "
                  "splitsmethode voor de uitkomst tegen deze verdediging (lambda 0,48). Dat is "
                  "dezelfde grootheid met twee antwoorden die 26 procentpunt uiteen liggen.",
    },
}
state["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 401 — vandaag opnieuw gemeten, niet overgenomen",
    "sinds": "2026-12-02",
    "gemeten": {"api/data/matches?date=20261209": "HTTP 401",
                "api/data/leagues?id=86&season=2025/2026": "HTTP 401",
                "scripts/idcheck.py": "33 van de 33 id's geeft HTTP 401; afsluitcode 1"},
    "idcheck_lezing": "De afsluitcode 1 komt deze run volledig uit de 401 en NIET uit een fout id: "
                      "alle 33 id's falen op dezelfde HTTP-status, niet één op een lege stand. "
                      "De id's van de Run B-runlijst zijn wel tegen data/coverage.json gelegd en "
                      "kloppen daarmee, Serie B inbegrepen (86, niet 56).",
    "gevolg": "geen xG, geen context, geen uitslagen, geen fixtures; §3 Meetstand is daarop het antwoord",
    "fixtures_deze_run": "The Odds API /events (0 credits) + BetExplorer; BetExplorer is de ENIGE "
                         "fixturebron voor de vijf competities zonder sportkey",
    "uitslagen_deze_run": "niet nodig — 0 open picks en 0 open schaduwrijen; Run A van vandaag "
                          "heeft de twee meetrijen van 8 dec afgewikkeld (QPR 0-1, Ascoli 3-3)",
}

comps = {}
for naam in rl["mee"]:
    rows = dl["per_comp"].get(naam, [])
    if not rows:
        bron = ("BetExplorer (geen sportkey bij The Odds API)" if naam in GEEN_SPORTKEY
                else "The Odds API /events en BetExplorer")
        comps[naam] = {"status": "GEEN WEDSTRIJD", "matches": [],
                       "note": "niets in het inzetvenster [08:00 NL 9 dec, 08:00 NL 10 dec); "
                               f"bevestigd door {bron}"}
        continue
    matches = []
    for r in rows:
        key = f"{naam}|{r['home']} – {r['away']}"
        prec = probs[key]
        d = sel["per_duel"].get(key)
        bxrow = r.get("bx")
        bron = ("The Odds API /events" + (" + BetExplorer" if bxrow else "")
                if r["fixture_source"] == "oddsapi_events"
                else "BetExplorer (enige bron — geen sportkey bij The Odds API)")
        m = {"competition": naam, "match": f"{r['home']} – {r['away']}",
             "home": r["home"], "away": r["away"],
             "kickoff_utc": r["kickoff_utc"], "kickoff_nl": r["kickoff_nl"].split(" ")[1],
             "fixture_bron": bron,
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
                 # Alleen een selectie die de meetlat NIET haalt, is op die lat gesneuveld.
                 # Haalt hij hem wel, dan is er niets dat hem tegenhield (de meetstand
                 # publiceert niet, dat is §3 en geen poort) en hoort `failed_gate` leeg.
                 "failed_gate": None if c["edge_pp"] >= meetstand.LAT_PP else "meetstand_lat",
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
                       "note": f"{n} duel{'' if n == 1 else 's'}, meetstand op schoten-xG, "
                               "0 bets (de meetstand publiceert niets)"}
    else:
        reden = ("football-data.co.uk dekt deze competitie niet"
                 if naam in ("Croatian HNL (CRO)", "Keuken Kampioen Divisie (NED)")
                 else "football-data.co.uk heeft deze competitie alleen als extra-bestand en die "
                      "hebben geen schoten")
        comps[naam] = {"status": "BUITEN DATADEKKING", "matches": matches,
                       "note": f"{reden}, en Fotmob geeft 401 — dus geen kansinput voor de "
                               "meetstandmethode. Prijzen zijn daarom niet ingekocht."}
state["competitions"] = comps
state["credits"] = {
    "markten_gekocht": {"h2h": 2, "spreads": 2, "totals": 2, "btts": 0,
                        "double_chance": "uit de ±0.5-lijn van spreads"},
    "uitgegeven": 6,
    "waaraan": "2 bulk-aanroepen (h2h+spreads+totals) à 3 credits; 12 /events-aanroepen voor 0 credits",
    "over": 9270, "plafond": odds_all["cap"], "plafond_bereikt": False,
    "niet_gekocht": odds_all["niet_gekocht"],
}
state["selectie_5b"] = {
    "kandidaten": sum(v["n_selecties"] for v in sel["per_duel"].values()),
    "boven_drempel": 3, "gepubliceerd": 0,
    "boven_de_meetlat": 3, "duels_met_een_rij": 1,
    "reden": "meetstand: §3 verbiedt publiceren. Drie selecties haalden de lat van 12,0 pp, alle "
             "drie in hetzelfde duel; daarvan gaat er één als meetrij de schaduw in (regel 4).",
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("weggeschreven:", STATE)
for naam, c in comps.items():
    print(f"  {c['status']:22s} {naam:32s} {len(c['matches'])} duel(s)")
