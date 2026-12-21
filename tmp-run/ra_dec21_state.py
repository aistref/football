"""Stage 6 — het voortgangsbestand van Run A, 21 dec 2026 (MEETSTAND dag 15; prijsjacht dag 6,
vijfde dag met echte bets, en de eerste daarvan op NUL bets).

Twee keuzes ongewijzigd overgenomen van 7 t/m 20 dec:
1. GEEN `near_miss`-blokken voor de kandidaten die de meetlat niet halen — die zouden een
   populatie van EEN methode (schoten-xG) in dezelfde reeks duwen als de kandidaten van twee
   methodes op Fotmob-xG (par. 5b `lijstlengte`, par. 1e `underdog_ruw`). Ze staan wel volledig in
   `all_candidates`, en `report.py` rendert daaruit de rangschikking en "Net niet".
2. De schoten-xG-kans gaat in het kalibratieblok als `p_xg_schoten` en niet als `p_xg`.
"""
import json
from datetime import date
from scripts import calibration, cups, meetstand, prijsjacht, ranking

DAY = date(2026, 12, 21)
STATE = f"data/run-state/{DAY}-run-a.json"

rl = json.load(open("tmp-run/ra_dec21_runlist.json"))
probs = json.load(open("tmp-run/ra_dec21_probs.json"))
sel = json.load(open("tmp-run/ra_dec21_select.json"))
mt = json.load(open("tmp-run/ra_dec21_match.json"))
odds_all = json.load(open("tmp-run/ra_dec21_odds.json"))
pj = json.load(open("tmp-run/ra_dec21_prijsjacht.json"))
pjd = {f"{r['home']}|{r['away']}": r for r in json.load(open("tmp-run/ra_dec21_prijsjacht_diag.json"))}
bets = json.load(open("tmp-run/ra_dec21_bets.json"))
meetrijen = json.load(open("tmp-run/ra_dec21_shadow.json"))
pinr = {r["match"]: r for r in json.load(open("tmp-run/ra_dec21_pinnacle.json"))}
TIER = sel["tier"]

state = json.load(open(STATE))
state["parameters"] = {
    "MAX_DEEP_ANALYSES": ranking.max_deep_analyses(DAY),
    "MAX_SHORTLIST": ranking.max_shortlist(DAY),
    "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
    "MIN_ODDS": 1.30, "MAX_ODDS": 6.00, "dagsoort": "maandag",
    "meetstand_LAT_PP": meetstand.LAT_PP,
    "meetstand_MAX_METEN_PER_RUN": meetstand.MAX_METEN_PER_RUN,
    "prijsjacht_MIN_EV": prijsjacht.MIN_EV,
    "prijsjacht_MAX_METEN_PER_RUN": prijsjacht.MAX_METEN_PER_RUN,
    "prijsjacht_BETS_PER_RUN": prijsjacht.BETS_PER_RUN,
    "prijsjacht_MAX_UUR": prijsjacht.MAX_UUR,
    "opmerking": "MAX_SHORTLIST (2 op maandag) en de twee drempels horen bij het modelspoor en "
                 "binden vandaag niet: het modelspoor publiceert onder de meetstand niets en "
                 "selecteert op meetstand_LAT_PP. Er zijn geen gepubliceerde bets, want "
                 "prijsjacht gaf nul signalen boven MIN_EV; prijsjacht_BETS_PER_RUN (3) bindt "
                 "daarmee niet. MAX_DEEP_ANALYSES (40 op maandag) bindt evenmin: vijf duels in "
                 "het venster, alle vijf doorgerekend.",
}

alle_kand = [(c, v) for v in sel["per_duel"].values() for c in v["alle"]]
beste_overall, beste_duel = (max(alle_kand, key=lambda t: t[0]["edge_pp"]) if alle_kand else (None, None))
boven = [(c, v) for c, v in alle_kand if c["edge_pp"] >= meetstand.LAT_PP]

