"""Stage 6 — het voortgangsbestand van Run A, 30 dec 2026 (MEETSTAND dag 24; prijsjacht dag 15)."""
import json
from datetime import date
from scripts import calibration, cups, meetstand, prijsjacht, ranking

DAY = date(2026, 12, 30)
STATE = f"data/run-state/{DAY}-run-a.json"

rl = json.load(open("tmp-run/ra_dec30_runlist.json"))
probs = json.load(open("tmp-run/ra_dec30_probs.json"))
sel = json.load(open("tmp-run/ra_dec30_select.json"))
mt = json.load(open("tmp-run/ra_dec30_match.json"))
pj = json.load(open("tmp-run/ra_dec30_prijsjacht.json"))
pjd = {f"{r['home']}|{r['away']}": r for r in json.load(open("tmp-run/ra_dec30_prijsjacht_diag.json"))}
meetrijen = json.load(open("tmp-run/ra_dec30_shadow.json"))
BETS = json.load(open("tmp-run/ra_dec30_bets.json"))
sigs = json.load(open("tmp-run/ra_dec30_sigs.json"))
BET_KEY = {f"{p['home']}|{p['away']}": p for p in BETS["picks"]}
pinr = {r["match"]: r for r in json.load(open("tmp-run/ra_dec30_pinnacle.json"))}
TIER = sel["tier"]

RUNLIST = [
    "Premier League (ENG)", "Serie A (ITA)", "La Liga (ESP)", "Bundesliga (GER)", "Ligue 1 (FRA)",
    "Championship (ENG)", "Eredivisie (NED)", "Primeira Liga (POR)", "Belgian Pro League (BEL)",
    "Süper Lig (TUR)", "Scottish Premiership (SCO)", "Danish Superliga (DEN)", "Ekstraklasa (POL)",
    "UEFA Champions League", "UEFA Europa League", "UEFA Conference League",
    "FA Cup (ENG)", "Coppa Italia (ITA)", "KNVB Beker (NED)", "DFB Pokal (GER)",
    "Copa del Rey (ESP)", "League Cup (ENG)",
]
mee, buiten = cups.filter_runlist({k: 0 for k in RUNLIST}, DAY)

BUITEN_VENSTER = {}

state = json.load(open(STATE))
state["parameters"] = {
    "MAX_DEEP_ANALYSES": ranking.max_deep_analyses(DAY),
    "MAX_SHORTLIST": ranking.max_shortlist(DAY),
    "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
    "MIN_ODDS": 1.30, "MAX_ODDS": 6.00, "dagsoort": "woensdag",
    "meetstand_LAT_PP": meetstand.LAT_PP,
    "meetstand_MAX_METEN_PER_RUN": meetstand.MAX_METEN_PER_RUN,
    "prijsjacht_MIN_EV": prijsjacht.MIN_EV,
    "prijsjacht_MAX_METEN_PER_RUN": prijsjacht.MAX_METEN_PER_RUN,
    "prijsjacht_BETS_PER_RUN": prijsjacht.BETS_PER_RUN,
    "prijsjacht_MAX_UUR": prijsjacht.MAX_UUR,
    "opmerking": "MAX_SHORTLIST (2 op woensdag) en de twee drempels horen bij het modelspoor en "
                 "binden vandaag niet: het modelspoor publiceert onder de meetstand niets en "
                 "selecteert op meetstand_LAT_PP. prijsjacht_BETS_PER_RUN (3) BINDT WEL EN IS "
                 "PRECIES VOL: drie signalen boven de lat van 2,0%, alle drie een bet, dus er is "
                 "niets afgekapt. MAX_DEEP_ANALYSES (40 op woensdag) bindt niet: 14 duels in het "
                 "venster en alle 14 doorgerekend.",
}

