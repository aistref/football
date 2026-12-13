"""Stage 6 — het voortgangsbestand van Run A, 13 dec 2026 (MEETSTAND, zevende dag).

Twee bewuste keuzes, beide om populaties gescheiden te houden (par. 1e, par. 5a, par. 5b), ongewijzigd
overgenomen van 7 t/m 9 dec:

1. GEEN `near_miss`-blokken voor de kandidaten die de lat NIET halen. `shadow.py collect` zou die
   als schaduwrij onder hun eigen poortnaam wegschrijven, en dan belandt een kandidaat van EEN
   methode (schoten-xG op football-data.co.uk) in dezelfde reeks als de kandidaten van TWEE
   methodes op Fotmob-xG. Dat is de vermenging die par. 5b bij `lijstlengte` en par. 1e bij
   `underdog_ruw` verbieden. Ze staan wel volledig in `all_candidates`.
   Wat de lat WEL haalt gaat via `meetstand.shadow_row` met `failed_gate = "meetstand"` naar
   `data/shadow.jsonl` — vandaag zeven rijen.
2. De schoten-xG-kans gaat in het kalibratieblok als `p_xg_schoten` en niet als `p_xg`.
"""
import json
from datetime import date
from scripts import calibration, cups, meetstand, ranking

DAY = date(2026, 12, 13)
STATE = f"data/run-state/{DAY}-run-a.json"

rl = json.load(open("tmp-run/ra_dec13_runlist.json"))
probs = json.load(open("tmp-run/ra_dec13_probs.json"))
sel = json.load(open("tmp-run/ra_dec13_select.json"))
mt = json.load(open("tmp-run/ra_dec13_match.json"))
odds_all = json.load(open("tmp-run/ra_dec13_odds.json"))
shadow = json.load(open("tmp-run/ra_dec13_shadow.json"))
TIER = sel["tier"]
gemarkeerd = [r for r in shadow if r["meten"]]

state = json.load(open(STATE))
state["parameters"] = {
    "MAX_DEEP_ANALYSES": ranking.max_deep_analyses(DAY),
    "MAX_SHORTLIST": ranking.max_shortlist(DAY),
    "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
    "MIN_ODDS": 1.30, "MAX_ODDS": 6.00, "dagsoort": "zondag",
    "meetstand_LAT_PP": meetstand.LAT_PP,
    "meetstand_MAX_METEN_PER_RUN": meetstand.MAX_METEN_PER_RUN,
    "opmerking": "MAX_SHORTLIST en de twee drempels staan hier voor de volledigheid; de "
                 "meetstand publiceert niets en selecteert op meetstand_LAT_PP.",
}
beste_overall, beste_duel = max(((c, v) for v in sel["per_duel"].values() for c in v["alle"]),
                                key=lambda t: t[0]["edge_pp"])
