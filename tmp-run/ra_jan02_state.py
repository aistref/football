"""Stage 6 — het voortgangsbestand van Run A, 2 jan 2027.

Meetstand dag 27, prijsjacht dag 18. Tweede dag waarop `meetstand.GELD_VANAF` bindt: de
gemarkeerde schoten-xG-meetrijen zijn echte bets (strategie 'analyse', EUR 1), naast de
prijsjachtbets. Vandaag binden BEIDE plafonds voor het eerst sinds het besluit van 30 december:
acht duels hebben een selectie boven de meetlat en er worden er drie bet (MAX_METEN_PER_RUN), en
er zijn drie prijsjachtsignalen boven de lat, wat precies BETS_PER_RUN is.
"""
import json
from datetime import date
from scripts import calibration, cups, meetstand, prijsjacht, ranking

DAY = date(2027, 1, 2)
STATE = f"data/run-state/{DAY}-run-a.json"
SC = "tmp-run"

rl = json.load(open(f"{SC}/ra_jan02_runlist.json"))
probs = json.load(open(f"{SC}/ra_jan02_probs.json"))
sel = json.load(open(f"{SC}/ra_jan02_select.json"))
pj = json.load(open(f"{SC}/ra_jan02_prijsjacht.json"))
pjd = {f"{r['home']}|{r['away']}": r for r in json.load(open(f"{SC}/ra_jan02_prijsjacht_diag.json"))}
BETS = json.load(open(f"{SC}/ra_jan02_bets.json"))
sigs = json.load(open(f"{SC}/ra_jan02_sigs.json"))
pinr = {r["match"]: r for r in json.load(open(f"{SC}/ra_jan02_pinnacle.json"))}
evjs = json.load(open(f"{SC}/ra_jan02_events.json"))["events"]
TIER = sel["tier"]

ANALYSE = {f"{p['home']}|{p['away']}": p for p in BETS["analyse_picks"]}
# De prijsjachtpicks dragen de ploegnamen van The Odds API ("CA Osasuna"), de daglijst die van
# ESPN ("Osasuna"). Koppel daarom ook op de AFTRAP, anders valt een prijsbet stil buiten de
# wedstrijdrij in `data/run-state/` en toont het dagrapport hem niet bij het duel.
PRIJS = {f"{p['home']}|{p['away']}": p for p in BETS["prijs_picks"]}


def prijsbet_van(home, away, kickoff_utc, competition):
    """De prijsjachtpick bij een duel van de ESPN-daglijst, of None.

    Eerst op naam, daarna op (competitie, aftrapmoment) PLUS naamgelijkenis — en dat laatste mag
    precies één kandidaat opleveren. Zonder die naam-eis pakt een sleutel op het aftrapmoment
    alleen bij een volle zaterdag het verkeerde duel: op 2 januari trappen vijf Premier
    League-duels tegelijk om 16:00 NL af, en een eerste versie van dit script hing de
    Brentford-pick daardoor aan alle vijf.
    """
    hit = PRIJS.get(f"{home}|{away}")
    if hit:
        return hit
    from scripts.runwindow import parse_kickoff
    want = parse_kickoff(kickoff_utc)
    kand = [p for p in BETS["prijs_picks"]
            if p.get("competition") == competition
            and parse_kickoff(p["kickoff"]) == want
            and (_lijkt(home, p["home"]) or _lijkt(away, p["away"]))]
    return kand[0] if len(kand) == 1 else None


def _lijkt(x, y):
    from scripts import teamnames
    return (teamnames.norm(x) == teamnames.norm(y)
            or teamnames.is_abbreviation(x, y) or teamnames.is_abbreviation(y, x))

