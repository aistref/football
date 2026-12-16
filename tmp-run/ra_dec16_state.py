"""Stage 6 — het voortgangsbestand van Run A, 16 dec 2026 (MEETSTAND, tiende dag; eerste dag met
de zes bekers op de runlijst, `cups.EARLY_START`).

Twee keuzes ongewijzigd overgenomen van 7 t/m 13 dec:
1. GEEN `near_miss`-blokken voor de kandidaten die de meetlat niet halen — die zouden een
   populatie van EEN methode (schoten-xG) in dezelfde reeks duwen als de kandidaten van twee
   methodes op Fotmob-xG (par. 5b `lijstlengte`, par. 1e `underdog_ruw`). Ze staan wel volledig in
   `all_candidates`, en `report.py` rendert daaruit de rangschikking en "Net niet".
2. De schoten-xG-kans gaat in het kalibratieblok als `p_xg_schoten` en niet als `p_xg`.
"""
import json
from datetime import date
from scripts import calibration, cups, meetstand, prijsjacht, ranking

DAY = date(2026, 12, 16)
STATE = f"data/run-state/{DAY}-run-a.json"

rl = json.load(open("tmp-run/ra_dec16_runlist.json"))
probs = json.load(open("tmp-run/ra_dec16_probs.json"))
sel = json.load(open("tmp-run/ra_dec16_select.json"))
mt = json.load(open("tmp-run/ra_dec16_match.json"))
odds_all = json.load(open("tmp-run/ra_dec16_odds.json"))
pj = json.load(open("tmp-run/ra_dec16_prijsjacht.json"))
pin = {r["match"]: r for r in json.load(open("tmp-run/ra_dec16_pinnacle.json"))} \
    if isinstance(json.load(open("tmp-run/ra_dec16_pinnacle.json")), list) else {}
TIER = sel["tier"]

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
    "opmerking": "MAX_SHORTLIST en de twee drempels staan hier voor de volledigheid; de "
                 "meetstand publiceert niets en selecteert op meetstand_LAT_PP.",
}

alle_kand = [(c, v) for v in sel["per_duel"].values() for c in v["alle"]]
beste_overall, beste_duel = (max(alle_kand, key=lambda t: t[0]["edge_pp"]) if alle_kand else (None, None))

state["meetstand"] = {
    "actief": True, "sinds": str(meetstand.MEETSTAND_SINDS), "dag_nummer": 10,
    "besluit": "gebruiker, 6 dec 2026 (par. 3 'Meetstand')",
    "methode_selecteert": "schoten-xG op football-data.co.uk (meetstand.xg_proxy_probs, uitweg c)",
    "methode_gelogd": "splitsmethode (meetstand.split_probs, uitweg b) — telt niet mee voor de selectie",
    "lat_pp": meetstand.LAT_PP,
    "in_picks_jsonl": 0,
    "schaduwrijen_geschreven": 0,
    "hoogste_edge_pp": beste_overall["edge_pp"] if beste_overall else None,
    "hoogste_edge_selectie": (f"{beste_duel['match']} · {beste_overall['market_base']} "
                              f"{beste_overall['selection']} @{beste_overall['odds']:.4f} "
                              f"({beste_overall['book']}) · +{beste_overall['edge_pp']:.2f} pp"
                              if beste_overall else None),
    "gemarkeerd_voor_slotkoers": 0,
    "rijen": [],
    "waarom": (f"{sum(v['n_selecties'] for v in sel['per_duel'].values())} selecties in de "
               f"koersband over {len(sel['per_duel'])} doorgerekende duels, en GEEN ENKELE boven de "
               f"lat van {meetstand.LAT_PP} pp. De hoogste staat op "
               f"+{beste_overall['edge_pp']:.2f} pp. Er gaat vandaag dus niets naar het "
               f"schaduwlogboek en er is niets te markeren voor een slotkoers. Nul is onder de "
               f"meetstand een geldige uitkomst: op 7 en 9 dec gebeurde hetzelfde."
               if beste_overall else "geen kandidaten"),
    "poort_5": ("niet meetbaar (meetstand) — één methode, dus geen bevestiging door een tweede. "
                "Ter informatie: de splitsmethode wijst bij de vier doorgerekende duels drie keer "
                "dezelfde kant op als de schoten-xG-methode (Liverpool, Napoli, Crystal Palace op "
                "de totalenkant) en bij Castellón – Albacete de andere kant op de thuiswinst "
                "(0,918 tegen 0,591): dat is een splitsmethode die op een bekerduel tussen twee "
                "Segunda-ploegen op tien thuisduels is gefit en daarmee een extreme kans geeft."),
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 403 TURNSTILE_SILENT, dus geen contextblok",
    "poorten_6_8_9": "niet toegepast: de backtest van 6 dec waartegen deze reeks wordt gelegd "
                     "selecteerde op dezelfde vier regels zonder die remmen.",
}

