"""Stage 6 — het voortgangsbestand van Run B, 23 dec 2026 (MEETSTAND dag 17; prijsjacht dag 8,
zevende dag met echte bets en de DERDE nulronde op rij voor prijsjacht).

Twee keuzes ongewijzigd overgenomen van 7 t/m 22 dec:
1. GEEN `near_miss`-blokken voor de kandidaten die de meetlat niet halen — die zouden een
   populatie van EEN methode (schoten-xG) in dezelfde reeks duwen als de kandidaten van twee
   methodes op Fotmob-xG (par. 5b `lijstlengte`, par. 1e `underdog_ruw`). Ze staan wel volledig
   in `all_candidates`, en `report.py` rendert daaruit de rangschikking en "Net niet".
2. De schoten-xG-kans gaat in het kalibratieblok als `p_xg_schoten` en niet als `p_xg`.
"""
import json
from datetime import date
from scripts import calibration, meetstand, prijsjacht, ranking

DAY = date(2026, 12, 23)
STATE = f"data/run-state/{DAY}-run-b.json"

rl = json.load(open("tmp-run/rb_dec23_runlist.json"))
probs = json.load(open("tmp-run/rb_dec23_probs.json"))
sel = json.load(open("tmp-run/rb_dec23_select.json"))
mt = json.load(open("tmp-run/rb_dec23_match.json"))
odds_all = json.load(open("tmp-run/rb_dec23_odds.json"))
pj = json.load(open("tmp-run/rb_dec23_prijsjacht.json"))
pjd = {f"{r['home']}|{r['away']}": r for r in json.load(open("tmp-run/rb_dec23_prijsjacht_diag.json"))}
pinr = {r["match"]: r for r in json.load(open("tmp-run/rb_dec23_pinnacle.json"))}
TIER = sel["tier"]
meetrijen = []          # nul rijen: geen enkele selectie haalt de lat
picks = []              # nul bets: prijsjacht gaf nul signalen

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
    "opmerking": "Geen van deze knoppen bindt vandaag. MAX_SHORTLIST (2 op woensdag) en de twee "
                 "drempels horen bij het modelspoor, en dat publiceert onder de meetstand niets; "
                 "het selecteert op meetstand_LAT_PP en haalt die vandaag niet. "
                 "prijsjacht_BETS_PER_RUN (3) bindt niet omdat er nul signalen boven MIN_EV zijn. "
                 "MAX_DEEP_ANALYSES (40 op woensdag) bindt niet: één duel in het venster, "
                 "doorgerekend.",
}

alle_kand = [(c, v) for v in sel["per_duel"].values() for c in v["alle"]]
beste_overall, beste_duel = (max(alle_kand, key=lambda t: t[0]["edge_pp"]) if alle_kand else (None, None))
boven = [(c, v) for c, v in alle_kand if c["edge_pp"] >= meetstand.LAT_PP]

state["meetstand"] = {
    "actief": True, "sinds": "2026-12-07", "dag_nummer": 17,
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
    "waarom": (f"Het enige duel van de runlijst is volledig doorgerekend: een schoten-xG-kans en "
               f"een splitskans, en {sel['per_duel'][list(sel['per_duel'])[0]]['n_selecties']} "
               f"selecties in de koersband over vier markten. Geen enkele haalt de lat van "
               f"{meetstand.LAT_PP} pp — de hoogste staat op "
               f"+{beste_overall['edge_pp']:.2f} pp, {meetstand.LAT_PP - beste_overall['edge_pp']:.2f} "
               f"procentpunt tekort. Nul meetrijen, dus ook niets om voor een slotkoers te "
               f"markeren."),
    "poort_5": ("niet meetbaar (meetstand) — één methode, dus geen bevestiging door een tweede. "
                "Ter informatie, en vandaag wijst hij DEZELFDE kant op als de schotenmethode op "
                "de sterkste selectie: Under 2.5 staat op +2,36 pp op schoten-xG en op +42,35 pp "
                "op de splitsmethode. De twee methodes zijn het dus eens over de richting en "
                "oneens over de omvang; de splitsmethode verwacht 1,69 doelpunt waar de "
                "schotenmethode er 2,54 verwacht. Onder het gewone regime zou poort 5 deze "
                "selectie niet hebben geblokkeerd."),
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 403, dus geen contextblok",
    "poorten_6_8_9": "niet toegepast: de backtest van 6 dec waartegen deze reeks wordt gelegd "
                     "selecteerde op dezelfde vier regels zonder die remmen. Vandaag is er "
                     "sowieso niets om tegen te houden.",
}

