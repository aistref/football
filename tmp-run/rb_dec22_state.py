"""Stage 6 — het voortgangsbestand van Run B, 22 dec 2026 (MEETSTAND dag 16; prijsjacht dag 7).

Twee keuzes ongewijzigd overgenomen van 7 t/m 21 dec:
1. GEEN `near_miss`-blokken voor de kandidaten die de meetlat niet halen — die zouden een
   populatie van EEN methode (schoten-xG) in dezelfde reeks duwen als de kandidaten van twee
   methodes op Fotmob-xG (§5b `lijstlengte`, §1e `underdog_ruw`). Ze staan wel volledig in
   `all_candidates`, en `report.py` rendert daaruit de rangschikking en "Net niet".
2. De schoten-xG-kans gaat in het kalibratieblok als `p_xg_schoten` en niet als `p_xg`.
"""
import sys, json
sys.path.insert(0, ".")
from datetime import date
from scripts import meetstand, prijsjacht, ranking

DAY = date(2026, 12, 22)
STATE = f"data/run-state/{DAY}-run-b.json"

rl = json.load(open("tmp-run/rb_dec22_stage1.json"))
probs = json.load(open("tmp-run/rb_dec22_probs.json"))
sel = json.load(open("tmp-run/rb_dec22_select.json"))
odds_all = json.load(open("tmp-run/rb_dec22_odds.json"))
pj = json.load(open("tmp-run/rb_dec22_prijsjacht.json"))
pjd = {f"{r['home']}|{r['away']}": r for r in json.load(open("tmp-run/rb_dec22_prijsjacht_diag.json"))}
bets = json.load(open("tmp-run/rb_dec22_bets.json"))
meetrijen = json.load(open("tmp-run/rb_dec22_shadow.json"))
pinr = {r["match"]: r for r in json.load(open("tmp-run/rb_dec22_pinnacle.json"))}
bx = json.load(open("tmp-run/rb_dec22_bx.json"))
TIER = sel["tier"]

state = json.load(open(STATE))
state["parameters"] = {
    "MAX_DEEP_ANALYSES": ranking.max_deep_analyses(DAY),
    "MAX_SHORTLIST": ranking.max_shortlist(DAY),
    "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
    "MIN_ODDS": 1.30, "MAX_ODDS": 6.00, "dagsoort": "dinsdag",
    "meetstand_LAT_PP": meetstand.LAT_PP,
    "meetstand_MAX_METEN_PER_RUN": meetstand.MAX_METEN_PER_RUN,
    "prijsjacht_MIN_EV": prijsjacht.MIN_EV,
    "prijsjacht_MAX_METEN_PER_RUN": prijsjacht.MAX_METEN_PER_RUN,
    "prijsjacht_BETS_PER_RUN": prijsjacht.BETS_PER_RUN,
    "prijsjacht_MAX_UUR": prijsjacht.MAX_UUR,
    "opmerking": "MAX_SHORTLIST (2 op dinsdag) en de twee drempels horen bij het modelspoor en "
                 "binden vandaag niet: het modelspoor publiceert onder de meetstand niets en "
                 "selecteert op meetstand_LAT_PP. Er zijn geen gepubliceerde bets, want "
                 "prijsjacht gaf nul signalen boven MIN_EV; prijsjacht_BETS_PER_RUN (3) bindt "
                 "daarmee niet. MAX_DEEP_ANALYSES (40 op dinsdag) bindt evenmin: er staat één "
                 "duel in het inzetvenster en dat is doorgerekend.",
}

alle_kand = [(c, v) for v in sel["per_duel"].values() for c in v["alle"]]
beste_overall, beste_duel = (max(alle_kand, key=lambda t: t[0]["edge_pp"]) if alle_kand else (None, None))
boven = [(c, v) for c, v in alle_kand if c["edge_pp"] >= meetstand.LAT_PP]