RUNLIST = [
    "Premier League (ENG)", "Serie A (ITA)", "La Liga (ESP)", "Bundesliga (GER)", "Ligue 1 (FRA)",
    "Championship (ENG)", "Eredivisie (NED)", "Primeira Liga (POR)", "Belgian Pro League (BEL)",
    "Süper Lig (TUR)", "Scottish Premiership (SCO)", "Danish Superliga (DEN)", "Ekstraklasa (POL)",
    "UEFA Champions League", "UEFA Europa League", "UEFA Conference League",
    "FA Cup (ENG)", "Coppa Italia (ITA)", "KNVB Beker (NED)", "DFB Pokal (GER)",
    "Copa del Rey (ESP)", "League Cup (ENG)",
]
mee, buiten = cups.filter_runlist({k: 0 for k in RUNLIST}, DAY)

VENSTER = "[08:00 NL 2 jan, 08:00 NL 3 jan)"

state = json.load(open(STATE))
state["parameters"] = {
    "MAX_DEEP_ANALYSES": ranking.max_deep_analyses(DAY),
    "MAX_SHORTLIST": ranking.max_shortlist(DAY),
    "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
    "MIN_ODDS": 1.30, "MAX_ODDS": 6.00, "dagsoort": "zaterdag",
    "meetstand_LAT_PP": meetstand.LAT_PP,
    "meetstand_MAX_METEN_PER_RUN": meetstand.MAX_METEN_PER_RUN,
    "meetstand_GELD_VANAF": meetstand.GELD_VANAF.isoformat(),
    "prijsjacht_MIN_EV": prijsjacht.MIN_EV,
    "prijsjacht_MAX_METEN_PER_RUN": prijsjacht.MAX_METEN_PER_RUN,
    "prijsjacht_BETS_PER_RUN": prijsjacht.BETS_PER_RUN,
    "prijsjacht_MAX_UUR": prijsjacht.MAX_UUR,
    "inzet_per_bet_eur": prijsjacht.eenheid_euro(DAY),
    "opmerking": (
        "Beide betplafonds binden vandaag, en dat is nieuw sinds het besluit van 30 december. "
        "Acht van de 26 duels hebben minstens één selectie boven meetstand_LAT_PP (12,0 pp); na "
        "regel 4 (hoogstens één rij per duel) zijn dat acht meetrijen, en MAX_METEN_PER_RUN (3) "
        "kapt ze af tot drie analysebets — de vijf overige gaan als schaduwrij met meten=false "
        "naar data/shadow.jsonl en krijgen dus géén slotkoers. Het prijsjachtspoor geeft drie "
        "signalen boven de lat van 2,0%, precies prijsjacht_BETS_PER_RUN (3), dus daar is niets "
        "afgekapt. MAX_SHORTLIST (5 op zaterdag) en de twee drempels van par. 0 horen bij het "
        "oude modelspoor en binden vandaag niet. MAX_DEEP_ANALYSES (55 op zaterdag) bindt niet: "
        "26 duels in het venster en alle 26 doorgerekend. Inzet EUR 1 per bet voor beide sporen."),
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
    "actief": True, "sinds": "2026-12-07", "dag_nummer": 27,
    "besluit": ("gebruiker, 6 dec 2026 (par. 3 'Meetstand'). Sinds 1 jan 2027 staat er geld op de "
                "gemarkeerde rijen (besluit 30 dec, par. 3 'Vanaf 1 januari 2027' en par. 6h). De "
                "vraag van punt 8 is beantwoord en wordt niet opnieuw gesteld."),
    "methode_selecteert": "schoten-xG op football-data.co.uk (meetstand.xg_proxy_probs, uitweg c)",
    "methode_gelogd": "splitsmethode (meetstand.split_probs, uitweg b) — telt niet mee voor de selectie",
    "lat_pp": meetstand.LAT_PP,
    "in_picks_jsonl": len(BETS["analyse_picks"]),
    "duels_doorgerekend": len(sel["per_duel"]),
    "duels_in_het_venster": sum(len(v) for v in rl["per_comp"].values()),
    "meetrijen_totaal": alle_meetrijen,
    "schaduwrijen_geschreven": len(meetrijen),
    "analysebets": len(BETS["analyse_picks"]),
    "afgekapt_door_max_meten": alle_meetrijen - len(BETS["analyse_picks"]),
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
    "afgekapte_meetrijen": [{"id": r["id"], "match": r["match"], "market": r["market"],
                             "odds": r["odds"], "edge_pp": r["edge_pp"], "meten": r["meten"]}
                            for r in meetrijen],
    "waarom": (f"Zesentwintig duels in het inzetvenster, alle zesentwintig met een schoten-xG-kans "
               f"én een splitskans — de volste dag van de meetstand tot nu toe. "
               f"{sum(v['n_selecties'] for v in sel['per_duel'].values())} selecties in de "
               f"koersband, waarvan {len(boven)} de lat van {meetstand.LAT_PP} pp halen, verdeeld "
               f"over {sum(1 for v in sel['per_duel'].values() if v['boven_de_lat'])} duels. Na "
               f"regel 4 blijven er acht meetrijen over en MAX_METEN_PER_RUN kapt ze af tot drie "
               f"bets. Alle acht staan op de zwakkere ploeg met een handicap — zie "
               f"'afwijking_pinnacle' hieronder, want dat is precies de kant waar deze methode "
               f"het verst van Pinnacle af staat."),
    "poort_5": ("niet meetbaar (meetstand) — één methode, dus geen bevestiging door een tweede. De "
                "splitsmethode staat ernaast gelogd en wijst bij TWEE van de drie bets dezelfde "
                "kant op (Coventry +14,4 pp, Santa Clara +36,3 pp) en bij de derde de andere kant "
                "(Espanyol −4,5 pp). Ze telt niet mee voor de selectie, maar onder de volle regels "
                "van par. 1 zou poort 5 de Espanyol-bet hebben tegengehouden."),
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 403, dus geen contextblok",
    "poorten_6_8_9": ("niet toegepast: de backtest van 6 dec waartegen deze reeks wordt gelegd "
                      "selecteerde op dezelfde vier regels zonder die remmen. LET OP dat poort 8 "
                      "(underdog) en poort 9 (Under) vandaag wél hadden kunnen binden: alle drie "
                      "de analysebets staan op de zwakkere kant."),
    "afwijking_pinnacle_rangorde": top_pin,
    "afwijking_pinnacle_gemiddeld_pp": round(pin_gem, 2),
}

