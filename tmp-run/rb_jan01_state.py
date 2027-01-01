"""Stage 6 — het voortgangsbestand van Run B, 1 jan 2027.

Eerste dag waarop §3 'Vanaf 1 januari 2027' bindt voor Run B: de gemarkeerde schoten-xG-meetrij
wordt een echte bet (strategie 'analyse', €1). Meetstand dag 26, prijsjacht dag 17.
"""
import sys
sys.path.insert(0, "/home/user/football")
import json
from datetime import date
from scripts import calibration, meetstand, prijsjacht, ranking

DAY = date(2027, 1, 1)
STATE = f"data/run-state/{DAY}-run-b.json"
SC = "tmp-run"

rl = json.load(open(f"{SC}/rb_jan01_runlist.json"))
probs = json.load(open(f"{SC}/rb_jan01_probs.json"))
sel = json.load(open(f"{SC}/rb_jan01_select.json"))
pj = json.load(open(f"{SC}/rb_jan01_prijsjacht.json"))
pjd = {f"{r['home']}|{r['away']}": r for r in json.load(open(f"{SC}/rb_jan01_prijsjacht_diag.json"))}
BETS = json.load(open(f"{SC}/rb_jan01_bets.json"))
sigs = json.load(open(f"{SC}/rb_jan01_sigs.json"))
pinr = {r["match"]: r for r in json.load(open(f"{SC}/rb_jan01_pinnacle.json"))}
bx = json.load(open(f"{SC}/rb_jan01_betexplorer.json"))
TIER = sel["tier"]

ANALYSE = {f"{p['home']}|{p['away']}": p for p in BETS["analyse_picks"]}
PRIJS = {f"{p['home']}|{p['away']}": p for p in BETS["prijs_picks"]}

RUNLIST = [
    "Czech First League (CZE)", "Greek Super League (GRE)", "Eliteserien (NOR)",
    "Allsvenskan (SWE)", "Croatian HNL (CRO)", "Hungarian NB I (HUN)",
    "Romanian SuperLiga (ROU)", "Segunda División (ESP)", "Serie B (ITA)",
    "2. Bundesliga (GER)", "Swiss Super League (SUI)", "Austrian Bundesliga (AUT)",
    "Keuken Kampioen Divisie (NED)", "English League One (ENG)", "English League Two (ENG)",
    "MLS (USA)", "Série A (BRA)",
]

# Eerstvolgende speelronde per competitie zonder duels vandaag, uit de BetExplorer-fixturepagina
# (de enige bron voor CZE, CRO, HUN, ROU en KKD) plus The Odds API /events waar er een sportkey is.
HERVAT = {
    "Segunda División (ESP)": ("2027-01-02", "4 duels op 2 jan vanaf 13:00Z — net buiten het venster"),
    "Keuken Kampioen Divisie (NED)": ("2027-01-08", "BetExplorer: 8 jan 20:00; geen sportkey, dus BetExplorer is de enige bron"),
    "Greek Super League (GRE)": ("2027-01-09", "BetExplorer en /events: 9 jan"),
    "Serie B (ITA)": ("2027-01-09", "BetExplorer en /events: 9 jan 14:00Z"),
    "2. Bundesliga (GER)": ("2027-01-15", "BetExplorer en /events: 15 jan 17:30Z"),
    "Romanian SuperLiga (ROU)": ("2027-01-15", "BetExplorer: 15 jan 19:00; geen sportkey"),
    "Swiss Super League (SUI)": ("2027-01-16", "BetExplorer en /events: 16 jan 17:00Z"),
    "Croatian HNL (CRO)": ("2027-01-19", "BetExplorer: 19 jan 17:00; geen sportkey en ESPN cro.1 geeft HTTP 400"),
    "Austrian Bundesliga (AUT)": ("2027-01-22", "BetExplorer en /events: 22 jan 18:30Z"),
    "Série A (BRA)": ("2027-01-27", "BetExplorer: 27 jan; /events geeft 9 duels vanaf 27 jan 18:00Z"),
    "Czech First League (CZE)": ("2027-01-30", "BetExplorer: 30 jan 12:30; geen sportkey"),
    "Hungarian NB I (HUN)": ("2027-01-30", "BetExplorer: 30 jan 14:00; geen sportkey en ESPN hun.1 geeft HTTP 400"),
    "MLS (USA)": ("2027-02-20", "BetExplorer: 20 feb 02:00; /events geeft nul toekomstige events"),
    "Eliteserien (NOR)": ("2027-03-13", "BetExplorer: 13 mrt 14:00; seizoen 2027 nog niet begonnen"),
    "Allsvenskan (SWE)": ("2027-04-04", "BetExplorer: 4 apr 14:00; seizoen 2027 nog niet begonnen"),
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
        "VANDAAG BINDT meetstand.GELD_VANAF ook voor Run B (1 jan 2027, besluit van de gebruiker "
        "van 30 dec): de gemarkeerde schoten-xG-meetrij wordt een echte bet met strategie "
        "'analyse' en €1 inzet. Er is één meetrij boven de lat, dus MAX_METEN_PER_RUN (3) bindt "
        "niet en er is niets afgekapt; die rij is meteen de enige analysebet en er blijft geen "
        "schaduwrij over. prijsjacht_BETS_PER_RUN (3) bindt evenmin: nul signalen boven de lat van "
        "2,0%, dus nul prijsbets. MAX_SHORTLIST (3 op vrijdag) en de twee drempels van §0 horen "
        "bij het oude modelspoor en binden vandaag niet — dat spoor selecteert op "
        "meetstand_LAT_PP. MAX_DEEP_ANALYSES (55 op vrijdag) bindt niet: 19 duels in het venster "
        "en alle 19 doorgerekend."),
}

