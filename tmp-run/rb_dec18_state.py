"""Stage 6 — het voortgangsbestand van Run B, 18 dec 2026 (MEETSTAND dag 12; prijsjacht dag 3).

Twee keuzes ongewijzigd overgenomen van 7 t/m 17 dec:
1. GEEN `near_miss`-blokken voor de kandidaten die de meetlat niet halen — die zouden een
   populatie van EEN methode (schoten-xG) in dezelfde reeks duwen als de kandidaten van twee
   methodes op Fotmob-xG (par. 5b `lijstlengte`, par. 1e `underdog_ruw`). Ze staan wel volledig in
   `all_candidates`, en `report.py` rendert daaruit de rangschikking en "Net niet".
2. De schoten-xG-kans gaat in het kalibratieblok als `p_xg_schoten` en niet als `p_xg`.
"""
import json
from datetime import date
from scripts import calibration, meetstand, prijsjacht, ranking

DAY = date(2026, 12, 18)
STATE = f"data/run-state/{DAY}-run-b.json"

RUNLIST = [
    "Czech First League (CZE)", "Greek Super League (GRE)", "Eliteserien (NOR)",
    "Allsvenskan (SWE)", "Croatian HNL (CRO)", "Hungarian NB I (HUN)",
    "Romanian SuperLiga (ROU)", "Segunda División (ESP)", "Serie B (ITA)",
    "2. Bundesliga (GER)", "Swiss Super League (SUI)", "Austrian Bundesliga (AUT)",
    "Keuken Kampioen Divisie (NED)", "English League One (ENG)",
    "English League Two (ENG)", "MLS (USA)", "Série A (BRA)",
]
GEEN_SPORTKEY = {"Czech First League (CZE)", "Croatian HNL (CRO)", "Hungarian NB I (HUN)",
                 "Romanian SuperLiga (ROU)", "Keuken Kampioen Divisie (NED)"}

matches = json.load(open("tmp-run/rb_dec18_matches.json"))
probs = json.load(open("tmp-run/rb_dec18_probs.json"))
sel = json.load(open("tmp-run/rb_dec18_select.json"))
mt = json.load(open("tmp-run/rb_dec18_match.json"))
odds_all = json.load(open("tmp-run/rb_dec18_odds.json"))
pj = json.load(open("tmp-run/rb_dec18_prijsjacht.json"))
pjd = {f"{r['home']}|{r['away']}": r for r in json.load(open("tmp-run/rb_dec18_prijsjacht_diag.json"))}
bets = json.load(open("tmp-run/rb_dec18_bets.json"))
meetrijen = json.load(open("tmp-run/rb_dec18_shadow.json"))
pinr = {r["match"]: r for r in json.load(open("tmp-run/rb_dec18_pinnacle.json"))}
TIER = sel["tier"]

state = json.load(open(STATE))
state["parameters"] = {
    "MAX_DEEP_ANALYSES": ranking.max_deep_analyses(DAY),
    "MAX_SHORTLIST": ranking.max_shortlist(DAY),
    "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
    "MIN_ODDS": 1.30, "MAX_ODDS": 6.00, "dagsoort": "vrijdag",
    "meetstand_LAT_PP": meetstand.LAT_PP,
    "meetstand_MAX_METEN_PER_RUN": meetstand.MAX_METEN_PER_RUN,
    "prijsjacht_MIN_EV": prijsjacht.MIN_EV,
    "prijsjacht_MAX_METEN_PER_RUN": prijsjacht.MAX_METEN_PER_RUN,
    "prijsjacht_BETS_PER_RUN": prijsjacht.BETS_PER_RUN,
    "prijsjacht_MAX_UUR": prijsjacht.MAX_UUR,
    "opmerking": "MAX_SHORTLIST (3 op vrijdag) en de twee drempels horen bij het modelspoor en "
                 "binden vandaag niet: het modelspoor publiceert onder de meetstand niets en "
                 "selecteert op meetstand_LAT_PP. De enige gepubliceerde bet komt van prijsjacht "
                 "en wordt begrensd door prijsjacht_BETS_PER_RUN (3).",
}

alle_kand = [(c, v) for v in sel["per_duel"].values() for c in v["alle"]]
beste_overall, beste_duel = (max(alle_kand, key=lambda t: t[0]["edge_pp"]) if alle_kand else (None, None))
boven = [(c, v) for c, v in alle_kand if c["edge_pp"] >= meetstand.LAT_PP]
n_venster = sum(len(v) for v in matches.values())