alle_kand = [(c, v) for v in sel["per_duel"].values() for c in v["alle"]]
beste_overall, beste_duel = (max(alle_kand, key=lambda t: t[0]["edge_pp"]) if alle_kand else (None, None))
boven = [(c, v) for c, v in alle_kand if c["edge_pp"] >= meetstand.LAT_PP]

top_pin = [r["match"] for r in sorted((x for x in pinr.values() if x["verschil_pp"] is not None),
                                      key=lambda x: -x["verschil_pp"])]
pin_gem = (sum(r["verschil_pp"] for r in pinr.values() if r["verschil_pp"] is not None)
           / max(1, sum(1 for r in pinr.values() if r["verschil_pp"] is not None)))

state["meetstand"] = {
    "actief": True, "sinds": "2026-12-07", "dag_nummer": 24,
    "besluit": "gebruiker, 6 dec 2026 (par. 3 'Meetstand'); loopt t/m 31 dec 2026 (besluit 27 dec)",
    "methode_selecteert": "schoten-xG op football-data.co.uk (meetstand.xg_proxy_probs, uitweg c)",
    "methode_gelogd": "splitsmethode (meetstand.split_probs, uitweg b) — telt niet mee voor de selectie",
    "lat_pp": meetstand.LAT_PP,
    "in_picks_jsonl": 0,
    "duels_doorgerekend": len(sel["per_duel"]),
    "duels_in_het_venster": sum(len(v) for v in rl["per_comp"].values()),
    "schaduwrijen_geschreven": len(meetrijen),
    "hoogste_edge_pp": beste_overall["edge_pp"] if beste_overall else None,
    "hoogste_edge_selectie": (f"{beste_duel['match']} · {beste_overall['market_base']} "
                              f"{beste_overall['selection']} @{beste_overall['odds']:.4f} "
                              f"({beste_overall['book']}) · +{beste_overall['edge_pp']:.2f} pp"
                              if beste_overall else None),
    "gemarkeerd_voor_slotkoers": sum(1 for r in meetrijen if r.get("meten")),
    "rijen": [{"id": r["id"], "match": r["match"], "market": r["market"], "odds": r["odds"],
               "my_prob": r["my_prob"], "edge_pp": r["edge_pp"], "edge_split": r.get("edge_split"),
               "meten": r.get("meten")} for r in meetrijen],
    "waarom": (f"Veertien duels in het inzetvenster, alle veertien met een schoten-xG-kans én "
               f"een splitskans. {sum(v['n_selecties'] for v in sel['per_duel'].values())} "
               f"selecties in de koersband, waarvan {len(boven)} de lat van {meetstand.LAT_PP} pp "
               f"halen, verdeeld over vijf duels. Dat zijn vijf meetrijen — meer dan op enige "
               f"eerdere dag van de meetstand; drie ervan zijn gemarkeerd voor een slotkoers "
               f"(MAX_METEN_PER_RUN = {meetstand.MAX_METEN_PER_RUN}), de twee met de laagste "
               f"selection_score niet."),
    "poort_5": ("niet meetbaar (meetstand) — één methode, dus geen bevestiging door een tweede. "
                "De splitsmethode staat er in elke rij naast gelogd (edge_split), maar telt niet "
                "mee voor de selectie."),
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 403, dus geen contextblok",
    "poorten_6_8_9": "niet toegepast: de backtest van 6 dec waartegen deze reeks wordt gelegd "
                     "selecteerde op dezelfde vier regels zonder die remmen.",
    "afwijking_pinnacle_rangorde": top_pin,
    "afwijking_pinnacle_gemiddeld_pp": round(pin_gem, 2),
    "meetrij_tegen_pinnacle": {
        "meting": ("Drie van de vijf meetrijen staan op de drie GROOTSTE afwijkingen tussen de "
                   "eigen schoten-xG-kans en de de-vigde Pinnacle-prijs: Coventry – Brentford "
                   "+22,78 pp, Hibernian – St Mirren +16,10 en Fulham – Arsenal +15,30, tegen een "
                   "gemiddelde van 8,91 pp over alle veertien duels. Rangers – Dundee staat op "
                   "+11,01 pp (vijfde van veertien). De vijfde meetrij, Aston Villa – Liverpool, "
                   "is de uitzondering en staat juist op de KLEINSTE 1X2-afwijking van de dag "
                   "(+2,34 pp, dertiende van veertien) — dat is een Under 3.5 en geen 1X2, dus "
                   "het 1X2-verschil meet daar niet waar de rij op staat. Vier van de vijf rijen "
                   "staan op de kant die Pinnacle de mindere noemt (Coventry 21,5% tegen eigen "
                   "39,9%; St Mirren 21,6% tegen 32,7%; Fulham 14,6% tegen 23,5%; Dundee 6,3% "
                   "tegen 10,3%)."),
        "rem": ("Vijf rijen op één dag is een waarneming en geen reeks; par. 6d vraagt ~30 "
                "gevallen. De richting komt wel overeen met de kalibratiearm van de meetstand "
                "(te veel kans op longshots, te weinig op favorieten). Er is vandaag geen "
                "parameter verzet en geen lat verschoven."),
    },
}