alle_kand = [(c, v) for v in sel["per_duel"].values() for c in v["alle"]]
beste_overall, beste_duel = (max(alle_kand, key=lambda t: t[0]["edge_pp"]) if alle_kand else (None, None))
boven = [(c, v) for c, v in alle_kand if c["edge_pp"] >= meetstand.LAT_PP]
meetrijen = BETS["meet_schaduw"]
alle_meetrijen = BETS["meetrijen_totaal"]

top_pin = [r["match"] for r in sorted((x for x in pinr.values() if x["verschil_pp"] is not None),
                                      key=lambda x: -x["verschil_pp"])]
pin_gem = (sum(r["verschil_pp"] for r in pinr.values() if r["verschil_pp"] is not None)
           / max(1, sum(1 for r in pinr.values() if r["verschil_pp"] is not None)))

state["meetstand"] = {
    "actief": True, "sinds": "2026-12-07", "dag_nummer": 26,
    "besluit": ("gebruiker, 6 dec 2026 (§3 'Meetstand'). De papieren meting liep t/m 31 dec 2026 "
                "(besluit 27 dec); vanaf vandaag staat er geld op de gemarkeerde rijen (besluit "
                "30 dec, §3 'Vanaf 1 januari 2027' en §6h). De vraag van punt 8 is daarmee "
                "beantwoord en wordt NIET opnieuw gesteld."),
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
    "waarom": (f"Negentien duels in het inzetvenster, alle negentien met een schoten-xG-kans én een "
               f"splitskans. {sum(v['n_selecties'] for v in sel['per_duel'].values())} selecties in "
               f"de koersband, waarvan {len(boven)} de lat van {meetstand.LAT_PP} pp halen — beide "
               f"op hetzelfde duel (Colchester United – Rotherham United), dus één meetrij na "
               f"regel 4 (hoogstens één rij per duel, de hoogste selection_score). Die ene rij is "
               f"vanaf vandaag meteen een bet met €1 inzet; er blijft geen schaduwrij over. De "
               f"eerste dag met duels sinds 29 december."),
    "poort_5": ("niet meetbaar (meetstand) — één methode, dus geen bevestiging door een tweede. De "
                "splitsmethode staat er naast gelogd: op deze rij geeft ze +18,4 pp, dus dezelfde "
                "kant en sterker. Ze telt niet mee voor de selectie."),
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 403, dus geen contextblok",
    "poorten_6_8_9": ("niet toegepast: de backtest van 6 dec waartegen deze reeks wordt gelegd "
                      "selecteerde op dezelfde vier regels zonder die remmen."),
    "afwijking_pinnacle_rangorde": top_pin,
    "afwijking_pinnacle_gemiddeld_pp": round(pin_gem, 2),
    "let_op_de_bet": ("Colchester United – Rotherham United is met +15,47 pp de GROOTSTE afwijking "
                      "van Pinnacle van de hele dag: de meetstandmethode geeft Colchester 54,1% "
                      "waar de margevrije Pinnacle-prijs op 38,6% uitkomt. Dat is de reden dat de "
                      "lat hier wordt gehaald en het is tegelijk de reden om de bet als High risico "
                      "te lezen (§5: de score rangschikt, de risicoklasse waarschuwt)."),
}

