"""Stage 6 — het voortgangsbestand van Run B, 27 dec 2026 (MEETSTAND dag 21; prijsjacht dag 12).

Twee keuzes ongewijzigd overgenomen van 7 t/m 26 dec:
1. GEEN `near_miss`-blokken voor de kandidaten die de meetlat niet halen.
2. De schoten-xG-kans gaat in het kalibratieblok als `p_xg_schoten` en niet als `p_xg`.

Vandaag nul meetrijen (geen enkele selectie boven 12,0 pp) en TWEE prijsjachtbets.
"""
import json
from datetime import date
from scripts import calibration, meetstand, prijsjacht, ranking, sides

DAY = date(2026, 12, 27)
STATE = f"data/run-state/{DAY}-run-b.json"
SCRATCH = "/tmp/claude-0/-home-user-football/94ff2c31-9f0e-58bc-855a-bd57518485d1/scratchpad"

rl = json.load(open("tmp-run/rb_dec27_runlist.json"))
probs = json.load(open("tmp-run/rb_dec27_probs.json"))
sel = json.load(open("tmp-run/rb_dec27_select.json"))
pj = json.load(open("tmp-run/rb_dec27_prijsjacht.json"))
pjd = {f"{r['home']}|{r['away']}": r for r in json.load(open("tmp-run/rb_dec27_prijsjacht_diag.json"))}
bets = json.load(open("tmp-run/rb_dec27_bets.json"))
meetrijen = json.load(open("tmp-run/rb_dec27_shadow.json"))
pinr = {r["match"]: r for r in json.load(open("tmp-run/rb_dec27_pinnacle.json"))}
hervat = json.load(open(f"{SCRATCH}/rb_hervat.json"))
bxs = json.load(open(f"{SCRATCH}/rb_bx.json"))
evs_src = json.load(open(f"{SCRATCH}/rb_events.json"))
TIER = sel["tier"]

RUNLIST = [
    "Czech First League (CZE)", "Greek Super League (GRE)", "Eliteserien (NOR)",
    "Allsvenskan (SWE)", "Croatian HNL (CRO)", "Hungarian NB I (HUN)",
    "Romanian SuperLiga (ROU)", "Segunda División (ESP)", "Serie B (ITA)",
    "2. Bundesliga (GER)", "Swiss Super League (SUI)", "Austrian Bundesliga (AUT)",
    "Keuken Kampioen Divisie (NED)", "English League One (ENG)", "English League Two (ENG)",
    "MLS (USA)", "Série A (BRA)",
]

PICKS = {f"{p['home']}|{p['away']}": p for p in bets["picks"]}

state = json.load(open(STATE))
state["parameters"] = {
    "MAX_DEEP_ANALYSES": ranking.max_deep_analyses(DAY),
    "MAX_SHORTLIST": ranking.max_shortlist(DAY),
    "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
    "MIN_ODDS": 1.30, "MAX_ODDS": 6.00, "dagsoort": "zondag",
    "meetstand_LAT_PP": meetstand.LAT_PP,
    "meetstand_MAX_METEN_PER_RUN": meetstand.MAX_METEN_PER_RUN,
    "prijsjacht_MIN_EV": prijsjacht.MIN_EV,
    "prijsjacht_MAX_METEN_PER_RUN": prijsjacht.MAX_METEN_PER_RUN,
    "prijsjacht_BETS_PER_RUN": prijsjacht.BETS_PER_RUN,
    "prijsjacht_MAX_UUR": prijsjacht.MAX_UUR,
    "opmerking": "MAX_SHORTLIST (4 op zondag) en de twee drempels horen bij het modelspoor en "
                 "binden vandaag niet: het modelspoor publiceert onder de meetstand niets en "
                 "selecteert op meetstand_LAT_PP. prijsjacht_BETS_PER_RUN (3) bindt NET niet: er "
                 "zijn twee signalen boven de lat van 2,0% en allebei zijn bet geworden. "
                 "MAX_DEEP_ANALYSES (55 op zondag) bindt ook niet: 9 duels in het venster en alle "
                 "9 doorgerekend. De dagplafond van 6 bets over Run A en B (regel 15) staat na "
                 "deze run op 3 van de 6.",
}

alle_kand = [(c, v) for v in sel["per_duel"].values() for c in v["alle"]]
beste_overall, beste_duel = (max(alle_kand, key=lambda t: t[0]["edge_pp"]) if alle_kand else (None, None))
boven = [(c, v) for c, v in alle_kand if c["edge_pp"] >= meetstand.LAT_PP]