evs = sorted((d["beste_ev"] for d in pjd.values() if d["beste_ev"] is not None), reverse=True)
state["prijsjacht"] = {
    "actief": True, "sinds": "2026-12-16", "dag_nummer": 15,
    "besluit": "gebruiker, 16 dec 2026 (par. 3 Meetstand, regel 10-18)",
    "echte_bets_sinds": "2026-12-17 (regel 14)",
    "boek": "unibet_nl (de enige Nederlandse bookmaker van de gebruiker in The Odds API)",
    "min_ev": prijsjacht.MIN_EV,
    "odds_captured_at": BETS["captured_at"],
    "duels_met_prijzen": len(pjd),
    "duels_met_pinnacle": sum(1 for r in pjd.values() if r["pinnacle"]),
    "duels_met_unibet_nl": sum(1 for r in pjd.values() if r["unibet"]),
    "signalen": len(sigs["best"]), "bets": len(BETS["picks"]),
    "schaduwrijen": len(BETS["shadow"]), "vertaler_gebruikt": 0,
    "inzet_per_bet_eur": 5, "inzet_per_bet_eenheden": 1,
    "beste_ev": evs[0] if evs else None,
    "beste_ev_selectie": ("Ipswich Town – Chelsea · 1X2 Ipswich Town wint @5,75 bij Unibet NL · "
                          "+12,73% boven de eerlijke Pinnacle-prijs (4,93 de-vigd naar 19,61%). "
                          "Het grootste prijsjachtsignaal sinds het spoor op 17 december met "
                          "echte bets begon."),
    "bets_detail": [{"id": p["id"], "match": f"{p['home']} – {p['away']}",
                     "market": p["market"], "selection": p["selection"], "odds": p["odds"],
                     "ev": p["ev"], "p_fair": p["my_prob"], "bron_eerlijk": p["bron_eerlijk"],
                     "book": p["book"], "inzet_eur": 5} for p in BETS["picks"]],
    "ev_verdeling": {"boven_2pct": sum(1 for e in evs if e >= 0.02),
                     "tussen_0_en_2pct": sum(1 for e in evs if 0 <= e < 0.02),
                     "onder_0": sum(1 for e in evs if e < 0),
                     "hoogste": evs[0] if evs else None, "laagste": evs[-1] if evs else None},
    "ev_per_duel": [{"match": f"{r['home']} – {r['away']}", "competition": r["comp"],
                     "beste_ev": r["beste_ev"], "beste_selectie": r["beste_sel"],
                     "unibet_markten": r["unibet_markten"], "boeken": r["boeken"]}
                    for r in sorted(pjd.values(), key=lambda r: -(r["beste_ev"] or -9))],
    "waarom": ("Drie signalen op veertien duels, en alle drie zijn een bet geworden: "
               "BETS_PER_RUN (3) is daarmee precies vol en er is niets afgekapt. De dekking is "
               "opnieuw volledig: Pinnacle noteert alle veertien duels en Unibet NL ook, met "
               "zowel h2h als totals, dus de vertaler was nergens nodig. De hoogste EV van de dag "
               "is +12,73% en de laagste −8,19%; vier van de veertien staan boven nul, drie boven "
               "de lat van 2,0% en één (Fulham – Arsenal, X @4,70 op +1,80%) net eronder. Alle "
               "drie de signalen zitten in de Premier League, en alle drie op 1X2 — Unibet NL "
               "levert bij dit boek alleen h2h en totals."),
    "per_competitie": pj["per_comp"],
    "clusterzin": ("Betcity, Hommerson en Oranje Casino lopen meestal gelijk met Unibet; bij "
                   "Holland Casino, bet365, Circus en Toto zelf kijken (waarneming van de "
                   "gebruiker, regel 11)."),
}