state["meetstand"] = {
    "actief": True, "sinds": str(meetstand.MEETSTAND_SINDS), "dag_nummer": 7,
    "besluit": "gebruiker, 6 dec 2026 (par. 3 'Meetstand')",
    "methode_selecteert": "schoten-xG op football-data.co.uk (meetstand.xg_proxy_probs, uitweg c)",
    "methode_gelogd": "splitsmethode (meetstand.split_probs, uitweg b) — telt niet mee voor de selectie",
    "lat_pp": meetstand.LAT_PP,
    "in_picks_jsonl": 0,
    "schaduwrijen_geschreven": len(shadow),
    "hoogste_edge_pp": beste_overall["edge_pp"],
    "hoogste_edge_selectie": f"{beste_duel['match']} · {beste_overall['market_base']} "
                             f"{beste_overall['selection']} @{beste_overall['odds']:.4f} "
                             f"({beste_overall['book']}) · +{beste_overall['edge_pp']:.2f} pp",
    "hoogste_score_selectie": f"{shadow[0]['match']} · {shadow[0]['market']} "
                              f"@{shadow[0]['odds']:.4f} · kans "
                              f"{shadow[0]['my_prob']*100:.1f}% · +{shadow[0]['edge_pp']:.2f} pp",
    "gemarkeerd_voor_slotkoers": len(gemarkeerd),
    "rijen": [{"id": r["id"], "match": r["match"], "market": r["market"], "odds": r["odds"],
               "my_prob": r["my_prob"], "edge_pp": r["edge_pp"],
               "edge_split": r.get("edge_split"), "meten": r["meten"]} for r in shadow],
    "waarom": (f"{sum(v['n_selecties'] for v in sel['per_duel'].values())} selecties in de "
               f"koersband over {len(sel['per_duel'])} doorgerekende duels, waarvan "
               f"{sum(len(v['boven_de_lat']) for v in sel['per_duel'].values())} boven de lat van "
               f"{meetstand.LAT_PP} pp in {len(shadow)} duels. Regel 4 van de meetstand houdt daar "
               f"één rij per duel van over, dus zeven meetrijen; de vijf hoogste zijn gemarkeerd "
               f"voor een slotkoers. Het schaduwlogboek telt nu 29 meetstandrijen: 0 op 7 dec, "
               f"2 op 8 dec, 1 op 9 dec, geen run op 10 en 11 dec, 19 op 12 dec (beide runs) en "
               f"deze 7."),
    "poort_5": ("niet meetbaar (meetstand) — één methode, dus geen bevestiging door een tweede. "
                "Ter informatie: van de zeven meetrijen wijst de splitsmethode er op VIER "
                "dezelfde kant op en op drie de andere kant (Osasuna -29,30, Estrela -16,37 en "
                "Trabzonspor -4,80 pp, waar de schoten-xG-methode +12 tot +25 pp ziet). Poort 5 "
                "zou dus drie van de zeven rijen hebben tegengehouden. Over de twee dagen samen "
                "staat de teller op 10 oneens van 19 rijen; dat is geen reden de lat te "
                "verzetten, want de backtest van 6 dec zegt dat de splitsmethode geen informatie "
                "draagt."),
    "poort_8_naast_de_lat": (
        "NIET TOEGEPAST, wel gemeten, en dit is de bevinding van vandaag. Zes van de zeven "
        "meetrijen staan op een underdog-kant met een marktkans ONDER sides.UNDERDOG_FLOOR "
        "(0,35), dus poort 8 zou er zes van zeven hebben geblokkeerd. Vier ervan zijn zware "
        "outsiders met een marktkans van 5 tot 6 procent: Osasuna +2.5 bij Real Madrid (5,2%), "
        "Telstar +2.5 bij PSV (6,3%), Estrela +2.25 bij Porto (5,8%) en Nacional bij Casa Pia "
        "(28,9%). De zevende is Fenerbahce - Trabzonspor, een doelpuntenmarkt zonder kant, waar "
        "de poort per definitie openstaat. Gisteren waren het drie van zeven. Par. 6f beschrijft "
        "precies dit mechanisme: het scoregrid rekent met twee onafhankelijke Poisson-"
        "verdelingen en kent geen wedstrijdverloop waarin de mindere ploeg wordt vastgezet, dus "
        "bij een duidelijke favoriet staat de handicap op de underdog te goedkoop. Lees deze "
        "zes dus niet als zes gevonden kansen."),
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 401, dus geen contextblok",
    "poorten_6_8_9": "niet toegepast: de backtest van 6 dec waartegen deze reeks wordt gelegd "
                     "selecteerde op dezelfde vier regels zonder die remmen.",
}
state["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 401 — vandaag opnieuw gemeten, niet overgenomen",
    "sinds": "2026-12-02",
    "dagen_op_rij": 12,
    "gevolg": "geen xG, geen context, geen uitslagen via Fotmob, geen fixtures; par. 3 Meetstand is "
              "daarop het antwoord",
    "fixtures_deze_run": "The Odds API /events (0 credits) gaf 41 duels en BetExplorer gaf "
                         "dezelfde 41; alle 41 zijn door beide bronnen bevestigd, en er is geen "
                         "duel dat de een heeft en de ander niet. Tweede dag op rij dat de twee "
                         "fixturebronnen het volledig eens zijn.",
    "uitslagen_deze_run": "GEEN VAN DE TWEE GEBRUIKELIJKE BRONNEN LEVERDE. Fotmob geeft 401 en "
                          "football-data.co.uk staat per competitie pas t/m 5 tot 9 dec, dus "
                          "geen van de negentien openstaande schaduwrijen van 12 dec stond erin "
                          "- gisteren kon die bron de rijen van 9 dec nog wel afwikkelen. "
                          "Uitgeweken naar de ESPN site-API, die op 6 dec al als werkend is "
                          "gemeten en in source-health staat: 93 duels over 30 competities, "
                          "alle negentien eenduidig gekoppeld en alle negentien op FT. Nul "
                          "credits. Dat is een derde uitslagbron naast de twee bekende, en de "
                          "eerste keer dat ze onder de meetstand nodig was.",
}
state["poort_8_meting"] = json.load(open("tmp-run/ra_dec13_poort8.json"))