state["meetstand"] = {
    "actief": True, "sinds": "2026-12-07", "dag_nummer": 16,
    "besluit": "gebruiker, 6 dec 2026 (§3 'Meetstand')",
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
    "rijen": [],
    "waarom": ("Het enige duel in het inzetvenster — Mansfield Town – Leyton Orient in de English "
               "League One — kreeg zowel een schoten-xG-kans als een splitskans; football-data."
               "co.uk dekt League One als E2 met schotenkolommen. Van de vijftien selecties in de "
               "koersband haalt er geen de lat van 12,0 pp. De hoogste is Under 2,75 @2,03 bij "
               "Pinnacle op +4,45 pp, en de hoogste op selection_score is Under 3 @1,76 bij "
               "Coolbet op +4,02 pp. Nul meetrijen, nul markeringen — de derde Run B-dag op rij "
               "zonder enige meetrij."),
    "poort_5": ("niet meetbaar (meetstand) — één methode, dus geen bevestiging door een tweede. "
                "Ter informatie, en het is de opvallendste waarneming van deze run: de twee "
                "methodes spreken elkaar op dit duel scherp tegen. De schoten-xG-methode zet "
                "Mansfield op 47,7% thuiswinst, de splitsmethode op 17,1% en Leyton Orient op "
                "52,8%. Op de uitkomstmarkten wijzen ze dus tegengesteld: poort 5 zou élke "
                "1X2-, DNB- en handicapselectie van dit duel hebben tegengehouden. Op de "
                "doelpuntenmarkten zijn ze het wél eens over het teken, en daar liggen ook de "
                "drie hoogste edges. Het maakt vandaag niets uit, want niets haalt de lat."),
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 403, dus geen contextblok",
    "poorten_6_8_9": "niet toegepast: de backtest van 6 dec waartegen deze reeks wordt gelegd "
                     "selecteerde op dezelfde vier regels zonder die remmen.",
}

state["prijsjacht"] = {
    "actief": True, "sinds": "2026-12-16", "dag_nummer": 7,
    "besluit": "gebruiker, 16 dec 2026 (§3 Meetstand, regel 10-18)",
    "echte_bets_sinds": "2026-12-17 (regel 14)",
    "boek": "unibet_nl (de enige Nederlandse bookmaker van de gebruiker in The Odds API)",
    "min_ev": prijsjacht.MIN_EV,
    "odds_captured_at": bets["captured_at"],
    "duels_met_prijzen": len(pjd),
    "duels_met_pinnacle": sum(1 for r in pjd.values() if r["pinnacle"]),
    "duels_met_unibet_nl": sum(1 for r in pjd.values() if r["unibet"]),
    "signalen": len(pj["beste"]),
    "bets": len(bets["picks"]),
    "schaduwrijen": len(bets["shadow"]),
    "vertaler_gebruikt": sum(1 for s in pj["beste"] if s["bron_eerlijk"] != "Pinnacle"),
    "beste_ev": max((r["beste_ev"] for r in pjd.values() if r["beste_ev"] is not None), default=None),
    "beste_ev_selectie": ("geen enkel signaal boven de lat; de hoogste EV van de dag is "
                          "Mansfield Town – Leyton Orient, 1X2 1 (Mansfield Town wint) @ 2,04 bij "
                          "Unibet NL, en die staat 4,65% ONDER de eerlijke Pinnacle-prijs"),
    "ev_per_duel": [{"match": f"{r['home']} – {r['away']}", "competition": r["comp"],
                     "beste_ev": r["beste_ev"], "beste_selectie": r["beste_sel"],
                     "unibet_markten": r["unibet_markten"], "boeken": r["boeken"]}
                    for r in sorted(pjd.values(), key=lambda r: -(r["beste_ev"] or -9))],
    "waarom": ("Nul signalen. De opzet was vandaag wél compleet — het enige duel in het venster "
               "heeft een sportkey, veertien boeken noteren het, Pinnacle zit erbij en Unibet NL "
               "ook, op 1X2 en Over/Under. Unibet NL staat alleen op alle vijf de vergelijkbare "
               "selecties onder de eerlijke prijs, met −4,65% als hoogste. Dat is een andere "
               "soort nul dan de drie dagen ervoor, waar er simpelweg niets te vergelijken viel. "
               "Vierde Run B-dag op rij zonder signaal."),
    "per_competitie": pj["per_comp"],
    "stop_en_doorgaregel": {
        "afgewikkelde_prijsjachtpicks_met_slotkoers": 11,
        "van_de_30_die_de_regel_vraagt": 30,
        "gem_clv_pinnacle": 0.079,
        "lopende_stand_eenheden": 2.30, "lopende_stand_euro": 11.50,
        "verliesgrens_eenheden": -50,
        "opmerking": "11 van de 30 afgewikkelde picks met slotkoers; er is niets te lezen en "
                     "niets voor te leggen (§9, rem 3). De verliesgrens (−50 eenheden) is niet "
                     "in zicht. Deze run heeft niets afgewikkeld, dus de stand is onveranderd "
                     "ten opzichte van Run A van vanochtend.",
    },
}

