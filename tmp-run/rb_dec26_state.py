"""Stage 6 — het voortgangsbestand van Run B, 26 dec 2026 (MEETSTAND dag 20; prijsjacht dag 11).

Twee keuzes ongewijzigd overgenomen van 7 t/m 24 dec:
1. GEEN `near_miss`-blokken voor de kandidaten die de meetlat niet halen — die zouden een
   populatie van EEN methode (schoten-xG) in dezelfde reeks duwen als de kandidaten van twee
   methodes op Fotmob-xG (par. 5b `lijstlengte`, par. 1e `underdog_ruw`). Ze staan wel volledig in
   `all_candidates`, en `report.py` rendert daaruit de rangschikking en "Net niet".
2. De schoten-xG-kans gaat in het kalibratieblok als `p_xg_schoten` en niet als `p_xg`.
"""
import json
from datetime import date
from scripts import calibration, meetstand, prijsjacht, ranking, sides

DAY = date(2026, 12, 26)
STATE = f"data/run-state/{DAY}-run-b.json"
SCRATCH = "/tmp/claude-0/-home-user-football/6148e34b-3981-5727-a2c7-e8e12c3d7b0b/scratchpad"

rl = json.load(open("tmp-run/rb_dec26_runlist.json"))
probs = json.load(open("tmp-run/rb_dec26_probs.json"))
sel = json.load(open("tmp-run/rb_dec26_select.json"))
pj = json.load(open("tmp-run/rb_dec26_prijsjacht.json"))
pjd = {f"{r['home']}|{r['away']}": r for r in json.load(open("tmp-run/rb_dec26_prijsjacht_diag.json"))}
meetrijen = json.load(open("tmp-run/rb_dec26_shadow.json"))
pinr = {r["match"]: r for r in json.load(open("tmp-run/rb_dec26_pinnacle.json"))}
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
# Geen bekers op de Run B-runlijst, dus `cups.filter_runlist` doet hier niets: alle zeventien
# competities staan altijd op de lijst en `BUITEN DE RUNLIJST` komt bij Run B niet voor.

state = json.load(open(STATE))
state["parameters"] = {
    "MAX_DEEP_ANALYSES": ranking.max_deep_analyses(DAY),
    "MAX_SHORTLIST": ranking.max_shortlist(DAY),
    "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
    "MIN_ODDS": 1.30, "MAX_ODDS": 6.00, "dagsoort": "zaterdag (Tweede Kerstdag)",
    "meetstand_LAT_PP": meetstand.LAT_PP,
    "meetstand_MAX_METEN_PER_RUN": meetstand.MAX_METEN_PER_RUN,
    "prijsjacht_MIN_EV": prijsjacht.MIN_EV,
    "prijsjacht_MAX_METEN_PER_RUN": prijsjacht.MAX_METEN_PER_RUN,
    "prijsjacht_BETS_PER_RUN": prijsjacht.BETS_PER_RUN,
    "prijsjacht_MAX_UUR": prijsjacht.MAX_UUR,
    "opmerking": "MAX_SHORTLIST (5 op zaterdag) en de twee drempels horen bij het modelspoor en "
                 "binden vandaag niet: het modelspoor publiceert onder de meetstand niets en "
                 "selecteert op meetstand_LAT_PP. prijsjacht_BETS_PER_RUN (3) bindt evenmin, want "
                 "er is nul signaal boven de lat van 2,0%. MAX_DEEP_ANALYSES (55 op zaterdag) "
                 "bindt ook niet: 25 duels in het venster en alle 25 doorgerekend.",
}

alle_kand = [(c, v) for v in sel["per_duel"].values() for c in v["alle"]]
beste_overall, beste_duel = (max(alle_kand, key=lambda t: t[0]["edge_pp"]) if alle_kand else (None, None))
boven = [(c, v) for c, v in alle_kand if c["edge_pp"] >= meetstand.LAT_PP]

# De drie duels boven de lat tegen de grootste afwijkingen van Pinnacle (stap 2 van Stage 5).
lat_duels = {r["match"] for r in meetrijen}
gerangschikt = sorted((x for x in pinr.values() if x["verschil_pp"] is not None),
                      key=lambda x: -x["verschil_pp"])
rangen = [i + 1 for i, x in enumerate(gerangschikt) if x["match"] in lat_duels]
afw_lat = [x["verschil_pp"] for x in gerangschikt if x["match"] in lat_duels]
afw_rest = [x["verschil_pp"] for x in gerangschikt if x["match"] not in lat_duels]