evs = sorted((d["beste_ev"] for d in pjd.values() if d["beste_ev"] is not None), reverse=True)
state["prijsjacht"] = {
    "actief": True, "sinds": "2026-12-16", "dag_nummer": 18,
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
    "beste_ev_selectie": ("Real Sociedad – CA Osasuna · 1X2 Osasuna wint @5,50 bij Unibet NL · "
                          "+5,27% boven de eerlijke Pinnacle-prijs (19,14% de-vigd). Het hoogste "
                          "signaal van de achttien prijsjachtdagen tot nu toe."),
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
    "waarom": ("Drie signalen op 26 duels, en alle drie zijn een bet geworden: dat is precies "
               "BETS_PER_RUN (3), dus het plafond bindt zonder iets af te kappen. De dekking is "
               "volledig — Pinnacle noteert alle 26 duels en Unibet NL ook, met h2h en totals, dus "
               "de vertaler was nergens nodig. De hoogste EV is +5,27% en de laagste −5,71%; zes "
               "van de 26 staan boven nul en drie boven de lat van 2,0%. Alle drie de signalen "
               "zitten op een uitkomst die Unibet NL ruim prijst: twee keer de underdog en één "
               "keer het gelijkspel."),
    "per_competitie": pj["per_comp"],
    "clusterzin": ("Betcity, Hommerson en Oranje Casino lopen meestal gelijk met Unibet; bij "
                   "Holland Casino, bet365, Circus en Toto zelf kijken (waarneming van de "
                   "gebruiker, regel 11)."),
}