state["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 403 (Cloudflare-botcontrole), vandaag opnieuw gemeten",
    "sinds": "2026-12-02",
    "dagen_op_rij": 29,
    "gevolg": "geen xG, geen context (poort 7 niet meetbaar), geen uitslagen via Fotmob, geen "
              "fixtures en geen marktvorm (scripts/marketform.py leest Fotmob) en geen "
              "voorbeschouwingsblok (par. 6b-5i, scripts/preview.py); par. 3 Meetstand is daarop "
              "het antwoord",
    "understat": "foutpagina op getLeagueData (geen JSON) — onveranderd sinds 9 dec",
    "fixtures_deze_run": "ESPN site-API gaf 14 duels in het inzetvenster; The Odds API /events "
                         "bevestigde alle 14 op aftrap plus naam en de drie BetExplorer-"
                         "fixturepagina's (18 + 12 + 5 rijen) bevestigden er eveneens alle 14. "
                         "Drie van drie bronnen compleet — dat is voor het eerst sinds de "
                         "Fotmob-storing begon. Geen van de drie bronnen heeft een duel dat de "
                         "andere twee missen.",
    "uitslagen_deze_run": "vijf meetrijen van 29 dec afgewikkeld (vier van Run A, één van Run B); "
                          "de standen komen van de bron die shadow.py open las.",
}