state["meetstand"] = {
    "actief": True, "sinds": str(meetstand.MEETSTAND_SINDS), "dag_nummer": 12,
    "besluit": "gebruiker, 6 dec 2026 (par. 3 'Meetstand')",
    "methode_selecteert": "schoten-xG op football-data.co.uk (meetstand.xg_proxy_probs, uitweg c)",
    "methode_gelogd": "splitsmethode (meetstand.split_probs, uitweg b) — telt niet mee voor de selectie",
    "lat_pp": meetstand.LAT_PP,
    "in_picks_jsonl": 0,
    "duels_doorgerekend": len(sel["per_duel"]),
    "duels_in_het_venster": n_venster,
    "duels_zonder_schoten": n_venster - len(sel["per_duel"]),
    "schaduwrijen_geschreven": len(meetrijen),
    "hoogste_edge_pp": beste_overall["edge_pp"] if beste_overall else None,
    "hoogste_edge_selectie": (f"{beste_duel['match']} · {beste_overall['market_base']} "
                              f"{beste_overall['selection']} @{beste_overall['odds']:.4f} "
                              f"({beste_overall['book']}) · +{beste_overall['edge_pp']:.2f} pp"
                              if beste_overall else None),
    "gemarkeerd_voor_slotkoers": sum(1 for r in meetrijen if r.get("meten")),
    "rijen": [{"id": r["id"], "match": r["match"], "market": r["market"], "odds": r["odds"],
               "edge_pp": r["edge_pp"], "edge_split": r.get("edge_split"),
               "meten": bool(r.get("meten"))} for r in meetrijen],
    "waarom": (f"Vier van de zestien duels in het venster zijn doorgerekend. De twaalf andere "
               f"staan in competities zonder schotenkolommen bij football-data.co.uk: Keuken "
               f"Kampioen Divisie en Croatian HNL staan er helemaal niet in, Romanian SuperLiga "
               f"en MLS alleen in de extra-bestanden. Dat is het gat dat de meetstand zelf "
               f"benoemt, geen storing. Van de 56 doorgerekende selecties staan er "
               f"{len(boven)} boven de lat van {meetstand.LAT_PP} pp, alle vijf in één duel; "
               f"de hoogste selection_score gaat als meetrij mee en is gemarkeerd voor een "
               f"slotkoers."),
    "poort_5": ("niet meetbaar (meetstand) — één methode, dus geen bevestiging door een tweede. "
                "Ter informatie, en het verschilt van Run A van vanochtend: bij de enige meetrij "
                "wijst de splitsmethode DEZELFDE kant op en nog sterker (+29,01 pp tegen "
                "+16,57 pp op Double Chance Cottbus of gelijkspel). Onder het gewone regime zou "
                "poort 5 hier open hebben gestaan."),
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 403, dus geen contextblok",
    "poorten_6_8_9": "niet toegepast: de backtest van 6 dec waartegen deze reeks wordt gelegd "
                     "selecteerde op dezelfde vier regels zonder die remmen.",
}