comps = {}
for naam in list(rl["mee"]) + list(rl["buiten"]):
    rows = rl["per_comp"].get(naam, [])
    if naam in rl["buiten"]:
        comps[naam] = {"status": "BUITEN DE RUNLIJST", "matches": [], "note": cups.reason(naam, DAY)}
        continue
    if not rows:
        comps[naam] = {"status": "GEEN WEDSTRIJD", "matches": [],
                       "note": "niets in het inzetvenster [08:00 NL 13 dec, 08:00 NL 14 dec); "
                               "bevestigd door The Odds API /events en BetExplorer"}
        continue
    matches = []
    for r in rows:
        key = f"{naam}|{r['home']} – {r['away']}"
        prec = probs[key]
        d = sel["per_duel"].get(key)
        bxrow = mt["koppeling"].get(key)
        srow = next((s for s in shadow if s["match"] == f"{r['home']} – {r['away']}"), None)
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
             "prijsbron": (d or {}).get("prijsbron"),
             "odds_1x2": bxrow["odds"] if bxrow else None,
             "odds_1x2_bron": (f"BetExplorer — marktgemiddelde over {bxrow['books']} boeken, "
                               "bookmaker niet herleidbaar" if bxrow
                               else "niet gevonden bij BetExplorer"),
             }
        if srow:
            m["meetstand_rij"] = {"id": srow["id"], "market": srow["market"], "odds": srow["odds"],
                                  "my_prob": srow["my_prob"], "edge_pp": srow["edge_pp"],
                                  "edge_split": srow.get("edge_split"), "meten": srow["meten"],
                                  "failed_gate": "meetstand"}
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
                 "failed_gate": None if c["edge_pp"] >= meetstand.LAT_PP else "meetstand_lat",
                 "in_backtest_populatie": c["in_backtest_populatie"],
                 "poorten": {"odds": True, "tweede_methode": None, "context": None,
                             "robuustheid": None, "meetstand_lat": c["edge_pp"] >= meetstand.LAT_PP},
                 } for c in d["alle"]]
            m["candidates_evaluated"] = d["n_selecties"]
            if srow:
                m["reason"] = (f"MEETSTAND — geen bet (de meetstand publiceert niets), maar wel een "
                               f"meetrij: {srow['market']} @{srow['odds']:.4f} op "
                               f"+{srow['edge_pp']:.2f} pp, boven de lat van {meetstand.LAT_PP} pp."
                               + (" Gemarkeerd voor een slotkoers." if srow["meten"] else
                                  " NIET gemarkeerd: buiten de vijf hoogste van deze run "
                                  "(meetstand.MAX_METEN_PER_RUN)."))
            else:
                m["reason"] = (f"MEETSTAND — geen bet en geen meetrij: de sterkste van "
                               f"{d['n_selecties']} selecties is {d['beste']['market_base']} "
                               f"{d['beste']['selection']} @{d['beste']['odds']:.4f} op "
                               f"+{d['beste']['edge_pp']:.2f} pp, onder de lat van {meetstand.LAT_PP} pp.")
            if bxrow and prec["xg_proxy"] and prec["split"]:
                mk = calibration.devig(tuple(bxrow["odds"]))
                m["calibration"] = {
                    "market": [round(x, 5) for x in mk],
                    "p_xg_schoten": [prec["xg_proxy"]["home"], prec["xg_proxy"]["draw"], prec["xg_proxy"]["away"]],
                    "p_split": [prec["split"]["home"], prec["split"]["draw"], prec["split"]["away"]],
                    "bron_markt": "BetExplorer-marktgemiddelde, de-vigd (par. 6e)",
                    "let_op": "p_xg ONTBREEKT met opzet: Fotmob geeft 401, dus de gewone xG-methode "
                              "is deze run niet gedraaid. p_xg_schoten is de meetstandmethode en een "
                              "andere populatie.",
                }
        else:
            m["reason"] = (f"MEETSTAND — niet doorgerekend: {prec['xg_proxy_reden']}. "
                           "Dat is een gat in de meting, geen storing en geen actiepunt "
                           "(par. 3 Meetstand, punt 2).")
        matches.append(m)
    n_rij = sum(1 for m in matches if m.get("meetstand_rij"))
    if any(m.get("all_candidates") for m in matches):
        prijs = {m.get("prijsbron") for m in matches if m.get("prijsbron")}
        comps[naam] = {"status": "GEANALYSEERD", "matches": matches,
                       "note": f"{len(matches)} duel(s), meetstand op schoten-xG, 0 bets (de "
                               f"meetstand publiceert niets) en {n_rij} meetrij(en) in het "
                               f"schaduwlogboek"
                               + (f". Prijsbron: {', '.join(sorted(prijs))}" if prijs else "")}
    else:
        comps[naam] = {"status": "BUITEN DATADEKKING", "matches": matches,
                       "note": "football-data.co.uk geeft voor Polen geen schoten (de Ekstraklasa "
                               "staat niet in de mmz4281-divisies maar in een extra bestand "
                               "zonder schotenkolommen), en Fotmob geeft voor de twaalfde meting op rij 401 — "
                               "dus geen kansinput voor de methode waarop de meetstand "
                               "selecteert. Prijzen zijn daarom niet ingekocht. De splitsmethode "
                               "werkte hier wél en staat per duel in `p_split_1x2`, maar die "
                               "selecteert onder de meetstand niet (par. 3 Meetstand punt 2). Dat is "
                               "een gat in de meting, geen storing en geen actiepunt."}