# Poort 8 op de drie meetrijen, ter informatie (de meetstand past hem niet toe).
KANT = {"Leicester City – AFC Wimbledon": "away",
        "Shrewsbury Town – Swindon Town": "home",
        "Oldham Athletic – York City": "home"}
p8 = []
for r in meetrijen:
    pr = pinr[r["match"]]
    g = sides.check(KANT[r["match"]], tuple(pr["pinnacle_odds"]), today=DAY)
    p8.append({"match": r["match"], "kant": KANT[r["match"]], "zou_blokkeren": bool(g.would_block),
               "reden": g.reason})

state["meetstand"] = {
    "actief": True, "sinds": "2026-12-07", "dag_nummer": 20,
    "besluit": "gebruiker, 6 dec 2026 (par. 3 'Meetstand')",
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
               "edge_pp": r["edge_pp"], "edge_split": r.get("edge_split"),
               "meten": bool(r.get("meten"))} for r in meetrijen],
    "waarom": (f"De eerste Run B-dag met duels sinds 23 december: 25 van 25 duels in het "
               f"inzetvenster kregen een schoten-xG-kans en alle 25 ook een splitskans. "
               f"{len(boven)} van de {sum(v['n_selecties'] for v in sel['per_duel'].values())} "
               f"selecties in de koersband staan boven de lat van {meetstand.LAT_PP} pp, verdeeld "
               f"over {len(meetrijen)} duels; van elk duel gaat de sterkste selection_score als "
               f"meetrij mee en alle drie zijn gemarkeerd voor een slotkoers "
               f"(MAX_METEN_PER_RUN = {meetstand.MAX_METEN_PER_RUN}, bindt dus net niet)."),
    "poort_8_naast_de_lat": {
        "per_rij": p8,
        "meting": (f"{sum(1 for x in p8 if x['zou_blokkeren'])} van de {len(p8)} meetrijen zou door "
                   f"poort 8 zijn tegengehouden. Dat is een BREUK met het patroon van Run A, dat "
                   f"vijf dagen op rij alle meetrijen op de zwakkere kant had: Shrewsbury Town – "
                   f"Swindon Town staat op de FAVORIETENKANT (48,0% om 25,8% bij Pinnacle) en is "
                   f"daarmee de eerste meetrij sinds 19 december waar poort 8 opengaat."),
        "rem": "Drie rijen op een dag. Par. 6d vraagt ~30 gevallen; dit verzet geen parameter.",
    },
    "lat_valt_samen_met_de_grootste_afwijking_van_pinnacle": {
        "duels_boven_de_lat": sorted(lat_duels),
        "rangen_in_de_afwijkingslijst": rangen,
        "gem_afwijking_lat_pp": round(sum(afw_lat) / len(afw_lat), 2) if afw_lat else None,
        "gem_afwijking_rest_pp": round(sum(afw_rest) / len(afw_rest), 2) if afw_rest else None,
        "meting": (f"De drie duels boven de lat staan op plek {', '.join(map(str, rangen))} van de "
                   f"25 in de afwijking tussen de eigen schoten-xG-kans en de de-vigde "
                   f"Pinnacle-prijs: gemiddeld {sum(afw_lat)/len(afw_lat):.2f} pp tegen "
                   f"{sum(afw_rest)/len(afw_rest):.2f} pp voor de overige 22. Dat is dezelfde "
                   f"waarneming die Run A vanochtend op 29 duels deed (5 van 5, 15,53 tegen "
                   f"6,80 pp): de lat van 12 pp selecteert op ONENIGHEID met de scherpste "
                   f"bookmaker en niet op marge. Nu voor het eerst in twee richtingen — bij "
                   f"Leicester en Oldham geeft de eigen methode de underdog meer kans, bij "
                   f"Shrewsbury juist de favoriet."),
        "rem": "Twee rundagen, acht duels. Par. 6d vraagt ~30 gevallen voordat een reeks gelezen "
               "mag worden; dit is een waarneming en verzet geen parameter.",
    },
    "poort_5": ("niet meetbaar (meetstand) — één methode, dus geen bevestiging door een tweede. "
                "Ter informatie: de splitsmethode bevestigt alle DRIE de meetrijen in richting "
                "(Oldham +23,03 pp, Shrewsbury +9,37 pp, AFC Wimbledon +1,99 pp), dus poort 5 "
                "zou onder het gewone regime bij alle drie zijn opengegaan. Dat is het spiegelbeeld "
                "van Run A vanochtend, waar de splitsmethode drie van de vijf tegensprak."),
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 403, dus geen contextblok",
    "poorten_6_8_9": "niet toegepast: de backtest van 6 dec waartegen deze reeks wordt gelegd "
                     "selecteerde op dezelfde vier regels zonder die remmen.",
}