gerangschikt = sorted((x for x in pinr.values() if x["verschil_pp"] is not None),
                      key=lambda x: -x["verschil_pp"])
afw_alle = [x["verschil_pp"] for x in gerangschikt]

# Poort 8 op de twee prijsjachtbets, ter informatie: allebei een gelijkspel, dus side = None.
p8 = []
for p in bets["picks"]:
    pr = pinr.get(f"{p['home']} – {p['away']}") or pinr.get(f"{p['home']} – Verona")
    g = sides.check(None, tuple(pr["pinnacle_odds"]) if pr and pr.get("pinnacle_odds") else None,
                    today=DAY)
    p8.append({"pick": p["id"], "kant": None, "zou_blokkeren": bool(g.would_block),
               "reden": g.reason})

state["meetstand"] = {
    "actief": True, "sinds": "2026-12-07", "dag_nummer": 21,
    "besluit": "gebruiker, 6 dec 2026 (par. 3 'Meetstand')",
    "methode_selecteert": "schoten-xG op football-data.co.uk (meetstand.xg_proxy_probs, uitweg c)",
    "methode_gelogd": "splitsmethode (meetstand.split_probs, uitweg b) — telt niet mee voor de selectie",
    "lat_pp": meetstand.LAT_PP,
    "in_picks_jsonl": 0,
    "duels_doorgerekend": len(sel["per_duel"]),
    "duels_in_het_venster": sum(len(v) for v in rl["per_comp"].values()),
    "schaduwrijen_geschreven": 0,
    "hoogste_edge_pp": beste_overall["edge_pp"] if beste_overall else None,
    "hoogste_edge_selectie": (f"{beste_duel['match']} · {beste_overall['market_base']} "
                              f"{beste_overall['selection']} @{beste_overall['odds']:.4f} "
                              f"({beste_overall['book']}) · +{beste_overall['edge_pp']:.2f} pp"
                              if beste_overall else None),
    "gemarkeerd_voor_slotkoers": 0,
    "rijen": [],
    "waarom": (f"Negen duels, alle negen met een schoten-xG-kans en alle negen ook met een "
               f"splitskans. Van de "
               f"{sum(v['n_selecties'] for v in sel['per_duel'].values())} selecties in de "
               f"koersband haalt er GEEN ENKELE de lat van {meetstand.LAT_PP} pp — de hoogste "
               f"blijft op +{beste_overall['edge_pp']:.2f} pp steken. Nul meetrijen is een "
               f"geldige uitkomst (par. 3 Meetstand punt 4) en de tweede dag op rij: Run A had "
               f"vanochtend hetzelfde op 9 duels, met +11,75 pp als hoogste."),
    "poort_5": ("niet meetbaar (meetstand) — één methode, en er zijn geen meetrijen om een tweede "
                "naast te leggen. Ter informatie: bij de hoogste selectie van de dag (Sampdoria "
                "wint, +10,35 pp) bevestigt de splitsmethode de richting ruim (+19,46 pp); bij de "
                "twee Mantova-selecties spreekt ze hem tegen (−8,98 en −9,85 pp)."),
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 403, dus geen contextblok",
    "poorten_6_8_9": "niet toegepast: de backtest van 6 dec waartegen deze reeks wordt gelegd "
                     "selecteerde op dezelfde vier regels zonder die remmen.",
    "afwijking_vs_pinnacle": {
        "gem_maximale_afwijking_pp": round(sum(afw_alle) / len(afw_alle), 2) if afw_alle else None,
        "hoogste": gerangschikt[0]["match"] if gerangschikt else None,
        "hoogste_pp": gerangschikt[0]["verschil_pp"] if gerangschikt else None,
        "laagste": gerangschikt[-1]["match"] if gerangschikt else None,
        "laagste_pp": gerangschikt[-1]["verschil_pp"] if gerangschikt else None,
        "meting": ("Zonder duels boven de lat is er vandaag geen lat-groep om tegen de rest te "
                   "leggen; de bevinding van 26 en 27 dec (de lat selecteert op ONENIGHEID met "
                   "Pinnacle) kan deze run dus niet worden getoetst. Wat er wél staat: de "
                   "gemiddelde maximale afwijking is 7,67 pp over negen duels, tegen 6,33 pp "
                   "over de 22 duels onder de lat van gisteren — een normale dag, zonder dat één "
                   "duel eruit springt."),
    },
}