comps = {}
for naam in RUNLIST:
    rows = rl["per_comp"].get(naam, [])
    if naam in buiten:
        comps[naam] = {"status": "BUITEN DE RUNLIJST", "matches": [], "note": cups.reason(naam, DAY)}
        continue
    if not rows:
        note = ("niets in het inzetvenster [08:00 NL 30 dec, 08:00 NL 31 dec); "
                "bevestigd door de ESPN site-API")
        if naam in BUITEN_VENSTER:
            note = (f"GEEN WEDSTRIJD in het inzetvenster, maar wél op de kalender: "
                    f"{BUITEN_VENSTER[naam]}. Die ronde valt buiten "
                    f"[08:00 NL 30 dec, 08:00 NL 31 dec) en hoort bij de run van 31 december — "
                    f"geen gat en geen afkapping.")
        if naam == "Ekstraklasa (POL)":
            note = ("winterstop — de ESPN site-API kent geen Ekstraklasa-code (HTTP 400; par. "
                    "'raad geen codes'), en de BetExplorer-pagina gaf op 26 dec nul fixturerijen "
                    "met 29/30 januari 2027 als eerstvolgende speeldatum. Niet opnieuw gemeten.")
        comps[naam] = {"status": "GEEN WEDSTRIJD", "matches": [], "note": note}
        continue
    matches = []
    for r in rows:
        key = f"{naam}|{r['home']} – {r['away']}"
        prec = probs.get(key)
        d = sel["per_duel"].get(key)
        dg = pjd.get(f"{r['home']}|{r['away']}")
        pr = pinr.get(f"{r['home']} – {r['away']}")
        rij = next((x for x in meetrijen if x["home"] == r["home"] and x["away"] == r["away"]), None)
        m = {"competition": naam, "match": f"{r['home']} – {r['away']}",
             "home": r["home"], "away": r["away"],
             "kickoff_utc": r["kickoff_utc"], "kickoff_nl": r["kickoff_nl"],
             "fixture_bron": "ESPN site-API + The Odds API /events + BetExplorer",
             "bet": f"{r['home']}|{r['away']}" in BET_KEY,
             "pick_id": (BET_KEY.get(f"{r['home']}|{r['away']}") or {}).get("id"),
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
                                     "bet": f"{r['home']}|{r['away']}" in BET_KEY,
                                     "reden": ("gepubliceerd als bet (regel 14)"
                                               if f"{r['home']}|{r['away']}" in BET_KEY
                                               else "boven de lat van 2,0% maar afgekapt door BETS_PER_RUN"
                                               if (dg.get("beste_ev") or -9) >= prijsjacht.MIN_EV
                                               else "onder de lat van 2,0%")}
                                    if dg else None),
             "meetrij": ({"id": rij["id"], "market": rij["market"], "odds": rij["odds"],
                          "my_prob": rij["my_prob"], "edge_pp": rij["edge_pp"],
                          "edge_split": rij.get("edge_split"), "meten": rij.get("meten")}
                         if rij else None),
             }
        pbet = BET_KEY.get(f"{r['home']}|{r['away']}")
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
            if pbet:
                m["reason"] = (f"BET (prijsjacht, regel 14): {pbet['market']} "
                               f"{pbet['selection']} @{pbet['odds']:.2f} bij Unibet NL, "
                               f"+{pbet['ev']*100:.2f}% boven de eerlijke prijs van "
                               f"{pbet['bron_eerlijk']}. Inzet 1 eenheid (EUR 5). Het modelspoor "
                               f"publiceert hier niets (par. 3 Meetstand punt 1); de sterkste van "
                               f"{d['n_selecties']} modelselecties is {d['beste']['market_base']} "
                               f"{d['beste']['selection']} @{d['beste']['odds']:.4f} op "
                               f"+{d['beste']['edge_pp']:.2f} pp, "
                               + ("boven" if d['boven_de_lat'] else "onder")
                               + f" de meetlat van {meetstand.LAT_PP} pp.")
            elif rij:
                m["reason"] = (f"MEETSTAND — geen bet (par. 3 punt 1), wél een meetrij: "
                               f"{rij['market']} @{rij['odds']:.4f} op +{rij['edge_pp']:.2f} pp, "
                               f"de hoogste selection_score van de "
                               f"{len(d['boven_de_lat'])} selectie(s) van dit duel boven de lat "
                               f"van {meetstand.LAT_PP} pp. De rij gaat met "
                               f"failed_gate = 'meetstand' het schaduwlogboek in"
                               + (" en is gemarkeerd voor een slotkoers."
                                  if rij.get("meten") else
                                  "; hij is NIET gemarkeerd voor een slotkoers, want "
                                  "MAX_METEN_PER_RUN is 3 en drie andere rijen scoren hoger."))
            else:
                m["reason"] = (f"MEETSTAND — geen bet en geen meetrij: de sterkste van "
                               f"{d['n_selecties']} selecties is {d['beste']['market_base']} "
                               f"{d['beste']['selection']} @{d['beste']['odds']:.4f} op "
                               f"+{d['beste']['edge_pp']:.2f} pp, onder de lat van "
                               f"{meetstand.LAT_PP} pp.")
            if pr and pr.get("pinnacle_odds") and prec and prec.get("xg_proxy") and prec.get("split"):
                mk = calibration.devig(tuple(pr["pinnacle_odds"]))
                m["calibration"] = {
                    "market": [round(x, 5) for x in mk],
                    "p_xg_schoten": [prec["xg_proxy"]["home"], prec["xg_proxy"]["draw"], prec["xg_proxy"]["away"]],
                    "p_split": [prec["split"]["home"], prec["split"]["draw"], prec["split"]["away"]],
                    "bron_markt": "Pinnacle via The Odds API, de-vigd (par. 6e)",
                    "let_op": "p_xg ONTBREEKT met opzet: Fotmob geeft 403, dus de gewone "
                              "xG-methode is deze run niet gedraaid. p_xg_schoten is de "
                              "meetstandmethode en een andere populatie.",
                }
        matches.append(m)
    n_door = sum(1 for mm in matches if mm.get("all_candidates"))
    n_rij = sum(1 for mm in matches if mm["meetrij"])
    n_bet = sum(1 for mm in matches if mm.get("bet"))
    comps[naam] = {"status": "GEANALYSEERD", "matches": matches,
                   "note": f"{len(matches)} duel(s), alle {n_door} doorgerekend op schoten-xG; "
                           f"{n_rij} meetrij(en), {n_bet} prijsjachtbet(s). "
                           f"Prijsbron: The Odds API bulk (h2h+spreads+totals, regio eu); "
                           f"Pinnacle apart de-vigd voor stap 2 en het kalibratieblok."}