sig = pj["beste"][0] if pj["beste"] else None
state["prijsjacht"] = {
    "actief": True, "sinds": "2026-12-16", "dag_nummer": 8,
    "besluit": "gebruiker, 16 dec 2026 (par. 3 Meetstand, regel 10-18)",
    "echte_bets_sinds": "2026-12-17 (regel 14)",
    "boek": "unibet_nl (de enige Nederlandse bookmaker van de gebruiker in The Odds API)",
    "min_ev": prijsjacht.MIN_EV,
    "odds_captured_at": None,
    "duels_met_prijzen": len(pjd),
    "duels_met_pinnacle": sum(1 for r in pjd.values() if r["pinnacle"]),
    "duels_met_unibet_nl": sum(1 for r in pjd.values() if r["unibet"]),
    "signalen": 0,
    "bets": 0,
    "schaduwrijen": 0,
    "vertaler_gebruikt": 0,
    "beste_ev": max((r["beste_ev"] for r in pjd.values() if r["beste_ev"] is not None), default=None),
    "beste_ev_selectie": ("geen enkel signaal boven de lat; de hoogste EV van de dag is "
                          "Olympiakos Piraeus – AEK Athens, 1X2 2 (AEK Athens wint) @ 4,30 bij "
                          "Unibet NL, en die staat 5,25% ONDER de eerlijke Pinnacle-prijs"),
    "ev_per_duel": [{"match": f"{r['home']} – {r['away']}", "competition": r["comp"],
                     "beste_ev": r["beste_ev"], "beste_selectie": r["beste_sel"],
                     "unibet_markten": r["unibet_markten"], "boeken": r["boeken"]}
                    for r in sorted(pjd.values(), key=lambda r: -(r["beste_ev"] or -9))],
    "waarom": ("NUL signalen op één duel, en dat is de DERDE nulronde op rij over beide runs "
               "(1, 1, 4, 6, 0, 0, 0). Het ligt niet aan een gat in de vergelijking: Pinnacle "
               "noteert dit duel en Unibet NL ook, dus de vertaler was nergens nodig en elke "
               "selectie is tegen een echte eerlijke prijs gelegd. Unibet NL biedt hier alleen "
               "h2h en totals aan — vijf selecties samen — en staat op alle vijf ONDER eerlijk: "
               "van -5,25% (AEK Athens wint @ 4,30) tot -10,73% (Under 2.5 @ 1,79). Eén duel is "
               "de kleinste dag die dit spoor kan hebben; met vijf selecties is nul signalen geen "
               "bevinding over Unibet maar over het aantal kansen."),
    "per_competitie": pj["per_comp"],
    "stop_en_doorgaregel": {
        "afgewikkelde_prijsjachtpicks_met_slotkoers": 11,
        "van_de_30_die_de_regel_vraagt": 30,
        "gem_clv_pinnacle": 0.079,
        "lopende_stand_eenheden": None, "lopende_stand_euro": None,
        "verliesgrens_eenheden": -50,
        "opmerking": "Onveranderd: 11 van de 30 afgewikkelde picks met slotkoers, want er zijn "
                     "sinds 20 dec geen prijsjachtbets meer bij gekomen. Er is niets te lezen en "
                     "niets voor te leggen (par. 9, rem 3). De verliesgrens is niet in zicht.",
    },
}

