"""Stage 6 — het voortgangsbestand van Run A, 1 jan 2027.

Eerste dag waarop par. 3 'Vanaf 1 januari 2027' bindt: de gemarkeerde schoten-xG-meetrijen
worden echte bets (strategie 'analyse', EUR 1), naast de prijsjachtbets. Meetstand dag 26,
prijsjacht dag 17.
"""
import json
from datetime import date
from scripts import calibration, cups, meetstand, prijsjacht, ranking

DAY = date(2027, 1, 1)
STATE = f"data/run-state/{DAY}-run-a.json"
SC = "tmp-run"

rl = json.load(open(f"{SC}/ra_jan01_runlist.json"))
probs = json.load(open(f"{SC}/ra_jan01_probs.json"))
sel = json.load(open(f"{SC}/ra_jan01_select.json"))
pj = json.load(open(f"{SC}/ra_jan01_prijsjacht.json"))
pjd = {f"{r['home']}|{r['away']}": r for r in json.load(open(f"{SC}/ra_jan01_prijsjacht_diag.json"))}
BETS = json.load(open(f"{SC}/ra_jan01_bets.json"))
sigs = json.load(open(f"{SC}/ra_jan01_sigs.json"))
pinr = {r["match"]: r for r in json.load(open(f"{SC}/ra_jan01_pinnacle.json"))}
TIER = sel["tier"]

ANALYSE = {f"{p['home']}|{p['away']}": p for p in BETS["analyse_picks"]}
PRIJS = {f"{p['home']}|{p['away']}": p for p in BETS["prijs_picks"]}

RUNLIST = [
    "Premier League (ENG)", "Serie A (ITA)", "La Liga (ESP)", "Bundesliga (GER)", "Ligue 1 (FRA)",
    "Championship (ENG)", "Eredivisie (NED)", "Primeira Liga (POR)", "Belgian Pro League (BEL)",
    "Süper Lig (TUR)", "Scottish Premiership (SCO)", "Danish Superliga (DEN)", "Ekstraklasa (POL)",
    "UEFA Champions League", "UEFA Europa League", "UEFA Conference League",
    "FA Cup (ENG)", "Coppa Italia (ITA)", "KNVB Beker (NED)", "DFB Pokal (GER)",
    "Copa del Rey (ESP)", "League Cup (ENG)",
]
mee, buiten = cups.filter_runlist({k: 0 for k in RUNLIST}, DAY)

# Ronden die wél op de kalender staan maar buiten het inzetvenster vallen (The Odds API /events).
BUITEN_VENSTER = {
    "Serie A (ITA)": "eerstvolgende duel 2 jan 11:30Z",
    "La Liga (ESP)": "eerstvolgende duel 2 jan 13:00Z",
    "Ligue 1 (FRA)": "eerstvolgende duel 2 jan 16:00Z",
    "Primeira Liga (POR)": "eerstvolgende duel 2 jan 20:30Z",
    "Scottish Premiership (SCO)": "eerstvolgende duel 2 jan 12:30Z",
    "FA Cup (ENG)": "derde ronde, 32 duels, eerstvolgende 8 jan 19:30Z",
    "League Cup (ENG)": "halve finales, eerstvolgende 12 jan 20:00Z",
    "Bundesliga (GER)": "eerstvolgende duel 8 jan 19:30Z",
    "Eredivisie (NED)": "eerstvolgende duel 8 jan 19:00Z",
    "Belgian Pro League (BEL)": "eerstvolgende duel 15 jan 19:45Z",
    "Süper Lig (TUR)": "eerstvolgende duel 15 jan 17:00Z",
    "UEFA Champions League": "eerstvolgende duel 19 jan 17:45Z",
    "UEFA Europa League": "eerstvolgende duel 21 jan 17:45Z",
    "DFB Pokal (GER)": "eerstvolgende duel 2 feb 19:45Z",
}