sig = pj["beste"][0] if pj["beste"] else None
state["prijsjacht"] = {
    "actief": True, "sinds": "2026-12-16", "dag_nummer": 3,
    "besluit": "gebruiker, 16 dec 2026 (par. 3 Meetstand, regel 10-18)",
    "echte_bets_sinds": "2026-12-17 (regel 14)",
    "boek": "unibet_nl (de enige Nederlandse bookmaker van de gebruiker in The Odds API)",
    "min_ev": prijsjacht.MIN_EV,
    "odds_captured_at": bets["captured_at"],
    "duels_met_prijzen": len(pjd),
    "duels_met_pinnacle": sum(1 for r in pjd.values() if r["pinnacle"]),
    "duels_met_unibet_nl": sum(1 for r in pjd.values() if r["unibet"]),
    "duels_zonder_sportkey": sorted(GEEN_SPORTKEY),
    "signalen": len(pj["beste"]),
    "bets": len(bets["picks"]),
    "schaduwrijen": len(bets["shadow"]),
    "vertaler_gebruikt": sum(1 for s in pj["beste"] if s["bron_eerlijk"] != "Pinnacle"),
    "beste_ev": sig["ev"] if sig else None,
    "beste_ev_selectie": (f"{sig['home']} – {sig['away']} · {sig['market_base']} {sig['selection']} "
                          f"@{sig['price']:.2f} bij Unibet NL · {sig['ev']:+.2%} boven de eerlijke "
                          f"{sig['bron_eerlijk']}-prijs" if sig else None),
    "ev_per_duel": [{"match": f"{r['home']} – {r['away']}", "competition": r["comp"],
                     "beste_ev": r["beste_ev"], "beste_selectie": r["beste_sel"],
                     "unibet_markten": r["unibet_markten"], "boeken": r["boeken"]}
                    for r in sorted(pjd.values(), key=lambda r: -(r["beste_ev"] or -9))],
    "waarom": ("Eén signaal op de vijf duels die een prijs bij The Odds API hebben. Pinnacle en "
               "Unibet NL noteerden alle vijf, dus er is nergens een gat in de vergelijking en de "
               "vertaler was niet nodig. Het signaal staat op +2,27% en daarmee net boven de lat "
               "van 2,0%; de vier andere duels staan negatief, met −1,26% als beste. Het wordt "
               "een bet: één duel, dus BETS_PER_RUN (3) bindt niet, en de aftrap is over veertien "
               "uur en daarmee ruim binnen MAX_UUR (36). De elf duels in de vijf competities "
               "zonder sportkey vallen buiten prijsjacht: zonder Pinnacle- en Unibet-notering is "
               "er niets te vergelijken."),
    "per_competitie": pj["per_comp"],
    "stop_en_doorgaregel": {
        "afgewikkelde_prijsjachtpicks_met_slotkoers": 3,
        "van_de_30_die_de_regel_vraagt": 30,
        "gem_clv_pinnacle": 0.17,
        "verliesgrens_eenheden": -50,
        "opmerking": "3 van de 30 afgewikkelde picks met slotkoers; er is niets te lezen en niets "
                     "voor te leggen (par. 9, rem 3). De verliesgrens is niet in zicht.",
    },
}

state["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 403 (Cloudflare-botcontrole) — vandaag opnieuw gemeten",
    "sinds": "2026-12-02",
    "dagen_op_rij": 17,
    "gevolg": "geen xG, geen context (poort 7 niet meetbaar), geen uitslagen via Fotmob, geen "
              "fixtures en geen marktvorm (scripts/marketform.py leest Fotmob) en geen "
              "voorbeschouwingsblok (par. 6b-5i, scripts/preview.py); par. 3 Meetstand is daarop "
              "het antwoord",
    "idcheck": "scripts/idcheck.py geeft 33 van de 33 id's FOUT met HTTP 403 — dezelfde storing, "
               "geen fout id. Afsluitcode 0.",
    "understat": "niet opgevraagd deze run: Understat dekt geen enkele competitie van deze "
                 "runlijst (alleen PL, La Liga, Bundesliga, Serie A en Ligue 1)",
    "fixtures_deze_run": "The Odds API /events (0 credits) gaf vijf duels in het inzetvenster; "
                         "BetExplorer bevestigde die vijf exact op aftraptijd en vond er elf bij "
                         "in de vijf competities zonder sportkey (Croatian HNL 1, Romanian "
                         "SuperLiga 2, Keuken Kampioen Divisie 8). De vereniging is zestien.",
    "uitslagen_deze_run": "niets af te wikkelen: de enige openstaande pick en de twee "
                          "openstaande schaduwrijen komen van Run A van vanochtend en hebben nog "
                          "niet afgetrapt.",
}