evs = sorted((d["beste_ev"] for d in pjd.values() if d["beste_ev"] is not None), reverse=True)
state["prijsjacht"] = {
    "actief": True, "sinds": "2026-12-16", "dag_nummer": 17,
    "besluit": "gebruiker, 16 dec 2026 (§3 Meetstand, regel 10-18)",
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
    "beste_ev_selectie": ("Newport County – Barnet · 1X2 Newport County wint @2,85 bij Unibet NL · "
                          "−0,08% — de hoogste van de dag en nog altijd onder de eerlijke prijs. "
                          "Geen enkel duel komt boven nul uit."),
    "bets_detail": [],
    "ev_verdeling": {"boven_2pct": sum(1 for e in evs if e >= 0.02),
                     "tussen_0_en_2pct": sum(1 for e in evs if 0 <= e < 0.02),
                     "onder_0": sum(1 for e in evs if e < 0),
                     "hoogste": evs[0] if evs else None, "laagste": evs[-1] if evs else None},
    "ev_per_duel": [{"match": f"{r['home']} – {r['away']}", "competition": r["comp"],
                     "beste_ev": r["beste_ev"], "beste_selectie": r["beste_sel"],
                     "unibet_markten": r["unibet_markten"], "boeken": r["boeken"]}
                    for r in sorted(pjd.values(), key=lambda r: -(r["beste_ev"] or -9))],
    "waarom": ("Nul signalen op negentien duels, en dat is een meting en geen dekkingsgat: Unibet "
               "NL noteert alle negentien duels met h2h en totals (95 uitkomsten met een eerlijke "
               "prijs ernaast) en Pinnacle noteert ze ook alle negentien, dus de vertaler was "
               "alleen nodig voor de totals-lijnen die Pinnacle zelf niet voert. Geen enkele "
               "uitkomst komt boven nul: de hoogste staat op −0,08% en de laagste op −21,68%. Op "
               "deze nieuwjaarsronde van twee Engelse divisies met negentien gelijktijdige duels "
               "zet Unibet NL zijn marge breed."),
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
               "voorbeschouwingsblok (§6b-5i, scripts/preview.py); §3 Meetstand is daarop het "
               "antwoord"),
    "idcheck": ("33 van de 33 id's geeft HTTP 403 op /api/data/leagues, voor zowel 2025/2026 als "
                "2025. Afsluitcode 1, maar dat is één bron die dicht staat en niet 33 kapotte "
                "id's: een fout id geeft 32 keer een bruikbare stand en één keer een lege, en dit "
                "geeft 33 keer exact dezelfde HTTP-fout."),
    "understat": "niet gemeten — geen van de vijf competities die die bron dekt staat op deze runlijst",
    "fixtures_deze_run": ("drie bronnen. ESPN site-API: 19 duels in het venster (17 codes, cro.1 en "
                          "hun.1 geven HTTP 400 en zijn niet geraden). The Odds API /events "
                          "(0 credits, 12 sportkeys): dezelfde 19 op aftrap plus naam. BetExplorer "
                          "/fixtures/: alle 17 competitiepagina's HTTP 200 met samen 677 gedateerde "
                          "cellen, waarvan 19 vandaag. Geen van de drie bronnen heeft een duel dat "
                          "de andere missen."),
    "uitslagen_deze_run": ("niets af te wikkelen: de twee picks van Run A van vanochtend trappen "
                           "pas vanmiddag en vanavond af, en er stond verder niets open."),
}