state = json.load(open(STATE))
state["parameters"] = {
    "MAX_DEEP_ANALYSES": ranking.max_deep_analyses(DAY),
    "MAX_SHORTLIST": ranking.max_shortlist(DAY),
    "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
    "MIN_ODDS": 1.30, "MAX_ODDS": 6.00, "dagsoort": "vrijdag (nieuwjaarsdag)",
    "meetstand_LAT_PP": meetstand.LAT_PP,
    "meetstand_MAX_METEN_PER_RUN": meetstand.MAX_METEN_PER_RUN,
    "meetstand_GELD_VANAF": meetstand.GELD_VANAF.isoformat(),
    "prijsjacht_MIN_EV": prijsjacht.MIN_EV,
    "prijsjacht_MAX_METEN_PER_RUN": prijsjacht.MAX_METEN_PER_RUN,
    "prijsjacht_BETS_PER_RUN": prijsjacht.BETS_PER_RUN,
    "prijsjacht_MAX_UUR": prijsjacht.MAX_UUR,
    "inzet_per_bet_eur": prijsjacht.eenheid_euro(DAY),
    "opmerking": (
        "VANDAAG BINDT meetstand.GELD_VANAF (1 jan 2027, besluit van de gebruiker van 30 dec): de "
        "gemarkeerde schoten-xG-meetrijen worden echte bets met strategie 'analyse' en EUR 1 inzet. "
        "Er is één meetrij boven de lat, dus MAX_METEN_PER_RUN (3) bindt niet en er is niets "
        "afgekapt; dezelfde rij is meteen de enige analysebet. prijsjacht_BETS_PER_RUN (3) bindt "
        "evenmin: één signaal boven de lat van 2,0%, dus één prijsbet. MAX_SHORTLIST (3 op vrijdag) "
        "en de twee drempels van par. 0 horen bij het oude modelspoor en binden vandaag niet — dat "
        "spoor selecteert op meetstand_LAT_PP. MAX_DEEP_ANALYSES (55 op vrijdag) bindt niet: "
        "13 duels in het venster en alle 13 doorgerekend. De inzet is voor BEIDE sporen EUR 1 "
        "(was EUR 5 tot en met 31 december)."),
}

alle_kand = [(c, v) for v in sel["per_duel"].values() for c in v["alle"]]
beste_overall, beste_duel = (max(alle_kand, key=lambda t: t[0]["edge_pp"]) if alle_kand else (None, None))
boven = [(c, v) for c, v in alle_kand if c["edge_pp"] >= meetstand.LAT_PP]
meetrijen = BETS["meet_schaduw"]          # rijen die NIET als pick zijn weggeschreven
alle_meetrijen = BETS["meetrijen_totaal"]

top_pin = [r["match"] for r in sorted((x for x in pinr.values() if x["verschil_pp"] is not None),
                                      key=lambda x: -x["verschil_pp"])]
pin_gem = (sum(r["verschil_pp"] for r in pinr.values() if r["verschil_pp"] is not None)
           / max(1, sum(1 for r in pinr.values() if r["verschil_pp"] is not None)))

state["meetstand"] = {
    "actief": True, "sinds": "2026-12-07", "dag_nummer": 26,
    "besluit": ("gebruiker, 6 dec 2026 (par. 3 'Meetstand'). De papieren meting liep t/m 31 dec "
                "2026 (besluit 27 dec); vanaf vandaag staat er geld op de gemarkeerde rijen "
                "(besluit 30 dec, par. 3 'Vanaf 1 januari 2027' en par. 6h). De vraag van punt 8 "
                "is daarmee beantwoord en wordt NIET opnieuw gesteld."),
    "methode_selecteert": "schoten-xG op football-data.co.uk (meetstand.xg_proxy_probs, uitweg c)",
    "methode_gelogd": "splitsmethode (meetstand.split_probs, uitweg b) — telt niet mee voor de selectie",
    "lat_pp": meetstand.LAT_PP,
    "in_picks_jsonl": len(BETS["analyse_picks"]),
    "duels_doorgerekend": len(sel["per_duel"]),
    "duels_in_het_venster": sum(len(v) for v in rl["per_comp"].values()),
    "meetrijen_totaal": alle_meetrijen,
    "schaduwrijen_geschreven": len(meetrijen),
    "analysebets": len(BETS["analyse_picks"]),
    "hoogste_edge_pp": beste_overall["edge_pp"] if beste_overall else None,
    "hoogste_edge_selectie": (f"{beste_duel['match']} · {beste_overall['market_base']} "
                              f"{beste_overall['selection']} @{beste_overall['odds']:.4f} "
                              f"({beste_overall['book']}) · +{beste_overall['edge_pp']:.2f} pp"
                              if beste_overall else None),
    "gemarkeerd_voor_slotkoers": 0,
    "analysebets_detail": [{"id": p["id"], "match": f"{p['home']} – {p['away']}",
                            "market": p["market"], "selection": p["selection"], "odds": p["odds"],
                            "my_prob": p["my_prob"], "edge_pp": p["edge_pp"],
                            "odds_source": p["odds_source"], "inzet_eur": 1} for p in BETS["analyse_picks"]],
    "waarom": (f"Dertien duels in het inzetvenster, alle dertien met een schoten-xG-kans én een "
               f"splitskans. {sum(v['n_selecties'] for v in sel['per_duel'].values())} selecties in "
               f"de koersband, waarvan {len(boven)} de lat van {meetstand.LAT_PP} pp halen — beide "
               f"op hetzelfde duel (Millwall – Wolverhampton Wanderers), dus één meetrij na regel 4 "
               f"(hoogstens één rij per duel, de hoogste selection_score). Die ene rij is vanaf "
               f"vandaag meteen een bet met EUR 1 inzet; er blijft geen schaduwrij over. De eerste "
               f"dag met duels sinds 30 december."),
    "poort_5": ("niet meetbaar (meetstand) — één methode, dus geen bevestiging door een tweede. De "
                "splitsmethode staat er naast gelogd: op deze rij geeft ze +10,5 pp, dus dezelfde "
                "kant. Ze telt niet mee voor de selectie."),
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 403, dus geen contextblok",
    "poorten_6_8_9": ("niet toegepast: de backtest van 6 dec waartegen deze reeks wordt gelegd "
                      "selecteerde op dezelfde vier regels zonder die remmen."),
    "afwijking_pinnacle_rangorde": top_pin,
    "afwijking_pinnacle_gemiddeld_pp": round(pin_gem, 2),
}