state["meetstand"] = {
    "actief": True, "sinds": "2026-12-07", "dag_nummer": 15,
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
    "waarom": (f"Derde volledige dag op rij: {len(sel['per_duel'])} van de "
               f"{sum(len(v) for v in rl['per_comp'].values())} duels in het inzetvenster kregen "
               f"een schoten-xG-kans en alle {len(sel['per_duel'])} ook een splitskans. "
               f"{len(boven)} van de {sum(v['n_selecties'] for v in sel['per_duel'].values())} "
               f"selecties in de koersband staan boven de lat van {meetstand.LAT_PP} pp, verdeeld "
               f"over {len(meetrijen)} duels; van elk duel gaat de sterkste selection_score als "
               f"meetrij mee en beide zijn gemarkeerd voor een slotkoers "
               f"(MAX_METEN_PER_RUN = {meetstand.MAX_METEN_PER_RUN} bindt niet)."),
    "poort_5": ("niet meetbaar (meetstand) — één methode, dus geen bevestiging door een tweede. "
                "Ter informatie, en dit is vandaag de scherpste waarneming van de run: de "
                "splitsmethode spreekt BEIDE meetrijen tegen, en ruim. Rio Ave – Benfica staat op "
                "+15,17 pp op de schotenmethode tegen -41,06 pp op de splits, Trabzonspor – "
                "Kocaelispor op +14,45 tegen -11,64. Onder het gewone regime had poort 5 dus alle "
                "twee de rijen geblokkeerd met reden 'data conflicterend', en was deze run ook op "
                "het modelspoor op nul uitgekomen."),
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 403, dus geen contextblok",
    "poorten_6_8_9": "niet toegepast: de backtest van 6 dec waartegen deze reeks wordt gelegd "
                     "selecteerde op dezelfde vier regels zonder die remmen.",
}

sig = pj["beste"][0] if pj["beste"] else None
state["prijsjacht"] = {
    "actief": True, "sinds": "2026-12-16", "dag_nummer": 6,
    "besluit": "gebruiker, 16 dec 2026 (par. 3 Meetstand, regel 10-18)",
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
    "beste_ev_selectie": None if sig else (
        "geen enkel signaal boven de lat; de hoogste EV van de dag is Chelsea – Aston Villa, "
        "1X2 2 (Aston Villa wint) @ 3,45 bij Unibet NL, en die staat 0,37% ONDER de eerlijke "
        "Pinnacle-prijs"),
    "ev_per_duel": [{"match": f"{r['home']} – {r['away']}", "competition": r["comp"],
                     "beste_ev": r["beste_ev"], "beste_selectie": r["beste_sel"],
                     "unibet_markten": r["unibet_markten"], "boeken": r["boeken"]}
                    for r in sorted(pjd.values(), key=lambda r: -(r["beste_ev"] or -9))],
    "waarom": ("NUL signalen op vijf duels, en dat is de eerste nulronde van prijsjacht sinds het "
               "spoor op 16 december begon (1, 1, 4, 6 en nu 0). Het ligt niet aan een gat in de "
               "vergelijking: Pinnacle noteert alle vijf de duels en Unibet NL ook, dus de "
               "vertaler was nergens nodig en elke selectie is tegen een echte eerlijke prijs "
               "gelegd. Unibet NL staat vandaag op alle vijf de duels ONDER eerlijk; de hoogste "
               "EV is -0,37% (Chelsea – Aston Villa, Aston Villa wint @ 3,45) en de laagste "
               "-6,72%. Op een maandag met vijf duels is dat niet opmerkelijk — het aantal "
               "kansen is klein en Unibet prijst een rustige dag scherper mee."),
    "per_competitie": pj["per_comp"],
    "stop_en_doorgaregel": {
        "afgewikkelde_prijsjachtpicks_met_slotkoers": 11,
        "van_de_30_die_de_regel_vraagt": 30,
        "gem_clv_pinnacle": 0.079,
        "lopende_stand_eenheden": None, "lopende_stand_euro": None,
        "verliesgrens_eenheden": -50,
        "opmerking": "11 van de 30 afgewikkelde picks met slotkoers; er is niets te lezen en "
                     "niets voor te leggen (par. 9, rem 3). De verliesgrens is niet in zicht.",
    },
}