state["prijsjacht"] = {
    "actief": True, "sinds": "2026-12-16", "dag_nummer": 1,
    "besluit": "gebruiker, 16 dec 2026 (par. 3 Meetstand, regel 10-13)",
    "echte_bets_vanaf": "2026-17-dec — regel 14 t/m 18 binden vanaf 17 dec 2026 en dus NIET vandaag",
    "boek": "unibet_nl (de enige Nederlandse bookmaker van de gebruiker in The Odds API)",
    "min_ev": prijsjacht.MIN_EV,
    "duels_met_prijzen": 11,
    "duels_met_unibet_nl": 9,
    "signalen": 0,
    "beste_ev": -0.0019,
    "beste_ev_selectie": "Rayo Majadahonda – CA Osasuna · Under 2.5 bij Unibet NL · -0,19% onder "
                         "de eerlijke Pinnacle-prijs",
    "waarom": ("Nul signalen, en dat is een meting en geen storing: Pinnacle noteerde alle elf "
               "duels, Unibet NL negen, en de vertaler bootste Pinnacle in alle elf na met een "
               "residu van 0,003 tot 0,008 (grens 0,02). De hoogste EV van de dag is -0,19%; de "
               "lat is +2,0%. Unibet NL stond vandaag dus op geen enkele selectie boven de "
               "eerlijke prijs. Bij twee Copa del Rey-duels (Reus FC Reddis - Real Sociedad en "
               "Arosa - Atlético Madrid) noteerde Unibet NL helemaal geen markt."),
    "per_competitie": pj["per_comp"],
    "knvb_beker": "geen sportkey bij The Odds API, dus geen Pinnacle en geen prijsjacht voor de "
                  "drie duels van vandaag; alleen het BetExplorer-marktgemiddelde.",
}

state["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 403 TURNSTILE_SILENT (Cloudflare-botcontrole) — was 401",
    "sinds": "2026-12-02",
    "dagen_op_rij": 15,
    "gevolg": "geen xG, geen context, geen uitslagen via Fotmob, geen fixtures en geen marktvorm "
              "(scripts/marketform.py leest Fotmob); par. 3 Meetstand is daarop het antwoord",
    "fixtures_deze_run": "The Odds API /events (0 credits) gaf elf duels in het inzetvenster en "
                         "BetExplorer bevestigde die elf; de ESPN site-API vond daarnaast drie "
                         "KNVB Beker-duels die The Odds API niet kán hebben (geen sportkey), en "
                         "BetExplorer bevestigde ook die drie. Alle veertien duels zijn door twee "
                         "bronnen bevestigd.",
    "uitslagen_deze_run": "Opnieuw via de ESPN site-API, net als op 13 dec: 54 duels over 30 "
                          "competitiecodes, alle tien openstaande schaduwrijen van 13 dec "
                          "eenduidig gekoppeld (zwakste koppelscore 0,786) en alle tien op FT. "
                          "Nul credits. Fotmob en football-data.co.uk leverden opnieuw niets voor "
                          "gisteren.",
}