comps = {}
for naam in RUNLIST:
    rows = matches.get(naam, [])
    if not rows:
        if naam in GEEN_SPORTKEY:
            note = ("niets in het inzetvenster [08:00 NL 18 dec, 08:00 NL 19 dec); vastgesteld op "
                    "de BetExplorer-fixturepagina (geen sportkey bij The Odds API)")
        else:
            note = ("niets in het inzetvenster [08:00 NL 18 dec, 08:00 NL 19 dec); bevestigd door "
                    "The Odds API /events en BetExplorer")
        comps[naam] = {"status": "GEEN WEDSTRIJD", "matches": [], "note": note}
        continue
    matches_out = []
    for r in rows:
        key = f"{naam}|{r['home']} – {r['away']}"
        prec = probs.get(key)
        d = sel["per_duel"].get(key)
        bxrow = mt["koppeling"].get(key)
        dg = pjd.get(f"{r['home']}|{r['away']}")
        pick = next((p for p in bets["picks"] if p["home"] == r["home"] and p["away"] == r["away"]), None)
        meetrij = next((m for m in meetrijen if m["match"] == f"{r['home']} – {r['away']}"), None)
        pr = pinr.get(f"{r['home']} – {r['away']}")
        m = {"competition": naam, "match": f"{r['home']} – {r['away']}",
             "home": r["home"], "away": r["away"],
             "kickoff_utc": r["kickoff_utc"], "kickoff_nl": r["kickoff_nl"].split(" ")[1],
             "fixture_bron": " + ".join("The Odds API /events" if b == "oddsapi_events" else "BetExplorer"
                                        for b in r["bronnen"]),
             "bet": bool(pick), "pick_id": pick["id"] if pick else None,
             "tier": TIER if d else "NONE",
             "meetstand_methode": ("schoten-xG" if (prec and prec.get("xg_proxy")) else "geen schoten"),
             "meetstand_reden": None if (prec and prec.get("xg_proxy")) else (prec or {}).get("xg_proxy_reden"),
             "basis_per_wedstrijd": (prec or {}).get("basis"),
             "lambdas": ({"schoten_xg": [prec["xg_proxy"]["lambda_home"], prec["xg_proxy"]["lambda_away"]]}
                         if prec and prec.get("xg_proxy") else {}),
             "p_split_1x2": ([prec["split"]["home"], prec["split"]["draw"], prec["split"]["away"]]
                             if prec and prec.get("split") else None),
             "markets_checked": sel["markets_checked"].get(key, {}),
             "prijsbron": (d or {}).get("prijsbron"),
             "odds_1x2": bxrow["odds"] if bxrow else None,
             "odds_1x2_bron": (f"BetExplorer — marktgemiddelde over {bxrow['books']} boeken, "
                               "bookmaker niet herleidbaar" if bxrow
                               else "niet gevonden bij BetExplorer"),
             "pinnacle_devig_1x2": pr["markt_devig"] if pr else None,
             "pinnacle_bron": pr["bron"] if pr else None,
             "afwijking_vs_pinnacle_pp": pr["verschil_pp"] if pr else None,
             "prijsjacht_signaal": ({"selection": pick["selection"], "odds": pick["odds"],
                                     "ev": pick["ev"], "bron_eerlijk": pick["bron_eerlijk"],
                                     "bet": True} if pick else
                                    ({"beste_ev": dg["beste_ev"], "beste_selectie": dg["beste_sel"],
                                      "bet": False, "reden": "onder de lat van 2,0%"} if dg else
                                     {"bet": False, "reden": "geen sportkey bij The Odds API — "
                                      "geen Pinnacle- en geen Unibet-notering om te vergelijken"})),
             "meetrij": ({"id": meetrij["id"], "market": meetrij["market"], "odds": meetrij["odds"],
                          "edge_pp": meetrij["edge_pp"], "meten": bool(meetrij.get("meten"))}
                         if meetrij else None),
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
            if meetrij:
                m["reason"] = (f"MEETSTAND — meetrij, geen bet: {len(d['boven_de_lat'])} van de "
                               f"{d['n_selecties']} selecties staan boven de lat van "
                               f"{meetstand.LAT_PP} pp; de sterkste gaat met `meten: true` naar "
                               f"het schaduwlogboek. Par. 3 Meetstand punt 1 verbiedt publiceren.")
            else:
                m["reason"] = (f"MEETSTAND — geen bet en geen meetrij: de sterkste van "
                               f"{d['n_selecties']} selecties is {d['beste']['market_base']} "
                               f"{d['beste']['selection']} @{d['beste']['odds']:.4f} op "
                               f"+{d['beste']['edge_pp']:.2f} pp, onder de lat van {meetstand.LAT_PP} pp.")
            if pick:
                m["reason"] += (f" De gepubliceerde bet van dit duel komt NIET uit dit spoor maar "
                                f"uit prijsjacht ({pick['selection']} @{pick['odds']:.2f}, "
                                f"{pick['ev']:+.2%} boven eerlijk) en draagt geen eigen kans.")
            if bxrow and prec and prec.get("xg_proxy") and prec.get("split"):
                mk = calibration.devig(tuple(bxrow["odds"]))
                m["calibration"] = {
                    "market": [round(x, 5) for x in mk],
                    "p_xg_schoten": [prec["xg_proxy"]["home"], prec["xg_proxy"]["draw"], prec["xg_proxy"]["away"]],
                    "p_split": [prec["split"]["home"], prec["split"]["draw"], prec["split"]["away"]],
                    "bron_markt": "BetExplorer-marktgemiddelde, de-vigd (par. 6e)",
                    "let_op": "p_xg ONTBREEKT met opzet: Fotmob geeft 403, dus de gewone "
                              "xG-methode is deze run niet gedraaid. p_xg_schoten is de "
                              "meetstandmethode en een andere populatie.",
                }
        else:
            m["reason"] = ("GEEN BET — buiten de meting van de meetstand: "
                           + ((prec or {}).get("xg_proxy_reden") or "geen kansbron")
                           + ". Prijsjacht kan dit duel ook niet beoordelen"
                           + ("" if dg else " (geen sportkey bij The Odds API)") + ".")
        matches_out.append(m)
    n_door = sum(1 for mm in matches_out if mm.get("all_candidates"))
    n_bet = sum(1 for mm in matches_out if mm["bet"])
    n_meet = sum(1 for mm in matches_out if mm.get("meetrij"))
    if n_door == 0:
        status = "BUITEN DATADEKKING"
        note = (f"{len(matches_out)} duel(s) in het venster, geen enkele doorgerekend: "
                f"football-data.co.uk heeft voor deze competitie geen schotenkolommen "
                f"(par. 3 Meetstand regel 2). Prijzen: "
                + ("geen sportkey bij The Odds API, alleen het BetExplorer-marktgemiddelde."
                   if naam in GEEN_SPORTKEY else "The Odds API bulk."))
    else:
        status = "GEANALYSEERD"
        note = (f"{len(matches_out)} duel(s), {n_door} doorgerekend op schoten-xG; "
                f"{n_meet} meetrij(en), {n_bet} prijsjachtbet(s). "
                f"Prijsbron: The Odds API bulk (h2h+spreads+totals, regio eu), "
                f"marktgemiddelde van BetExplorer ernaast voor het kalibratieblok.")
    comps[naam] = {"status": status, "matches": matches_out, "note": note}
state["competitions"] = comps

state["credits"] = {
    "markten_gekocht": {"h2h": 1, "spreads": 1, "totals": 1, "btts": 0,
                        "double_chance": "uit de ±0.5-lijn van spreads"},
    "uitgegeven": 12,
    "waaraan": "4 bulk-aanroepen (h2h+spreads+totals, regio eu) à 3 credits = 12. /events over "
               "twaalf sportkeys kostte 0; football-data.co.uk en BetExplorer kosten niets. "
               "Stage 0 had niets op te halen, dus geen slotkoerscredits.",
    "over": 6762, "plafond": odds_all["cap"], "plafond_bereikt": False,
    "marktbalans": "geslaagd met marge: alle vier de competities met een sportkey kregen in "
                   "dezelfde bulk-aanroep een doelpuntenmarkt (totals) én drie uitkomstmarkten "
                   "(h2h, spreads met de 0.0- en ±0.5-lijn). Vier van de vier.",
    "niet_gekocht": {"BTTS": "niet opgevraagd — 2 credits per duel, en het modelspoor publiceert "
                             "onder de meetstand niets (par. 1a stap 2)"},
}

state["selectie_5b"] = {
    "kandidaten": sum(v["n_selecties"] for v in sel["per_duel"].values()),
    "boven_drempel": 0, "gepubliceerd": len(bets["picks"]),
    "boven_de_meetlat": len(boven),
    "duels_boven_de_meetlat": len(meetrijen),
    "gemarkeerd_voor_slotkoers": sum(1 for r in meetrijen if r.get("meten")),
    "prijsjachtsignalen": len(pj["beste"]),
    "reden": "Het modelspoor publiceert onder de meetstand niets (par. 3 punt 1), ook niet nu één "
             "duel de meetlat haalt; dat duel gaat als schaduwrij mee. De enige gepubliceerde "
             "regel is de prijsjachtbet van regel 14, en die draagt geen eigen kansschatting.",
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("weggeschreven:", STATE)
for naam, c in comps.items():
    print(f"  {c['status']:22s} {naam:32s} {len(c['matches'])} duel(s)")