state["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 403 (Cloudflare-botcontrole) — vandaag opnieuw rechtstreeks "
            "gemeten met scripts/idcheck.py: alle 33 competitie-id's geven "
            "'FotmobError: HTTP 403 op https://www.fotmob.com/api/data/leagues?id=...', op beide "
            "seizoensnotaties",
    "sinds": "2026-12-02",
    "dagen_op_rij": 21,
    "gevolg": "geen xG, geen context (poort 7 niet meetbaar), geen uitslagen via Fotmob, geen "
              "fixtures en geen marktvorm (scripts/marketform.py leest Fotmob) en geen "
              "voorbeschouwingsblok (§6b-5i, scripts/preview.py); §3 Meetstand is daarop het "
              "antwoord",
    "understat": "dekt geen enkele competitie van deze runlijst — niet aangeroepen",
    "fixtures_deze_run": "drie bronnen, en ze zijn het volledig eens. The Odds API /events (0 "
                         "credits over 12 sportkeys) gaf één duel in het inzetvenster; "
                         "BetExplorer gaf datzelfde duel onder een kortere naam en geen tweede; "
                         "de ESPN site-API bevestigt het met eng.3 en geeft voor de vijftien "
                         "andere competities nul events. Voor de vijf competities zonder "
                         "sportkey (CZE, CRO, HUN, ROU, KKD) is BetExplorer de enige bron en die "
                         "toont nul rijen met een label van vandaag.",
    "naamkoppeling": "Vijfde geval in tien dagen: /events noemt de thuisploeg 'Mansfield Town' en "
                     "BetExplorer 'Mansfield'. teamnames.norm koppelt die twee niet, dus zonder "
                     "de handmatige gelijkstelling in rb_dec22_merge.py zou hetzelfde duel twee "
                     "keer in het rapport zijn gekomen. Geen bet en geen meetrij, dus deze keer "
                     "raakt het geen enkele uitkomst — maar het is dezelfde stille faalvorm als "
                     "op 13, 19, 20 en 21 december.",
    "uitslagen_deze_run": "niet nodig — er stond niets open om af te wikkelen (Stage 0).",
}