evs_lijst = sorted((d["beste_ev"] for d in pjd.values() if d["beste_ev"] is not None), reverse=True)
state["prijsjacht"] = {
    "actief": True, "sinds": "2026-12-16", "dag_nummer": 11,
    "besluit": "gebruiker, 16 dec 2026 (par. 3 Meetstand, regel 10-18)",
    "echte_bets_sinds": "2026-12-17 (regel 14)",
    "boek": "unibet_nl (de enige Nederlandse bookmaker van de gebruiker in The Odds API)",
    "min_ev": prijsjacht.MIN_EV,
    "duels_met_prijzen": len(pjd),
    "duels_met_pinnacle": sum(1 for r in pjd.values() if r["pinnacle"]),
    "duels_met_unibet_nl": sum(1 for r in pjd.values() if r["unibet"]),
    "signalen": len(pj["beste"]),
    "bets": 0,
    "schaduwrijen": 0,
    "vertaler_nodig_bij_de_beste_ev": sum(1 for r in pjd.values() if r.get("beste_bron") == "vertaler"),
    "beste_ev": evs_lijst[0] if evs_lijst else None,
    "beste_ev_selectie": ("Stevenage – Reading · 1X2 1 (Stevenage wint) @3.55 bij Unibet NL · "
                          "+1,49% boven de eerlijke Pinnacle-prijs — 51 honderdsten onder de lat"),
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
    "waarom": ("Nul signalen op 25 duels, en de vergelijking had nergens een gat: Pinnacle noteert "
               "alle 25 duels en Unibet NL ook, op h2h en totals allebei. Twee duels staan boven "
               "nul en 23 eronder, tot -5,46%. Unibet NL zit op deze twee Engelse divisies dus "
               "systematisch ONDER de margevrije Pinnacle-prijs; dat is de gewone stand van zaken "
               "en geen storing. BETS_PER_RUN (3) bindt niet."),
    "stop_en_doorgaregel": {
        "afgewikkelde_prijsjachtpicks_met_slotkoers": 11,
        "van_de_30_die_de_regel_vraagt": 30,
        "gem_clv_pinnacle": 0.079,
        "verliesgrens_eenheden": -50,
        "opmerking": "Onveranderd sinds vanochtend: 11 van de 30 afgewikkelde picks met slotkoers. "
                     "Er is niets te lezen en niets voor te leggen (par. 9, rem 3). De twee picks "
                     "van Run A van vandaag staan nog open.",
    },
}