state["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 403 (Cloudflare-botcontrole)",
    "sinds": "2026-12-02",
    "dagen_op_rij": 32,
    "gevolg": ("geen xG, geen context (poort 7 niet meetbaar), geen fixtures en geen marktvorm "
               "(scripts/marketform.py leest Fotmob) en geen voorbeschouwingsblok (par. 6b-5i, "
               "scripts/preview.py); par. 3 Meetstand is daarop het antwoord"),
    "opnieuw_gemeten": ("ja — scripts/idcheck.py gaf op alle 33 id's opnieuw HTTP 403, in beide "
                        "seizoensnotaties. Dag 32 op rij."),
    "understat": "niet geprobeerd — zie source-health.json",
    "fixtures_deze_run": ("ESPN site-API gaf 26 duels in het inzetvenster (21 van de 22 codes; "
                          "pol.1 geeft onveranderd HTTP 400 en is niet geraden) en The Odds API "
                          "/events gaf exact dezelfde 26, per competitie gelijk verdeeld "
                          "(7 PL, 5 Serie A, 4 La Liga, 5 Ligue 1, 4 Scottish, 1 Primeira). Twee "
                          "van twee bronnen compleet, geen duel dat de ander mist."),
    "uitslagen_deze_run": ("wél via de tweede route van settling.DayIndex (18 dec 2026): drie "
                           "openstaande picks van 1 januari konden worden afgewikkeld, en de twee "
                           "gespeelde uitslagen zijn tegen de ESPN-scoreboard nagelegd."),
}

BUITEN_VENSTER = {}
for naam, v in evjs.items():
    if isinstance(v, dict) and v.get("eerstvolgende") and not rl["per_comp"].get(naam):
        BUITEN_VENSTER[naam] = f"eerstvolgende duel {v['eerstvolgende']}"