comps = {}
for naam in list(rl["mee"]):
    rows = rl["per_comp"].get(naam, [])
    if not rows:
        bxs = bx.get(naam, {})
        n_bx = len(bxs.get("rows", []))
        comps[naam] = {"status": "GEEN WEDSTRIJD", "matches": [],
                       "note": ("niets in het inzetvenster [08:00 NL 22 dec, 08:00 NL 23 dec); "
                                + (f"BetExplorer toont {n_bx} komend(e) duel(s), geen daarvan vandaag"
                                   if n_bx else "BetExplorer toont nul rijen (winterstop of seizoen af)")
                                + ("; geen sportkey bij The Odds API"
                                   if naam in rl["errs"] else
                                   "; The Odds API /events geeft geen duel in het venster"))}
        continue
    matches = []
    for r in rows:
        key = f"{naam}|{r['home']} – {r['away']}"
        prec = probs.get(key)
        d = sel["per_duel"].get(key)
        dg = pjd.get(f"{r['home']}|{r['away']}")
        pr = pinr.get(f"{r['home']} – {r['away']}")
        m = {"competition": naam, "match": f"{r['home']} – {r['away']}",
             "home": r["home"], "away": r["away"],
             "kickoff_utc": r["kickoff_utc"], "kickoff_nl": r["kickoff_nl"].split(" ")[1],
             "fixture_bron": ("The Odds API /events (bevestigd door BetExplorer en de ESPN site-API)"
                              if r["fixture_source"] == "oddsapi_events"
                              else "BetExplorer (geen sportkey bij The Odds API)"),
             "bet": False, "pick_id": None,
             "tier": TIER if d else "NONE",
             "meetstand_methode": ("schoten-xG" if (prec and prec.get("xg_proxy")) else "geen schoten"),
             "basis_per_wedstrijd": (prec or {}).get("basis"),
             "lambdas": ({"schoten_xg": [prec["xg_proxy"]["lambda_home"], prec["xg_proxy"]["lambda_away"]]}
                         if prec and prec.get("xg_proxy") else {}),
             "p_split_1x2": ([prec["split"]["home"], prec["split"]["draw"], prec["split"]["away"]]
                             if prec and prec.get("split") else None),
             "markets_checked": sel["markets_checked"].get(key, {}),
             "prijsbron": (d or {}).get("prijsbron"),
             "odds_1x2": r.get("bx_odds"),
             "odds_1x2_bron": (f"BetExplorer — marktgemiddelde over {r['bx_books']} boeken, "
                               "bookmaker niet herleidbaar; de beste prijs per selectie komt uit "
                               "de bulk-aanroep van The Odds API" if r.get("bx_odds")
                               else "The Odds API bulk (beste prijs per selectie)"),
             "pinnacle_devig_1x2": pr["markt_devig"] if pr else None,
             "pinnacle_bron": pr["bron"] if pr else None,
             "afwijking_vs_pinnacle_pp": pr["verschil_pp"] if pr else None,
             "prijsjacht_signaal": ({"beste_ev": dg["beste_ev"], "beste_selectie": dg["beste_sel"],
                                     "bet": False,
                                     "reden": ("onder de lat van 2,0% — Unibet NL staat hier op "
                                               "alle vergelijkbare selecties onder de eerlijke "
                                               "Pinnacle-prijs" if dg["unibet"]
                                               else "Unibet NL noteert dit duel niet, dus er is "
                                                    "geen vergelijking")}
                                    if dg else {"beste_ev": None, "beste_selectie": None,
                                                "bet": False,
                                                "reden": "geen sportkey bij The Odds API, dus geen "
                                                         "prijzen om te vergelijken"}),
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
                 "failed_gate": None if c["edge_pp"] >= meetstand.LAT_PP else "meetstand_lat",
                 "in_backtest_populatie": c["in_backtest_populatie"],
                 "poorten": {"odds": True, "tweede_methode": None, "context": None,
                             "robuustheid": None, "meetstand_lat": c["edge_pp"] >= meetstand.LAT_PP},
                 } for c in d["alle"]]
            m["candidates_evaluated"] = d["n_selecties"]
            m["reason"] = (f"MEETSTAND — geen bet en geen meetrij: de sterkste van "
                           f"{d['n_selecties']} selecties is {d['beste']['market_base']} "
                           f"{d['beste']['selection']} @{d['beste']['odds']:.4f} op "
                           f"+{d['beste']['edge_pp']:.2f} pp, onder de lat van {meetstand.LAT_PP} pp.")
            if pr and prec and prec.get("xg_proxy") and prec.get("split"):
                m["calibration"] = {
                    "market": pr["markt_devig"],
                    "p_xg_schoten": [prec["xg_proxy"]["home"], prec["xg_proxy"]["draw"], prec["xg_proxy"]["away"]],
                    "p_split": [prec["split"]["home"], prec["split"]["draw"], prec["split"]["away"]],
                    "bron_markt": "Pinnacle via The Odds API, de-vigd (§6e)",
                    "let_op": "p_xg ONTBREEKT met opzet: Fotmob geeft 403, dus de gewone "
                              "xG-methode is deze run niet gedraaid. p_xg_schoten is de "
                              "meetstandmethode en een andere populatie.",
                }
        else:
            m["candidates_evaluated"] = 0
            m["reason"] = ("MEETSTAND — niet doorgerekend: "
                           + (prec or {}).get("xg_proxy_reden", "geen schoten-xG-kans")
                           + ". Prijsjacht heeft dit duel wél beoordeeld voor zover er prijzen zijn."
                           if (prec or {}).get("xg_proxy_reden") else "niet doorgerekend")
        matches.append(m)
    n_door = sum(1 for mm in matches if mm.get("all_candidates"))
    comps[naam] = {"status": ("GEANALYSEERD" if n_door else "BUITEN DATADEKKING"),
                   "matches": matches,
                   "note": f"{len(matches)} duel(s), {n_door} doorgerekend op schoten-xG; "
                           f"0 meetrijen, 0 prijsjachtbets."}