comps = {}
for naam in list(rl["mee"]) + list(rl["buiten"]):
    rows = rl["per_comp"].get(naam, [])
    if naam in rl["buiten"]:
        comps[naam] = {"status": "BUITEN DE RUNLIJST", "matches": [], "note": cups.reason(naam, DAY)}
        continue
    if not rows:
        comps[naam] = {"status": "GEEN WEDSTRIJD", "matches": [],
                       "note": "niets in het inzetvenster [08:00 NL 16 dec, 08:00 NL 17 dec); "
                               "bevestigd door The Odds API /events en BetExplorer"}
        continue
    matches = []
    for r in rows:
        key = f"{naam}|{r['home']} – {r['away']}"
        prec = probs.get(key)
        d = sel["per_duel"].get(key)
        bxrow = mt["koppeling"].get(key)
        m = {"competition": naam, "match": f"{r['home']} – {r['away']}",
             "home": r["home"], "away": r["away"],
             "kickoff_utc": r["kickoff_utc"], "kickoff_nl": r["kickoff_nl"].split(" ")[1],
             "fixture_bron": ("The Odds API /events + BetExplorer" if r.get("event_id")
                              else "ESPN site-API + BetExplorer"),
             "bet": False, "tier": TIER if d else "NONE",
             "meetstand_methode": ("schoten-xG" if (prec and prec.get("xg_proxy")) else "geen schoten"),
             "basis_per_wedstrijd": (prec or {}).get("basis"),
             "basis_uitleg": (prec or {}).get("basis_uitleg"),
             "lambdas": ({"schoten_xg": [prec["xg_proxy"]["lambda_home"], prec["xg_proxy"]["lambda_away"]]}
                         if prec and prec.get("xg_proxy") else {}),
             "p_split_1x2": ([prec["split"]["home"], prec["split"]["draw"], prec["split"]["away"]]
                             if prec and prec.get("split") else None),
             "markets_checked": sel["markets_checked"].get(
                 key, {mk: "geen prijzen bij The Odds API — deze competitie heeft geen sportkey; "
                           "alleen het BetExplorer-marktgemiddelde (1X2)"
                       for mk in ("1X2", "DC", "DNB", "AH", "OU", "BTTS")}),
             "prijsbron": (d or {}).get("prijsbron"),
             "odds_1x2": bxrow["odds"] if bxrow else None,
             "odds_1x2_bron": (f"BetExplorer — marktgemiddelde over {bxrow['books']} boeken, "
                               "bookmaker niet herleidbaar" if bxrow
                               else "niet gevonden bij BetExplorer"),
             "prijsjacht_signaal": None,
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
            m["reason"] = (f"MEETSTAND — niet doorgerekend: {(prec or {}).get('xg_proxy_reden')}. "
                           "Dat is een gat in de meting, geen storing en geen actiepunt "
                           "(par. 3 Meetstand, punt 2).")
        matches.append(m)
    if any(mm.get("all_candidates") for mm in matches):
        prijs = {mm.get("prijsbron") for mm in matches if mm.get("prijsbron")}
        n_door = sum(1 for mm in matches if mm.get("all_candidates"))
        comps[naam] = {"status": "GEANALYSEERD", "matches": matches,
                       "note": f"{len(matches)} duel(s), waarvan {n_door} doorgerekend op "
                               f"schoten-xG; 0 bets (de meetstand publiceert niets), 0 meetrijen "
                               f"(geen enkele selectie boven de lat van {meetstand.LAT_PP} pp) en "
                               f"0 prijsjachtsignalen"
                               + (f". Prijsbron: {', '.join(sorted(prijs))}" if prijs else "")}
    elif naam == "Ekstraklasa (POL)":
        comps[naam] = {"status": "BUITEN DATADEKKING", "matches": matches,
                       "note": "football-data.co.uk geeft voor Polen geen schoten (de Ekstraklasa "
                               "staat niet in de mmz4281-divisies maar in een extra bestand zonder "
                               "schotenkolommen), en Fotmob geeft voor de vijftiende meting op rij "
                               "geen antwoord — dus geen kansinput voor de methode waarop de "
                               "meetstand selecteert. De splitsmethode werkte hier wél en staat in "
                               "`p_split_1x2`, maar die selecteert onder de meetstand niet "
                               "(par. 3 Meetstand punt 2). Prijzen zijn wél ingekocht, want "
                               "prijsjacht werkt op de prijs en niet op een eigen kans; dat gaf "
                               "nul signalen. Een gat in de meting, geen storing."}
    else:
        comps[naam] = {"status": "BUITEN DATADEKKING", "matches": matches,
                       "note": "bekerduels waarbij de twee clubs niet in dezelfde divisie staan, of "
                               "waarbij minstens één club in geen enkele divisie van "
                               "football-data.co.uk voorkomt (amateurs en Primera Federación). "
                               "Par. 4 'In een beker ligt de basis per WEDSTRIJD' laat juist dán "
                               "niets toe: het niveauverschil tussen die twee niveaus is dan de "
                               "vraag en niet de invoer. Dat is precies de uitkomst die "
                               "`run-a.md` voor de vroege bekerrondes voorspelt."}
state["competitions"] = comps
state["credits"] = {
    "markten_gekocht": {"h2h": 1, "spreads": 1, "totals": 1, "btts": 0,
                        "double_chance": "uit de ±0.5-lijn van spreads"},
    "uitgegeven": 150,
    "waaraan": "4 bulk-aanroepen (h2h+spreads+totals) à 3 credits = 12, plus 138 credits in 16 "
               "aanroepen voor de acht slotkoersen van Stage 0 (shadow); /events kostte 0 credits "
               "en football-data.co.uk, BetExplorer en de ESPN site-API kosten niets",
    "over": 6868, "plafond": odds_all["cap"], "plafond_bereikt": False,
    "niet_gekocht": {"KNVB Beker (NED)": "geen sportkey bij The Odds API"},
}
state["selectie_5b"] = {
    "kandidaten": sum(v["n_selecties"] for v in sel["per_duel"].values()),
    "boven_drempel": 0, "gepubliceerd": 0,
    "boven_de_meetlat": 0, "duels_boven_de_meetlat": 0, "gemarkeerd_voor_slotkoers": 0,
    "prijsjachtsignalen": 0,
    "reden": "meetstand: par. 3 verbiedt publiceren, en de echte prijsjachtbets van regel 14 "
             "binden pas vanaf 17 dec 2026. Vandaag haalde bovendien geen enkele selectie de "
             "meetlat van 12,0 pp en gaf prijsjacht nul signalen, dus er is ook niets om in de "
             "schaduw te meten.",
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("weggeschreven:", STATE)
for naam, c in comps.items():
    print(f"  {c['status']:22s} {naam:30s} {len(c['matches'])} duel(s)")