evs_lijst = sorted((d["beste_ev"] for d in pjd.values() if d["beste_ev"] is not None), reverse=True)
state["prijsjacht"] = {
    "actief": True, "sinds": "2026-12-16", "dag_nummer": 12,
    "besluit": "gebruiker, 16 dec 2026 (par. 3 Meetstand, regel 10-18)",
    "echte_bets_sinds": "2026-12-17 (regel 14)",
    "boek": "unibet_nl (de enige Nederlandse bookmaker van de gebruiker in The Odds API)",
    "min_ev": prijsjacht.MIN_EV,
    "duels_met_prijzen": len(pjd),
    "duels_met_pinnacle": sum(1 for r in pjd.values() if r["pinnacle"]),
    "duels_met_unibet_nl": sum(1 for r in pjd.values() if r["unibet"]),
    "signalen": len(pj["beste"]),
    "bets": len(bets["picks"]),
    "schaduwrijen": len(bets["shadow"]),
    "odds_captured_at": bets["captured_at"],
    "vertaler_nodig_bij_de_beste_ev": sum(1 for r in pjd.values() if r.get("beste_bron") == "vertaler"),
    "beste_ev": evs_lijst[0] if evs_lijst else None,
    "beste_ev_selectie": ("Modena – Palermo · 1X2 X (gelijkspel) @3.30 bij Unibet NL · +3,59% "
                          "boven de eerlijke Pinnacle-prijs"),
    "bets_vandaag": [{"id": p["id"], "match": f"{p['home']} – {p['away']}",
                      "market": p["market"], "selection": p["selection"], "odds": p["odds"],
                      "ev": p["ev"], "bron_eerlijk": p["bron_eerlijk"],
                      "kickoff": p["kickoff"], "inzet_eur": 5}
                     for p in bets["picks"]],
    "poort_8_naast_de_bets": {
        "per_bet": p8,
        "meting": "Allebei de bets zijn een GELIJKSPEL, dus er is geen kant om te benadelen en "
                  "poort 8 staat per definitie open (par. 1e, side = None). Dat is de derde dag "
                  "op rij dat de poort geen rol speelt bij wat er gepubliceerd wordt.",
    },
    "ev_verdeling": {"boven_2pct": sum(1 for e in evs_lijst if e >= 0.02),
                     "tussen_0_en_2pct": sum(1 for e in evs_lijst if 0 <= e < 0.02),
                     "onder_0": sum(1 for e in evs_lijst if e < 0),
                     "hoogste": evs_lijst[0] if evs_lijst else None,
                     "laagste": evs_lijst[-1] if evs_lijst else None},
    "ev_per_duel": [{"match": f"{r['home']} – {r['away']}", "competition": r["comp"],
                     "beste_ev": r["beste_ev"], "beste_selectie": r["beste_sel"],
                     "bron_eerlijk": r.get("beste_bron"),
                     "unibet_markten": r["unibet_markten"], "boeken": r["boeken"]}
                    for r in sorted(pjd.values(), key=lambda r: -(r["beste_ev"] or -9))],
    "waarom": ("Twee signalen op negen duels, allebei op het GELIJKSPEL, en allebei bet geworden "
               "(regel 14, BETS_PER_RUN = 3 bindt net niet). Pinnacle noteert alle negen duels en "
               "Unibet NL ook, op h2h en totals allebei; de nul-gevallen zijn dus gemeten en geen "
               "ontbrekende prijs. Südtirol – Carrarese bleef met +1,98% twee honderdsten onder "
               "de lat — de krapste misser sinds prijsjacht loopt."),
    "stop_en_doorgaregel": {
        "afgewikkelde_prijsjachtpicks_met_slotkoers": 13,
        "van_de_30_die_de_regel_vraagt": 30,
        "gem_clv_pinnacle": 0.061,
        "lopende_stand_eenheden": 5.10,
        "verliesgrens_eenheden": -50,
        "opmerking": "Onveranderd sinds vanochtend: 13 van de 30 afgewikkelde picks met een "
                     "slotkoers, gemiddelde CLV +6,1% (t = +2,30). Er is niets te lezen en niets "
                     "voor te leggen (par. 9, rem 3). Lopende stand +5,10 eenheden (+€25,50); de "
                     "verliesgrens van −50 eenheden is niet in zicht.",
    },
}