comps = {}
for naam in RUNLIST:
    rows = rl["per_comp"].get(naam, [])
    if not rows:
        dat, waarom = HERVAT.get(naam, (None, ""))
        note = ("niets in het inzetvenster [08:00 NL 1 jan, 08:00 NL 2 jan). "
                + (f"Eerstvolgende speelronde {dat} — {waarom}." if dat else ""))
        comps[naam] = {"status": "GEEN WEDSTRIJD", "matches": [], "note": note,
                       "hervat": dat,
                       "betexplorer_cellen": bx.get(naam, {}).get("cellen")}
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
             "fixture_bron": "ESPN site-API + The Odds API /events + BetExplorer",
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
                    f"BET (analyse, §3 'Vanaf 1 januari 2027'): {abet['market']} "
                    f"{abet['selection']} @{abet['odds']:.4f} ({abet['odds_source']}), eigen kans "
                    f"{abet['my_prob']*100:.1f}% tegen {abet['implied_prob']*100:.1f}% van de markt, "
                    f"+{abet['edge_pp']:.2f} pp. Hoogste selection_score van de "
                    f"{len(d['boven_de_lat'])} selecties van dit duel boven de meetlat van "
                    f"{meetstand.LAT_PP} pp (regel 4). Inzet 1 eenheid (€1).")
            if pbet:
                delen.append(
                    f"BET (prijsjacht, regel 14): {pbet['market']} {pbet['selection']} "
                    f"@{pbet['odds']:.2f} bij Unibet NL, +{pbet['ev']*100:.2f}% boven de eerlijke "
                    f"prijs van {pbet['bron_eerlijk']}. Inzet 1 eenheid (€1).")
            if not delen:
                delen.append(
                    f"GEEN BET: de sterkste van {d['n_selecties']} selecties is "
                    f"{d['beste']['market_base']} {d['beste']['selection']} "
                    f"@{d['beste']['odds']:.4f} op +{d['beste']['edge_pp']:.2f} pp, onder de "
                    f"meetlat van {meetstand.LAT_PP} pp"
                    + (f"; het beste prijsjachtsignaal staat op "
                       f"{dg['beste_ev']*100:+.2f}%, onder de lat van 2,0%."
                       if dg and dg.get("beste_ev") is not None else "."))
            else:
                delen.append(
                    f"Het prijsjachtspoor publiceert hier niets: het beste Unibet NL-signaal staat "
                    f"op {dg['beste_ev']*100:+.2f}%, onder de lat van 2,0%."
                    if dg and dg.get("beste_ev") is not None else "")
            m["reason"] = " ".join(x for x in delen if x)
            if pr and pr.get("pinnacle_odds") and prec and prec.get("xg_proxy") and prec.get("split"):
                mk = calibration.devig(tuple(pr["pinnacle_odds"]))
                m["calibration"] = {
                    "market": [round(x, 5) for x in mk],
                    "p_xg_schoten": [prec["xg_proxy"]["home"], prec["xg_proxy"]["draw"], prec["xg_proxy"]["away"]],
                    "p_split": [prec["split"]["home"], prec["split"]["draw"], prec["split"]["away"]],
                    "bron_markt": "Pinnacle via The Odds API, de-vigd (§6e)",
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
    "uitgegeven": 12,
    "waaraan": ("2 bulk-aanroepen (h2h+spreads+totals, regio eu) à 3 credits voor de prijzen van de "
                "twee competities met duels = 6 credits. Daarvóór is diezelfde aanroep één keer "
                "als proef gedaan, wat nog eens 6 credits kostte; die zijn verspild. Stage 0 kostte "
                "niets: er stond geen pick en geen gemarkeerde schaduwrij zonder slotkoers open. "
                "football-data.co.uk, de ESPN site-API, BetExplorer en de /events-route van The "
                "Odds API kosten niets."),
    "verspild": 6,
    "verspild_toelichting": ("6 credits: de bulk voor League One en League Two is twee keer "
                             "opgehaald doordat de eerste aanroep buiten tmp-run/ is weggeschreven "
                             "en daarna is overgedaan om hem in de repo vast te leggen. Geen "
                             "gevolg voor de analyse — beide antwoorden zijn identiek — maar het "
                             "hoort geteld te worden."),
    "over": 19982, "plafond": 400, "plafond_bereikt": False,
    "maandtegoed": ("per 1 januari teruggezet naar 20.000 (§3 Meetstand punt 5 en punt 7); stand "
                    "na Run A was 19.994."),
    "marktbalans": ("geslaagd op beide competities: elk kreeg in dezelfde bulk-aanroep een "
                    "doelpuntenmarkt (totals) én drie uitkomstmarkten (h2h plus de 0.0- en "
                    "±0.5-lijn uit spreads). Twee van twee."),
    "niet_gekocht": {"BTTS": ("niet opgevraagd — 2 credits per duel (38 voor deze dag) en geen van "
                              "beide sporen selecteert op BTTS (§1a stap 2)")},
}

state["selectie_5b"] = {
    "kandidaten": sum(v["n_selecties"] for v in sel["per_duel"].values()),
    "boven_drempel": 0,
    "gepubliceerd": len(BETS["analyse_picks"]) + len(BETS["prijs_picks"]),
    "boven_de_meetlat": len(boven),
    "duels_boven_de_meetlat": sum(1 for v in sel["per_duel"].values() if v["boven_de_lat"]),
    "gemarkeerd_voor_slotkoers": 0,
    "prijsjachtsignalen": len(sigs["best"]),
    "reden": ("Eén bet, uit één spoor. Het analysespoor geeft er één: twee selecties boven de "
              "meetlat van 12,0 pp, beide op Colchester United – Rotherham United, waarvan de "
              "hoogste selection_score de bet wordt (regel 4). Het prijsjachtspoor geeft er nul: "
              "geen enkele Unibet NL-prijs staat boven eerlijk, de hoogste op −0,08%. De drempels "
              "van §0 (8,0 / 16,0 pp) binden vandaag nergens, want ze horen bij het oude "
              "modelspoor dat onder de meetstand niets publiceert."),
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("weggeschreven:", STATE)
for naam, c in comps.items():
    print(f"  {c['status']:22s} {naam:30s} {len(c['matches'])} duel(s)")