state["competitions"] = comps

state["credits"] = {
    "markten_gekocht": {"h2h": 1, "spreads": 1, "totals": 1, "btts": 0,
                        "double_chance": "uit de ±0.5-lijn van spreads"},
    "uitgegeven": 3,
    "waaraan": "1 bulk-aanroep (h2h+spreads+totals, regio eu) à 3 credits. /events over 12 "
               "sportkeys kostte 0 (x-requests-last: 0 op alle twaalf) en Stage 0 had niets af te "
               "wikkelen, dus closing.py kostte 0. football-data.co.uk, BetExplorer en de ESPN "
               "site-API kosten niets.",
    "over": 6258, "plafond": odds_all["cap"], "plafond_bereikt": False,
    "marktbalans": "geslaagd, en met de kleinst mogelijke steekproef: de enige competitie met een "
                   "duel kreeg in dezelfde bulk-aanroep een doelpuntenmarkt (totals, 3 lijnen) én "
                   "de uitkomstmarkten (h2h en spreads, 4 lijnen). Eén van de één. Dat is geen "
                   "ruime marge maar er valt vandaag ook niets anders te kopen.",
    "niet_gekocht": {"BTTS": "niet opgevraagd — 2 credits per duel, en het modelspoor publiceert "
                             "onder de meetstand niets (§1a stap 2)"},
}

state["selectie_5b"] = {
    "kandidaten": sum(v["n_selecties"] for v in sel["per_duel"].values()),
    "boven_drempel": 0, "gepubliceerd": 0,
    "boven_de_meetlat": len(boven),
    "duels_boven_de_meetlat": 0,
    "gemarkeerd_voor_slotkoers": 0,
    "prijsjachtsignalen": len(pj["beste"]),
    "reden": "Nul bets. Het modelspoor publiceert onder de meetstand sowieso niets (§3 punt 1) en "
             "levert vandaag ook geen meetrij: de hoogste edge is +4,45 pp tegen een lat van "
             "12,0 pp. Prijsjacht — het enige spoor dat sinds 17 dec wél publiceert — gaf nul "
             "signalen boven de lat van 2,0%: Unibet NL noteerde het duel wél, maar op alle "
             "vergelijkbare selecties onder de eerlijke Pinnacle-prijs. Dat is een geldige "
             "uitkomst en geen storing.",
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("weggeschreven:", STATE)
for naam, c in comps.items():
    print(f"  {c['status']:22s} {naam:32s} {len(c['matches'])} duel(s)")