evs = sorted((d["beste_ev"] for d in pjd.values() if d["beste_ev"] is not None), reverse=True)
state["prijsjacht"] = {
    "actief": True, "sinds": "2026-12-16", "dag_nummer": 17,
    "besluit": "gebruiker, 16 dec 2026 (par. 3 Meetstand, regel 10-18)",
    "echte_bets_sinds": "2026-12-17 (regel 14)",
    "boek": "unibet_nl (de enige Nederlandse bookmaker van de gebruiker in The Odds API)",
    "min_ev": prijsjacht.MIN_EV,
    "odds_captured_at": BETS["captured_at"],
    "duels_met_prijzen": len(pjd),
    "duels_met_pinnacle": sum(1 for r in pjd.values() if r["pinnacle"]),
    "duels_met_unibet_nl": sum(1 for r in pjd.values() if r["unibet"]),
    "signalen": len(sigs["best"]), "bets": len(BETS["prijs_picks"]),
    "schaduwrijen": len(BETS["prijs_schaduw"]), "vertaler_gebruikt": 0,
    "inzet_per_bet_eur": 1, "inzet_per_bet_eenheden": 1,
    "beste_ev": evs[0] if evs else None,
    "beste_ev_selectie": ("Leeds United – Everton · 1X2 Everton wint @5,00 bij Unibet NL · +2,10% "
                          "boven de eerlijke Pinnacle-prijs (20,42% de-vigd). Het enige signaal "
                          "boven de lat."),
    "bets_detail": [{"id": p["id"], "match": f"{p['home']} – {p['away']}",
                     "market": p["market"], "selection": p["selection"], "odds": p["odds"],
                     "ev": p["ev"], "p_fair": p["my_prob"], "bron_eerlijk": p["bron_eerlijk"],
                     "book": p["book"], "inzet_eur": 1} for p in BETS["prijs_picks"]],
    "ev_verdeling": {"boven_2pct": sum(1 for e in evs if e >= 0.02),
                     "tussen_0_en_2pct": sum(1 for e in evs if 0 <= e < 0.02),
                     "onder_0": sum(1 for e in evs if e < 0),
                     "hoogste": evs[0] if evs else None, "laagste": evs[-1] if evs else None},
    "ev_per_duel": [{"match": f"{r['home']} – {r['away']}", "competition": r["comp"],
                     "beste_ev": r["beste_ev"], "beste_selectie": r["beste_sel"],
                     "unibet_markten": r["unibet_markten"], "boeken": r["boeken"]}
                    for r in sorted(pjd.values(), key=lambda r: -(r["beste_ev"] or -9))],
    "waarom": ("Eén signaal op dertien duels, en dat is een bet geworden: BETS_PER_RUN (3) bindt "
               "niet en er is niets afgekapt. De dekking is volledig — Pinnacle noteert alle "
               "dertien duels en Unibet NL ook, met h2h en totals, dus de vertaler was nergens "
               "nodig. De hoogste EV is +2,10% en de laagste −3,50%; twee van de dertien staan "
               "boven nul en één boven de lat van 2,0%. Een krappe dag: op twaalf van de dertien "
               "duels zit Unibet NL op of onder de eerlijke prijs."),
    "per_competitie": pj["per_comp"],
    "clusterzin": ("Betcity, Hommerson en Oranje Casino lopen meestal gelijk met Unibet; bij "
                   "Holland Casino, bet365, Circus en Toto zelf kijken (waarneming van de "
                   "gebruiker, regel 11)."),
}