state["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 403 (Cloudflare-botcontrole), vandaag opnieuw gemeten",
    "sinds": "2026-12-02",
    "dagen_op_rij": 25,
    "gevolg": "geen xG, geen context (poort 7 niet meetbaar), geen uitslagen via Fotmob, geen "
              "fixtures en geen marktvorm (scripts/marketform.py leest Fotmob) en geen "
              "voorbeschouwingsblok (par. 6b-5i, scripts/preview.py); par. 3 Meetstand is daarop "
              "het antwoord",
    "idcheck": "afsluitcode 1, 33 van de 33 id's met HTTP 403 — dezelfde lezing als elke run sinds "
               "13 december: die regel is geschreven voor een FOUT id bij een werkende bron, en "
               "een fout id geeft 32 keer OK en één keer een lege stand, niet 33 keer dezelfde "
               "HTTP-fout. Niet vooraan in de notificatie.",
    "understat": "foutpagina op getLeagueData (geen JSON) — onveranderd sinds 9 dec",
    "fixtures_deze_run": "ESPN site-API gaf 25 duels in het inzetvenster; The Odds API /events gaf "
                         "er onafhankelijk ook 25 en BetExplorer markeerde er 25 als is_today. "
                         "Drie bronnen, hetzelfde antwoord, geen duel dat er bij één ontbreekt.",
    "uitslagen_deze_run": "niets af te wikkelen: de enige openstaande rijen zijn de twee picks en "
                          "vijf meetrijen die Run A vanochtend heeft geschreven, en die trappen "
                          "vanmiddag pas af.",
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
            bron.append("ESPN-daglijst 26 én 27 dec leeg")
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
        meetrij = next((m for m in meetrijen if m["match"] == f"{r['home']} – {r['away']}"), None)
        pr = pinr.get(f"{r['home']} – {r['away']}")
        m = {"competition": naam, "match": f"{r['home']} – {r['away']}",
             "home": r["home"], "away": r["away"],
             "kickoff_utc": r["kickoff_utc"], "kickoff_nl": r["kickoff_nl"],
             "fixture_bron": "ESPN site-API + The Odds API /events + BetExplorer",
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
             "pinnacle_devig_1x2": pr["markt_devig"] if pr else None,
             "pinnacle_bron": pr["bron"] if pr else None,
             "pinnacle_marge_pct": (pr or {}).get("marge_pct"),
             "afwijking_vs_pinnacle_pp": pr["verschil_pp"] if pr else None,
             "prijsjacht_signaal": ({"beste_ev": dg["beste_ev"], "beste_selectie": dg["beste_sel"],
                                     "bron_eerlijk": dg.get("beste_bron"), "bet": False,
                                     "reden": "onder de lat van 2,0%"} if dg else None),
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
                               f"{meetstand.LAT_PP} pp; de sterkste gaat naar het schaduwlogboek"
                               + (" met `meten: true`." if meetrij.get("meten") else
                                  ", zonder slotkoers (MAX_METEN_PER_RUN is op).")
                               + " Par. 3 Meetstand punt 1 verbiedt publiceren.")
            else:
                m["reason"] = (f"MEETSTAND — geen bet en geen meetrij: de sterkste van "
                               f"{d['n_selecties']} selecties is {d['beste']['market_base']} "
                               f"{d['beste']['selection']} @{d['beste']['odds']:.4f} op "
                               f"+{d['beste']['edge_pp']:.2f} pp, onder de lat van {meetstand.LAT_PP} pp.")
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
    n_meet = sum(1 for mm in matches if mm.get("meetrij"))
    comps[naam] = {"status": "GEANALYSEERD", "matches": matches,
                   "note": f"{len(matches)} duel(s), alle {n_door} doorgerekend op schoten-xG; "
                           f"{n_meet} meetrij(en), 0 prijsjachtbets. "
                           f"Prijsbron: The Odds API bulk (h2h+spreads+totals, regio eu); "
                           f"Pinnacle apart de-vigd voor stap 2 en het kalibratieblok."}
state["competitions"] = comps

state["credits"] = {
    "markten_gekocht": {"h2h": 1, "spreads": 1, "totals": 1, "btts": 0,
                        "double_chance": "uit de ±0.5-lijn van spreads"},
    "uitgegeven": 9,
    "waaraan": "3 bulk-aanroepen (h2h+spreads+totals, regio eu) à 3 credits = 9, voor de drie "
               "competities met duels. Stage 0 kostte 0 (niets af te wikkelen en niets te "
               "markeren uit eerdere runs); football-data.co.uk, BetExplorer en de ESPN site-API "
               "kosten niets.",
    "verspild": 0,
    "over": 6199, "plafond": 400, "plafond_bereikt": False,
    "marktbalans": "geslaagd met marge: alle drie de competities met duels kregen in dezelfde "
                   "bulk-aanroep een doelpuntenmarkt (totals) én drie uitkomstmarkten (h2h, "
                   "spreads met de 0.0- en ±0.5-lijn). Drie van de drie.",
    "niet_gekocht": {"BTTS": "niet opgevraagd — 2 credits per duel, en het modelspoor publiceert "
                             "onder de meetstand niets (par. 1a stap 2)"},
}

state["selectie_5b"] = {
    "kandidaten": sum(v["n_selecties"] for v in sel["per_duel"].values()),
    "boven_drempel": 0, "gepubliceerd": 0,
    "boven_de_meetlat": len(boven),
    "duels_boven_de_meetlat": len(meetrijen),
    "gemarkeerd_voor_slotkoers": sum(1 for r in meetrijen if r.get("meten")),
    "prijsjachtsignalen": 0,
    "reden": "Het modelspoor publiceert onder de meetstand niets (par. 3 punt 1), ook niet nu drie "
             "duels de meetlat halen; die drie gaan als schaduwrij mee. Prijsjacht gaf nul "
             "signalen boven de lat van 2,0%, dus er is vandaag niets gepubliceerd.",
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("weggeschreven:", STATE)
for naam, c in comps.items():
    print(f"  {c['status']:22s} {naam:30s} {len(c['matches'])} duel(s)")
print("\nrangen van de lat-duels in de Pinnacle-afwijking:", rangen)
print("poort 8:", [(x["match"], x["zou_blokkeren"]) for x in p8])