state["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 403 (Cloudflare-botcontrole) — vandaag opnieuw rechtstreeks "
            "gemeten: 'FotmobError: HTTP 403 op https://www.fotmob.com/api/data/matches"
            "?date=20261220'",
    "sinds": "2026-12-02",
    "dagen_op_rij": 20,
    "gevolg": "geen xG, geen context (poort 7 niet meetbaar), geen uitslagen via Fotmob, geen "
              "fixtures en geen marktvorm (scripts/marketform.py leest Fotmob) en geen "
              "voorbeschouwingsblok (par. 6b-5i, scripts/preview.py); par. 3 Meetstand is daarop "
              "het antwoord",
    "understat": "UnderstatError: geen JSON terug van getLeagueData/EPL/2026 (26.719 bytes "
                 "foutpagina) — onveranderd sinds 9 dec",
    "fixtures_deze_run": "The Odds API /events (0 credits) gaf 5 duels in het inzetvenster en "
                         "BetExplorer bevestigde alle 5: 3 exact op teamnames.norm, 1 op "
                         "afkorting en 1 op aftraptijd plus naamgelijkenis. Geen van beide "
                         "bronnen heeft een duel dat de ander mist.",
    "uitslagen_deze_run": "ESPN site-API via settling.DayIndex (Fotmob 403). Alle drie de picks "
                          "en alle negen de schaduwrijen van 20 dec gekoppeld en afgewikkeld.",
    "tweede_uitslagbron_ontbreekt": "football-data.co.uk loopt tot en met 13/14 dec — vandaag "
                                    "nagemeten op alle negen competities van 20 december, met nul "
                                    "duels van die dag — en BetExplorer's fixturepagina toont "
                                    "alleen komende duels. Er was deze run daarom voor de TWEEDE "
                                    "dag op rij GEEN onafhankelijke tweede bron voor de "
                                    "eindstanden; sinds 18 dec is ESPN zelf de primaire bron in "
                                    "settling.DayIndex.",
    "verify_bug_gerepareerd": "De controlestap van 20 dec vergeleek `m.date` (de RUWE "
                              "football-data-tekst DD/MM/YYYY) met een `date`-object en kon "
                              "daardoor nooit een duel vinden, ook niet als de bron het wel had. "
                              "tmp-run/ra_dec21_verify.py parset de datum eerst; de uitkomst "
                              "verandert vandaag niet (de bron loopt echt achter), maar de "
                              "controle doet nu wat hij beweert.",
}

comps = {}
for naam in list(rl["mee"]) + list(rl["buiten"]):
    rows = rl["per_comp"].get(naam, [])
    if naam in rl["buiten"]:
        comps[naam] = {"status": "BUITEN DE RUNLIJST", "matches": [], "note": cups.reason(naam, DAY)}
        continue
    if not rows:
        comps[naam] = {"status": "GEEN WEDSTRIJD", "matches": [],
                       "note": "niets in het inzetvenster [08:00 NL 21 dec, 08:00 NL 22 dec); "
                               "bevestigd door The Odds API /events en BetExplorer"}
        continue
    matches = []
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
             "fixture_bron": "The Odds API /events + BetExplorer",
             "bet": bool(pick), "pick_id": pick["id"] if pick else None,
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
                                     "reden": "onder de lat van 2,0% — Unibet NL staat hier onder "
                                              "de eerlijke Pinnacle-prijs"}
                                    if dg else None),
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
    n_bet = sum(1 for mm in matches if mm["bet"])
    n_meet = sum(1 for mm in matches if mm.get("meetrij"))
    comps[naam] = {"status": "GEANALYSEERD", "matches": matches,
                   "note": f"{len(matches)} duel(s), alle {n_door} doorgerekend op schoten-xG; "
                           f"{n_meet} meetrij(en), {n_bet} prijsjachtbet(s). "
                           f"Prijsbron: The Odds API bulk (h2h+spreads+totals, regio eu), "
                           f"marktgemiddelde van BetExplorer ernaast voor het kalibratieblok."}
state["competitions"] = comps

state["credits"] = {
    "markten_gekocht": {"h2h": 1, "spreads": 1, "totals": 1, "btts": 0,
                        "double_chance": "uit de ±0.5-lijn van spreads"},
    "uitgegeven": 131,
    "waaraan": "4 bulk-aanroepen (h2h+spreads+totals, regio eu) à 3 credits = 12, plus 33 credits "
               "voor de drie slotkoersen van de picks en 86 voor de zes van de schaduwrijen "
               "(Stage 0). /events over 21 sportkeys kostte 0; football-data.co.uk, BetExplorer "
               "en de ESPN site-API kosten niets.",
    "over": 6312, "plafond": odds_all["cap"], "plafond_bereikt": False,
    "marktbalans": "geslaagd met marge: alle vier de competities met duels kregen in dezelfde "
                   "bulk-aanroep een doelpuntenmarkt (totals) én drie uitkomstmarkten (h2h, "
                   "spreads met de 0.0- en ±0.5-lijn). Vier van de vier.",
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
    "reden": "Nul bets. Het modelspoor publiceert onder de meetstand sowieso niets (par. 3 punt "
             "1) en levert vandaag twee meetrijen; prijsjacht — het enige spoor dat sinds 17 dec "
             "wél publiceert — gaf nul signalen boven de lat van 2,0%, dus er is niets om te "
             "publiceren. Dat is een geldige uitkomst en geen storing.",
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("weggeschreven:", STATE)
for naam, c in comps.items():
    print(f"  {c['status']:22s} {naam:30s} {len(c['matches'])} duel(s)")