state["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 403 (Cloudflare-botcontrole) — vandaag opnieuw rechtstreeks "
            "gemeten door scripts/idcheck.py: 33 van de 33 competitie-id's leveren geen "
            "bruikbare stand, alle 33 met 'FotmobError: HTTP 403'",
    "sinds": "2026-12-02",
    "dagen_op_rij": 22,
    "gevolg": "geen xG, geen context (poort 7 niet meetbaar), geen uitslagen via Fotmob, geen "
              "fixtures en geen marktvorm (scripts/marketform.py leest Fotmob) en geen "
              "voorbeschouwingsblok (par. 6b-5i, scripts/preview.py); par. 3 Meetstand is daarop "
              "het antwoord",
    "idcheck_afsluitcode": "1 — en de oorzaak is deze bronstoring en GEEN fout id. Alle 33 id's "
                           "falen met dezelfde HTTP 403, ook de twaalf die vandaag stil zijn. "
                           "Een fout id geeft een lege stand bij een werkende bron; dit is een "
                           "werkende id-lijst bij een dichte bron. Zie source-health "
                           "`idcheck_onder_fotmob_401`.",
    "understat": "foutpagina zonder JSON — onveranderd sinds 9 dec",
    "fixtures_deze_run": "DRIE bronnen, en ze zijn het eens. The Odds API /events (0 credits) gaf "
                         "1 duel in het inzetvenster; BetExplorer bevestigde het over alle 17 "
                         "competities (aftraptijd 19:00 plus naamgelijkenis 1,00 — BetExplorer "
                         "schrijft 'Olympiacos Piraeus' waar /events 'Olympiakos Piraeus' "
                         "schrijft); en de ESPN-daglijst van 23 december heeft gre.1 met exact "
                         "dit duel en verder niets uit de runlijst. Geen van de drie bronnen "
                         "heeft een duel dat de andere twee missen.",
    "espn_dekking": "16 van de 17 Run B-competities hebben een ESPN-code; Hungarian NB I heeft er "
                    "geen (espn.COMPETITIES kent geen hun.1). Dat is geen gat vandaag: "
                    "BetExplorer gaf voor Hongarije nul fixturerijen, dus er is daar niets te "
                    "missen. Raad geen code (par. 3, rem 1 van scripts/espn.py).",
    "uitslagen_deze_run": "niets af te wikkelen: nul openstaande picks en nul openstaande "
                          "schaduwrijen. Run A heeft vanochtend de laatste rij van 22 december "
                          "afgewikkeld.",
}

comps = {}
for naam in rl["runlist"]:
    rows = rl["per_comp"].get(naam, [])
    geen_sportkey = rl["errs"].get(naam) == "geen sportkey"
    if not rows:
        bxn = len(((mt and json.load(open("tmp-run/rb_dec23_bx.json")).get(naam)) or {}).get("rows") or [])
        note = ("niets in het inzetvenster [08:00 NL 23 dec, 08:00 NL 24 dec)"
                + (" — geen sportkey bij The Odds API, dus hier is BetExplorer de enige "
                   "fixturebron" if geen_sportkey else "")
                + f"; BetExplorer toont {bxn} komende fixture(s) en geen enkele met een label van "
                  f"vandaag" + (", en de ESPN-daglijst heeft deze competitie niet"
                                if naam != "Hungarian NB I (HUN)" else
                                ", en voor deze competitie bestaat geen ESPN-code"))
        comps[naam] = {"status": "GEEN WEDSTRIJD", "matches": [], "note": note}
        continue
    matches = []
    for r in rows:
        key = f"{naam}|{r['home']} – {r['away']}"
        prec = probs.get(key)
        d = sel["per_duel"].get(key)
        bxrow = mt["koppeling"].get(key)
        dg = pjd.get(f"{r['home']}|{r['away']}")
        pr = pinr.get(f"{r['home']} – {r['away']}")
        m = {"competition": naam, "match": f"{r['home']} – {r['away']}",
             "home": r["home"], "away": r["away"],
             "kickoff_utc": r["kickoff_utc"], "kickoff_nl": r["kickoff_nl"].split(" ")[1],
             "fixture_bron": "The Odds API /events + BetExplorer + ESPN",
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
             "odds_1x2": bxrow["odds"] if bxrow else None,
             "odds_1x2_bron": (f"BetExplorer — marktgemiddelde over {bxrow['books']} boeken, "
                               "bookmaker niet herleidbaar" if bxrow
                               else "niet gevonden bij BetExplorer"),
             "pinnacle_devig_1x2": pr["markt_devig"] if pr else None,
             "pinnacle_bron": pr["bron"] if pr else None,
             "afwijking_vs_pinnacle_pp": pr["verschil_pp"] if pr else None,
             "prijsjacht_signaal": ({"beste_ev": dg["beste_ev"], "beste_selectie": dg["beste_sel"],
                                     "bet": False,
                                     "reden": "onder de lat van 2,0% — Unibet NL staat op alle "
                                              "vijf zijn selecties onder de eerlijke "
                                              "Pinnacle-prijs"}
                                    if dg else None),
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
                           f"+{d['beste']['edge_pp']:.2f} pp, onder de lat van {meetstand.LAT_PP} pp. "
                           f"Prijsjacht gaf op dit duel nul signalen: Unibet NL staat op al zijn "
                           f"vijf selecties onder de eerlijke Pinnacle-prijs.")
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
        matches.append(m)
    n_door = sum(1 for mm in matches if mm.get("all_candidates"))
    comps[naam] = {"status": "GEANALYSEERD", "matches": matches,
                   "note": f"{len(matches)} duel, doorgerekend op schoten-xG ({n_door} van "
                           f"{len(matches)}); 0 meetrijen, 0 prijsjachtbets. Prijsbron: The Odds "
                           f"API bulk (h2h+spreads+totals, regio eu), marktgemiddelde van "
                           f"BetExplorer ernaast voor het kalibratieblok."}