state["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 403 (Cloudflare-botcontrole)",
    "sinds": "2026-12-02",
    "dagen_op_rij": 31,
    "gevolg": ("geen xG, geen context (poort 7 niet meetbaar), geen uitslagen via Fotmob, geen "
               "fixtures en geen marktvorm (scripts/marketform.py leest Fotmob) en geen "
               "voorbeschouwingsblok (par. 6b-5i, scripts/preview.py); par. 3 Meetstand is daarop "
               "het antwoord"),
    "understat": "niet geprobeerd — zie source-health.json",
    "fixtures_deze_run": ("ESPN site-API gaf 13 duels in het inzetvenster; The Odds API /events "
                          "bevestigde alle 13 op aftrap plus naam (12 Championship + 1 Premier "
                          "League). Twee van twee bronnen compleet, geen duel dat de ander mist."),
    "uitslagen_deze_run": ("niets af te wikkelen: Run B van 31 dec had alle picks en schaduwrijen "
                           "al afgerekend en er stond geen enkele open."),
}

comps = {}
for naam in RUNLIST:
    rows = rl["per_comp"].get(naam, [])
    if naam in buiten:
        comps[naam] = {"status": "BUITEN DE RUNLIJST", "matches": [], "note": cups.reason(naam, DAY)}
        continue
    if not rows:
        note = ("niets in het inzetvenster [08:00 NL 1 jan, 08:00 NL 2 jan); bevestigd door de "
                "ESPN site-API en The Odds API /events")
        if naam in BUITEN_VENSTER:
            note = (f"GEEN WEDSTRIJD in het inzetvenster, maar wél op de kalender: "
                    f"{BUITEN_VENSTER[naam]}. Die ronde valt buiten "
                    f"[08:00 NL 1 jan, 08:00 NL 2 jan) — geen gat en geen afkapping.")
        if naam == "Ekstraklasa (POL)":
            note = ("winterstop tot 29/30 januari 2027. De ESPN site-API kent geen "
                    "Ekstraklasa-code (pol.1 geeft HTTP 400; par. 'raad geen codes') en The Odds "
                    "API /events geeft nul toekomstige events op soccer_poland_ekstraklasa. "
                    "Twee bronnen, allebei leeg, en de hervattingsdatum staat in source-health.")
        if naam in ("Coppa Italia (ITA)", "Copa del Rey (ESP)", "KNVB Beker (NED)"):
            note = (f"GEEN WEDSTRIJD in het inzetvenster. Deze beker staat vandaag voor het eerst "
                    f"volgens de kalendergrens van par. 'tweede seizoenshelft' op de runlijst "
                    f"(1 jan t/m 30 juni) — sinds 16 dec deed hij al mee via cups.EARLY_START, dus "
                    f"dat verandert vandaag niets. ESPN gaf nul events; "
                    + ("The Odds API /events gaf eveneens nul."
                       if naam != "KNVB Beker (NED)"
                       else "The Odds API kent geen sportkey voor de KNVB Beker, dus ESPN is hier "
                            "de enige bron."))
        comps[naam] = {"status": "GEEN WEDSTRIJD", "matches": [], "note": note}
        continue
    matches = []
    for r in rows:
        key = f"{naam}|{r['home']} – {r['away']}"
        mkey = f"{r['home']}|{r['away']}"
        prec = probs.get(key)
        d = sel["per_duel"].get(key)
        dg = pjd.get(mkey)
        pr = pinr.get(f"{r['home']} – {r['away']}")
        abet, pbet = ANALYSE.get(mkey), PRIJS.get(mkey)
        m = {"competition": naam, "match": f"{r['home']} – {r['away']}",
             "home": r["home"], "away": r["away"],
             "kickoff_utc": r["kickoff_utc"], "kickoff_nl": r["kickoff_nl"],
             "fixture_bron": "ESPN site-API + The Odds API /events",
             "bet": bool(abet or pbet),
             "pick_id": [p["id"] for p in (abet, pbet) if p] or None,
             "tier": TIER if d else "NONE",
             "meetstand_methode": ("schoten-xG" if (prec and prec.get("xg_proxy")) else "geen schoten"),
             "basis_per_wedstrijd": (prec or {}).get("basis"),
             "lambdas": ({"schoten_xg": [prec["xg_proxy"]["lambda_home"], prec["xg_proxy"]["lambda_away"]]}
                         if prec and prec.get("xg_proxy") else {}),
             "p_split_1x2": ([prec["split"]["home"], prec["split"]["draw"], prec["split"]["away"]]
                             if prec and prec.get("split") else None),
             "markets_checked": sel["markets_checked"].get(key, {}),
             "prijsbron": (d or {}).get("prijsbron"),
             "pinnacle_devig_1x2": pr["markt_devig"] if pr else None,
             "pinnacle_bron": pr["bron"] if pr else None,
             "pinnacle_marge_pct": (pr or {}).get("marge_pct"),
             "afwijking_vs_pinnacle_pp": pr["verschil_pp"] if pr else None,
             "prijsjacht_signaal": ({"beste_ev": dg["beste_ev"], "beste_selectie": dg["beste_sel"],
                                     "bet": bool(pbet),
                                     "reden": ("gepubliceerd als bet (regel 14)" if pbet
                                               else "onder de lat van 2,0%")}
                                    if dg else None),
             "analysebet": ({"id": abet["id"], "market": abet["market"], "selection": abet["selection"],
                             "odds": abet["odds"], "my_prob": abet["my_prob"],
                             "edge_pp": abet["edge_pp"], "inzet_eur": 1} if abet else None),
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
                 "failed_gate": None if c["edge_pp"] >= meetstand.LAT_PP else "meetstand_lat",
                 "in_backtest_populatie": c["in_backtest_populatie"],
                 "poorten": {"odds": True, "tweede_methode": None, "context": None,
                             "robuustheid": None, "meetstand_lat": c["edge_pp"] >= meetstand.LAT_PP},
                 } for c in d["alle"]]
            m["candidates_evaluated"] = d["n_selecties"]
            delen = []
            if abet:
                delen.append(
                    f"BET (analyse, par. 3 'Vanaf 1 januari 2027'): {abet['market']} "
                    f"{abet['selection']} @{abet['odds']:.4f} ({abet['odds_source']}), eigen kans "
                    f"{abet['my_prob']*100:.1f}% tegen {abet['implied_prob']*100:.1f}% van de markt, "
                    f"+{abet['edge_pp']:.2f} pp. Hoogste selection_score van de "
                    f"{len(d['boven_de_lat'])} selecties van dit duel boven de meetlat van "
                    f"{meetstand.LAT_PP} pp (regel 4). Inzet 1 eenheid (EUR 1).")
            if pbet:
                delen.append(
                    f"BET (prijsjacht, regel 14): {pbet['market']} {pbet['selection']} "
                    f"@{pbet['odds']:.2f} bij Unibet NL, +{pbet['ev']*100:.2f}% boven de eerlijke "
                    f"prijs van {pbet['bron_eerlijk']}. Inzet 1 eenheid (EUR 1).")
            if not delen:
                delen.append(
                    f"GEEN BET: de sterkste van {d['n_selecties']} selecties is "
                    f"{d['beste']['market_base']} {d['beste']['selection']} "
                    f"@{d['beste']['odds']:.4f} op +{d['beste']['edge_pp']:.2f} pp, onder de "
                    f"meetlat van {meetstand.LAT_PP} pp"
                    + (f"; het beste prijsjachtsignaal staat op "
                       f"{dg['beste_ev']*100:+.2f}%, onder de lat van 2,0%."
                       if dg and dg.get("beste_ev") is not None else "."))
            elif not abet and d["boven_de_lat"]:
                delen.append("Let op: dit duel heeft wél selecties boven de meetlat.")
            elif not abet:
                delen.append(
                    f"Het analysespoor publiceert hier niets: de sterkste van "
                    f"{d['n_selecties']} modelselecties is {d['beste']['market_base']} "
                    f"{d['beste']['selection']} @{d['beste']['odds']:.4f} op "
                    f"+{d['beste']['edge_pp']:.2f} pp, onder de meetlat van {meetstand.LAT_PP} pp.")
            m["reason"] = " ".join(delen)
            if pr and pr.get("pinnacle_odds") and prec and prec.get("xg_proxy") and prec.get("split"):
                mk = calibration.devig(tuple(pr["pinnacle_odds"]))
                m["calibration"] = {
                    "market": [round(x, 5) for x in mk],
                    "p_xg_schoten": [prec["xg_proxy"]["home"], prec["xg_proxy"]["draw"], prec["xg_proxy"]["away"]],
                    "p_split": [prec["split"]["home"], prec["split"]["draw"], prec["split"]["away"]],
                    "bron_markt": "Pinnacle via The Odds API, de-vigd (par. 6e)",
                    "let_op": ("p_xg ONTBREEKT met opzet: Fotmob geeft 403, dus de gewone "
                               "xG-methode is deze run niet gedraaid. p_xg_schoten is de "
                               "meetstandmethode en een andere populatie."),
                }
        matches.append(m)
    n_door = sum(1 for mm in matches if mm.get("all_candidates"))
    n_abet = sum(1 for mm in matches if mm.get("analysebet"))
    n_pbet = sum(1 for mm in matches if mm.get("prijsjacht_signaal") and mm["prijsjacht_signaal"]["bet"])
    comps[naam] = {"status": "GEANALYSEERD", "matches": matches,
                   "note": (f"{len(matches)} duel(s), alle {n_door} doorgerekend op schoten-xG; "
                            f"{n_abet} analysebet(s), {n_pbet} prijsjachtbet(s). "
                            f"Prijsbron: The Odds API bulk (h2h+spreads+totals, regio eu); "
                            f"Pinnacle apart de-vigd voor stap 2 en het kalibratieblok.")}