state["competitions"] = comps

state["credits"] = {
    "markten_gekocht": {"h2h": 3, "spreads": 3, "totals": 3, "btts": 0,
                        "double_chance": "uit de ±0.5-lijn van spreads"},
    "uitgegeven": 93,
    "waaraan": "3 bulk-aanroepen (h2h+spreads+totals, regio eu) à 3 credits voor de prijzen van de "
               "drie competities met duels, plus 84 voor Stage 0: de slotkoersen van de vier "
               "gemarkeerde meetrijen van 29 dec. De drie gemarkeerde meetrijen van vandaag en de "
               "drie prijsjachtbets krijgen hun slotkoers pas morgen. football-data.co.uk, "
               "BetExplorer en de ESPN site-API kosten niets.",
    "verspild": 0,
    "over": 5892, "plafond": 400, "plafond_bereikt": False,
    "marktbalans": "geslaagd op alle drie de competities: elk kreeg in dezelfde bulk-aanroep een "
                   "doelpuntenmarkt (totals) én drie uitkomstmarkten (h2h plus de 0.0- en "
                   "±0.5-lijn uit spreads). Drie van drie. split_budget bindt niet: het plafond "
                   "(400) is ruim groter dan de drie inkoopbare competities.",
    "niet_gekocht": {"BTTS": "niet opgevraagd — 2 credits per duel (28 voor deze dag), en het "
                             "modelspoor publiceert onder de meetstand niets (par. 1a stap 2)"},
}

state["selectie_5b"] = {
    "kandidaten": sum(v["n_selecties"] for v in sel["per_duel"].values()),
    "boven_drempel": 0, "gepubliceerd": len(BETS["picks"]),
    "boven_de_meetlat": len(boven),
    "duels_boven_de_meetlat": sum(1 for v in sel["per_duel"].values() if v["boven_de_lat"]),
    "gemarkeerd_voor_slotkoers": sum(1 for r in meetrijen if r.get("meten")),
    "prijsjachtsignalen": len(sigs["best"]),
    "reden": "Het modelspoor publiceert onder de meetstand niets (par. 3 punt 1); de dertien "
             "selecties boven de meetlat van 12,0 pp zijn vijf schaduwrijen geworden, geen bets. "
             "De drie gepubliceerde bets komen alle uit het prijsjachtspoor: drie signalen boven "
             "de lat van 2,0%, alle drie een bet, BETS_PER_RUN precies vol. De drempels van par. 0 "
             "(8,0 / 16,0 pp) binden vandaag nergens, want ze horen bij het modelspoor.",
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("weggeschreven:", STATE)
for naam, c in comps.items():
    print(f"  {c['status']:22s} {naam:30s} {len(c['matches'])} duel(s)")