state["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 403 (Cloudflare-botcontrole), vandaag opnieuw gemeten",
    "sinds": "2026-12-02",
    "dagen_op_rij": 26,
    "gevolg": "geen xG, geen context (poort 7 niet meetbaar), geen uitslagen via Fotmob, geen "
              "fixtures en geen marktvorm (scripts/marketform.py leest Fotmob) en geen "
              "voorbeschouwingsblok (par. 6b-5i, scripts/preview.py); par. 3 Meetstand is daarop "
              "het antwoord",
    "idcheck": "33 van de 33 id's met HTTP 403 — dezelfde lezing als elke run sinds 13 december: "
               "die regel is geschreven voor een FOUT id bij een werkende bron, en een fout id "
               "geeft 32 keer OK en één keer een lege stand, niet 33 keer dezelfde HTTP-fout. "
               "Niet vooraan in de notificatie.",
    "understat": "onveranderd buiten gebruik sinds 9 dec",
    "fixtures_deze_run": "ESPN site-API gaf 9 duels in het inzetvenster; The Odds API /events gaf "
                         "er onafhankelijk ook 9 en BetExplorer markeerde er 9 als is_today. "
                         "Drie bronnen, hetzelfde antwoord, geen duel dat er bij één ontbreekt.",
    "uitslagen_deze_run": "niets af te wikkelen: de enige openstaande rij was de prijsjachtbet van "
                          "Run A van vanochtend (Coventry – Chelsea), en die trapt vanmiddag pas af.",
}

HERVAT_TEKST = {
    "Czech First League (CZE)": "winterstop, hervat 30 januari 2027",
    "Greek Super League (GRE)": "winterstop, hervat 9 januari 2027",
    "Eliteserien (NOR)": "kalenderjaarcompetitie, seizoen afgelopen; hervat 13 maart 2027",
    "Allsvenskan (SWE)": "kalenderjaarcompetitie, seizoen afgelopen; hervat 4 april 2027",
    "Croatian HNL (CRO)": "winterstop, hervat 19 januari 2027",
    "Hungarian NB I (HUN)": "winterstop, hervat 30 januari 2027",
    "Romanian SuperLiga (ROU)": "winterstop, hervat 15 januari 2027",
    "Segunda División (ESP)": "winterstop, hervat 2 januari 2027",
    "2. Bundesliga (GER)": "winterstop, hervat 15 januari 2027",
    "Swiss Super League (SUI)": "winterstop, hervat 16 januari 2027",
    "Austrian Bundesliga (AUT)": "winterstop, hervat 22 januari 2027",
    "Keuken Kampioen Divisie (NED)": "winterstop, hervat 8 januari 2027",
    "English League One (ENG)": "speelde gisteren de Boxing Day-ronde; eerstvolgende speeldag 1 januari 2027",
    "English League Two (ENG)": "speelde gisteren de Boxing Day-ronde; eerstvolgende speeldag 1 januari 2027",
    "MLS (USA)": "kalenderjaarcompetitie, seizoen afgelopen; hervat 20 februari 2027",
    "Série A (BRA)": "kalenderjaarcompetitie, seizoen afgelopen; hervat 27 januari 2027",
}