state["competitions"] = comps

state["credits"] = {
    "markten_gekocht": {"h2h": 2, "spreads": 2, "totals": 2, "btts": 0,
                        "double_chance": "uit de ±0.5-lijn van spreads"},
    "uitgegeven": 6,
    "waaraan": ("2 bulk-aanroepen (h2h+spreads+totals, regio eu) à 3 credits voor de prijzen van "
                "de twee competities met duels. Stage 0 kostte niets: er stond geen pick en geen "
                "gemarkeerde schaduwrij zonder slotkoers open. De analysebet en de prijsbet van "
                "vandaag krijgen hun slotkoers morgen. football-data.co.uk, de ESPN site-API en de "
                "/events-route van The Odds API kosten niets."),
    "verspild": 0,
    "over": 19994, "plafond": 400, "plafond_bereikt": False,
    "maandtegoed": ("per 1 januari teruggezet naar 20.000 (par. 3 Meetstand punt 5 en punt 7); "
                    "stand bij het sluiten van december was 5.794."),
    "marktbalans": ("geslaagd op beide competities: elk kreeg in dezelfde bulk-aanroep een "
                    "doelpuntenmarkt (totals) én drie uitkomstmarkten (h2h plus de 0.0- en "
                    "±0.5-lijn uit spreads). Twee van twee."),
    "niet_gekocht": {"BTTS": ("niet opgevraagd — 2 credits per duel (26 voor deze dag) en geen van "
                              "beide sporen selecteert op BTTS (par. 1a stap 2)")},
}