state["competitions"] = comps

state["credits"] = {
    "markten_gekocht": {"h2h": 1, "spreads": 1, "totals": 1, "btts": 0,
                        "double_chance": "uit de ±0.5-lijn van spreads"},
    "uitgegeven": 3,
    "waaraan": "1 bulk-aanroep (h2h+spreads+totals, regio eu) à 3 credits. /events over 12 "
               "sportkeys kostte 0; football-data.co.uk, BetExplorer en de ESPN site-API kosten "
               "niets. Er waren nul openstaande picks en nul gemarkeerde schaduwrijen zonder "
               "slotkoers, dus `closing.py capture` kostte in beide vormen 0.",
    "over": 6232, "plafond": odds_all["cap"], "plafond_bereikt": False,
    "marktbalans": "geslaagd, met de kleinst mogelijke marge omdat er maar één competitie een "
                   "duel had: de Griekse Super League kreeg in dezelfde bulk-aanroep een "
                   "doelpuntenmarkt (totals) én drie uitkomstmarkten (h2h, plus de 0.0- en "
                   "±0.5-lijn uit spreads). Eén van de één. Dat is geen krap plafond — 3 van 345 "
                   "gebruikt — maar een krappe kalender.",
    "niet_gekocht": {"BTTS": "niet opgevraagd — 2 credits per duel, en het modelspoor publiceert "
                             "onder de meetstand niets (par. 1a stap 2)"},
}

state["selectie_5b"] = {
    "kandidaten": sum(v["n_selecties"] for v in sel["per_duel"].values()),
    "boven_drempel": 0, "gepubliceerd": 0,
    "boven_de_meetlat": 0,
    "duels_boven_de_meetlat": 0,
    "gemarkeerd_voor_slotkoers": 0,
    "prijsjachtsignalen": 0,
    "reden": "Nul bets. Het modelspoor publiceert onder de meetstand sowieso niets (par. 3 punt "
             "1) en levert vandaag ook nul meetrijen, want geen van de elf selecties haalt de lat "
             "van 12,0 pp. Prijsjacht — het enige spoor dat sinds 17 dec wél publiceert — gaf "
             "voor de derde ronde op rij nul signalen boven de lat van 2,0%. Dat is een geldige "
             "uitkomst en geen storing.",
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("weggeschreven:", STATE)
for naam, c in comps.items():
    print(f"  {c['status']:22s} {naam:32s} {len(c['matches'])} duel(s)")