comps = {}
for naam in RUNLIST:
    rows = rl["per_comp"].get(naam, [])
    if not rows:
        bron = []
        bx = bxs.get(naam, {})
        if bx.get("rijen") is not None:
            bron.append(f"BetExplorer-fixturepagina {bx['rijen']} rijen, nul vandaag")
        if naam in hervat and hervat[naam].get("eerstvolgend"):
            bron.append(f"competitiepagina eronder noemt {hervat[naam]['eerstvolgend']}")
        e = evs_src.get(naam, {})
        if e.get("sportkey"):
            bron.append(f"The Odds API /events {e.get('komend', 0)} komend, nul in het venster")
        else:
            bron.append("geen sportkey bij The Odds API")
        if naam in rl["fouten"]:
            bron.append(f"ESPN-code gaf {rl['fouten'][naam]} (bekend, geen code geraden)")
        else:
            bron.append("ESPN-daglijst 27 én 28 dec leeg")
        comps[naam] = {"status": "GEEN WEDSTRIJD", "matches": [],
                       "note": HERVAT_TEKST.get(naam, "niets in het inzetvenster")
                               + " — " + "; ".join(bron)}
        continue
    matches = []
    for r in rows:
        key = f"{naam}|{r['home']} – {r['away']}"
        prec = probs.get(key)
        d = sel["per_duel"].get(key)
        dg = pjd.get(f"{r['home']}|{r['away']}")
        pr = pinr.get(f"{r['home']} – {r['away']}")
        pick = PICKS.get(f"{r['home']}|{r['away']}")
        m = {"competition": naam, "match": f"{r['home']} – {r['away']}",
             "home": r["home"], "away": r["away"],
             "kickoff_utc": r["kickoff_utc"], "kickoff_nl": r["kickoff_nl"],
             "fixture_bron": "ESPN site-API + The Odds API /events + BetExplorer",
             "bet": bool(pick), "pick_id": pick["id"] if pick else None,
             "strategie": "prijsjacht" if pick else None,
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
                                     "bron_eerlijk": dg.get("beste_bron"), "bet": bool(pick),
                                     "reden": ("bet geworden (regel 14)" if pick
                                               else "onder de lat van 2,0%")} if dg else None),
             "meetrij": None,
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
                             "robuustheid": None, "meetstand_lat": False},
                 } for c in d["alle"]]
            m["candidates_evaluated"] = d["n_selecties"]
            m["reason"] = (f"MEETSTAND — geen bet en geen meetrij uit het modelspoor: de sterkste "
                           f"van {d['n_selecties']} selecties is {d['beste']['market_base']} "
                           f"{d['beste']['selection']} @{d['beste']['odds']:.4f} op "
                           f"+{d['beste']['edge_pp']:.2f} pp, onder de lat van "
                           f"{meetstand.LAT_PP} pp."
                           + (f" Dit duel is wél een PRIJSJACHTBET: {pick['market']} "
                              f"{pick['selection']} @{pick['odds']} bij Unibet NL, "
                              f"{pick['ev']*100:+.2f}% boven de eerlijke Pinnacle-prijs. Die bet "
                              f"draagt geen eigen kansschatting (par. 2, uitzondering prijsjacht)."
                              if pick else ""))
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
    n_bet = sum(1 for mm in matches if mm.get("bet"))
    comps[naam] = {"status": "GEANALYSEERD", "matches": matches,
                   "note": f"{len(matches)} duel(s), alle {n_door} doorgerekend op schoten-xG; "
                           f"0 meetrijen, {n_bet} prijsjachtbet(s). "
                           f"Prijsbron: The Odds API bulk (h2h+spreads+totals, regio eu); "
                           f"Pinnacle apart de-vigd voor stap 2 en het kalibratieblok."}
state["competitions"] = comps

state["credits"] = {
    "markten_gekocht": {"h2h": 1, "spreads": 1, "totals": 1, "btts": 0,
                        "double_chance": "uit de ±0.5-lijn van spreads"},
    "uitgegeven": 3,
    "waaraan": "1 bulk-aanroep (h2h+spreads+totals, regio eu) à 3 credits, voor de enige "
               "competitie met duels. Stage 0 kostte 0 (niets af te wikkelen en niets te "
               "markeren uit eerdere runs); football-data.co.uk, BetExplorer en de ESPN site-API "
               "kosten niets.",
    "verspild": 0,
    "over": 6057, "plafond": 400, "plafond_bereikt": False,
    "marktbalans": "geslaagd: de enige competitie met duels kreeg in dezelfde bulk-aanroep een "
                   "doelpuntenmarkt (totals) én drie uitkomstmarkten (h2h, spreads met de 0.0- en "
                   "±0.5-lijn). Eén van één.",
    "niet_gekocht": {"BTTS": "niet opgevraagd — 2 credits per duel, en het modelspoor publiceert "
                             "onder de meetstand niets (par. 1a stap 2)"},
}

state["selectie_5b"] = {
    "kandidaten": sum(v["n_selecties"] for v in sel["per_duel"].values()),
    "boven_drempel": 0, "gepubliceerd": len(bets["picks"]),
    "boven_de_meetlat": len(boven),
    "duels_boven_de_meetlat": 0,
    "gemarkeerd_voor_slotkoers": 0,
    "prijsjachtsignalen": len(pj["beste"]),
    "reden": "Het modelspoor publiceert onder de meetstand niets (par. 3 punt 1) en had vandaag "
             "ook niets te schaduwen: geen van de 108 selecties haalt de lat van 12,0 pp. De twee "
             "gepubliceerde regels komen van prijsjacht (regel 14), allebei op het gelijkspel.",
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("weggeschreven:", STATE)
for naam, c in comps.items():
    print(f"  {c['status']:22s} {naam:30s} {len(c['matches'])} duel(s)")
print("\nhoogste edge:", state["meetstand"]["hoogste_edge_selectie"])
print("poort 8 op de bets:", p8)