state["selectie_5b"] = {
    "kandidaten": sum(v["n_selecties"] for v in sel["per_duel"].values()),
    "boven_drempel": 0,
    "gepubliceerd": len(BETS["analyse_picks"]) + len(BETS["prijs_picks"]),
    "boven_de_meetlat": len(boven),
    "duels_boven_de_meetlat": sum(1 for v in sel["per_duel"].values() if v["boven_de_lat"]),
    "gemarkeerd_voor_slotkoers": 0,
    "prijsjachtsignalen": len(sigs["best"]),
    "reden": ("Twee bets, uit twee sporen en op twee verschillende duels. Het analysespoor geeft er "
              "één: twee selecties boven de meetlat van 12,0 pp, beide op Millwall – Wolverhampton "
              "Wanderers, waarvan de hoogste selection_score de bet wordt (regel 4). Het "
              "prijsjachtspoor geeft er één: Everton @5,00 bij Unibet NL op +2,10%. De drempels van "
              "par. 0 (8,0 / 16,0 pp) binden vandaag nergens, want ze horen bij het oude modelspoor "
              "dat onder de meetstand niets publiceert."),
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("weggeschreven:", STATE)
for naam, c in comps.items():
    print(f"  {c['status']:22s} {naam:30s} {len(c['matches'])} duel(s)")