comps = {}
for naam in RUNLIST:
    rows = rl["per_comp"].get(naam, [])
    if naam in buiten:
        comps[naam] = {"status": "BUITEN DE RUNLIJST", "matches": [], "note": cups.reason(naam, DAY)}
        continue
    if not rows:
        note = (f"niets in het inzetvenster {VENSTER}; bevestigd door de ESPN site-API en "
                f"The Odds API /events")
        if naam in BUITEN_VENSTER:
            note = (f"GEEN WEDSTRIJD in het inzetvenster, maar wél op de kalender: "
                    f"{BUITEN_VENSTER[naam]} ({evjs[naam]['totaal']} toekomstige events). Die "
                    f"ronde valt buiten {VENSTER} — geen gat en geen afkapping.")
        if naam == "Ekstraklasa (POL)":
            note = ("winterstop tot 29/30 januari 2027. De ESPN site-API kent geen "
                    "Ekstraklasa-code (pol.1 geeft HTTP 400; par. 'raad geen codes') en The Odds "
                    "API /events geeft nul toekomstige events op soccer_poland_ekstraklasa. "
                    "Twee bronnen, allebei leeg, en de hervattingsdatum staat in source-health.")
        if naam == "Championship (ENG)":
            note = ("GEEN WEDSTRIJD in het inzetvenster. Gisteren speelde deze competitie een "
                    "volle ronde (twaalf duels, waaronder de analysebet op Millwall); vandaag geeft "
                    "The Odds API nul toekomstige events op soccer_efl_champ en gaf ESPN eng.2 nul "
                    "duels op beide daglijsten. Twee bronnen, allebei leeg.")
        if naam in ("Coppa Italia (ITA)", "Copa del Rey (ESP)", "UEFA Conference League",
                    "Danish Superliga (DEN)"):
            note = (f"GEEN WEDSTRIJD in het inzetvenster en geen enkel toekomstig event bij "
                    f"The Odds API op de sportkey van deze competitie; ESPN gaf eveneens nul op "
                    f"beide daglijsten. Twee bronnen, allebei leeg.")
        if naam == "KNVB Beker (NED)":
            note = ("GEEN WEDSTRIJD in het inzetvenster. The Odds API kent geen sportkey voor de "
                    "KNVB Beker, dus ESPN (ned.cup) is hier de enige bron en die gaf nul duels op "
                    "beide daglijsten.")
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
        abet = ANALYSE.get(mkey)
        pbet = prijsbet_van(r["home"], r["away"], r["kickoff_utc"], naam)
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
                    f"@{d['beste']['odds']:.4f} op +{d['beste']['edge_pp']:.2f} pp"
                    + (", boven de meetlat maar afgekapt door MAX_METEN_PER_RUN (3) — de rij staat "
                       "als schaduwrij met meten=false in data/shadow.jsonl"
                       if d["boven_de_lat"] else
                       f", onder de meetlat van {meetstand.LAT_PP} pp")
                    + (f"; het beste prijsjachtsignaal staat op "
                       f"{dg['beste_ev']*100:+.2f}%, onder de lat van 2,0%."
                       if dg and dg.get("beste_ev") is not None else "."))
            elif not abet and d["boven_de_lat"]:
                delen.append(
                    f"Het analysespoor heeft hier wél een selectie boven de meetlat "
                    f"(+{max(c['edge_pp'] for c in d['boven_de_lat']):.2f} pp), maar ze is door "
                    f"MAX_METEN_PER_RUN (3) afgekapt en staat als schaduwrij in het logboek.")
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
    "markten_gekocht": {"h2h": 6, "spreads": 6, "totals": 6, "btts": 0,
                        "double_chance": "uit de ±0.5-lijn van spreads"},
    "uitgegeven": 51,
    "waaraan": ("6 bulk-aanroepen (h2h+spreads+totals, regio eu) à 3 credits = 18 voor de prijzen "
                "van de zes competities met duels, plus 33 credits in Stage 0 voor de slotkoersen "
                "van de drie openstaande picks van 1 januari (closing.py capture). De "
                "/events-route van The Odds API, de ESPN site-API en football-data.co.uk kosten "
                "niets."),
    "verspild": 0,
    "over": 19931, "plafond": 332, "plafond_bereikt": False,
    "plafond_bron": "suggest_cap(19949, 30) = 332; split_budget(332, 6) = (6, 6)",
    "maandtegoed": "20.000 per 1 januari; 69 van de 20.000 verbruikt na twee dagen.",
    "marktbalans": ("geslaagd op alle zes de competities: elk kreeg in dezelfde bulk-aanroep een "
                    "doelpuntenmarkt (totals) én drie uitkomstmarkten (h2h plus de 0.0- en "
                    "±0.5-lijn uit spreads). Zes van zes — de ruimste marge sinds de meetstand "
                    "begon, waar de regel er één van de zes eist."),
    "niet_gekocht": {"BTTS": ("niet opgevraagd — 2 credits per duel (52 voor deze dag) en geen van "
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
    "reden": ("Zes bets, uit twee sporen en op zes verschillende duels — het maximum dat één run "
              "onder de huidige regels mag publiceren (3 + 3). Het analysespoor had acht duels met "
              "een selectie boven de meetlat van 12,0 pp en publiceert er drie; de vijf andere "
              "staan als schaduwrij met meten=false in het logboek en krijgen geen slotkoers. Het "
              "prijsjachtspoor had precies drie signalen boven de lat van 2,0% en publiceert ze "
              "alle drie. De drempels van par. 0 (8,0 / 16,0 pp) binden vandaag nergens, want ze "
              "horen bij het oude modelspoor dat onder de meetstand niets publiceert."),
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("weggeschreven:", STATE)
for naam, c in comps.items():
    print(f"  {c['status']:22s} {naam:30s} {len(c['matches'])} duel(s)")