state["competitions"] = comps
state["credits"] = {
    "markten_gekocht": {"h2h": 1, "spreads": 1, "totals": 1, "btts": 0,
                        "double_chance": "uit de ±0.5-lijn van spreads"},
    "uitgegeven": 201,
    "waaraan": "11 bulk-aanroepen (h2h+spreads+totals) à 3 credits = 33, plus 168 credits in 18 "
               "aanroepen voor de tien slotkoersen van Stage 0 (shadow); /events kostte 0 "
               "credits en football-data.co.uk en de ESPN site-API kosten niets",
    "over": 9017, "plafond": odds_all["cap"], "plafond_bereikt": False,
    "niet_gekocht": odds_all["niet_gekocht"],
}
state["selectie_5b"] = {
    "kandidaten": sum(v["n_selecties"] for v in sel["per_duel"].values()),
    "boven_drempel": 0, "gepubliceerd": 0,
    "boven_de_meetlat": sum(len(v["boven_de_lat"]) for v in sel["per_duel"].values()),
    "duels_boven_de_meetlat": len(shadow),
    "gemarkeerd_voor_slotkoers": len(gemarkeerd),
    "reden": "meetstand: par. 3 verbiedt publiceren. Wat de meetlat van 12,0 pp haalt gaat als "
             "meetrij naar het schaduwlogboek; de vijf hoogste krijgen morgen een slotkoers.",
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("weggeschreven:", STATE)
for naam, c in comps.items():
    print(f"  {c['status']:22s} {naam:30s} {len(c['matches'])} duel(s)")
