"""Stage 6 — het voortgangsbestand van Run B, 13 dec 2026 (MEETSTAND, zevende dag).

Twee bewuste keuzes, beide om populaties gescheiden te houden (§1e, §5a, §5b), ongewijzigd
overgenomen van 7 t/m 12 dec:

1. GEEN `near_miss`-blokken voor de kandidaten die de lat NIET halen. `shadow.py collect` zou die
   als schaduwrij onder hun eigen poortnaam wegschrijven, en dan belandt een kandidaat van ÉÉN
   methode (schoten-xG op football-data.co.uk) in dezelfde reeks als de kandidaten van TWEE
   methodes op Fotmob-xG. Ze staan wel volledig in `all_candidates`.
2. De schoten-xG-kans gaat in het kalibratieblok als `p_xg_schoten` en niet als `p_xg`.
"""
import json
from datetime import date
from scripts import calibration, meetstand, ranking

DAY = date(2026, 12, 13)
STATE = f"data/run-state/{DAY}-run-b.json"

rl = json.load(open("tmp-run/rb_dec13_runlist.json"))
probs = json.load(open("tmp-run/rb_dec13_probs.json"))
sel = json.load(open("tmp-run/rb_dec13_select.json"))
mt = json.load(open("tmp-run/rb_dec13_match.json"))
odds_all = json.load(open("tmp-run/rb_dec13_odds.json"))
shadow = json.load(open("tmp-run/rb_dec13_shadow.json"))
poort8 = {r["match"]: r for r in json.load(open("tmp-run/rb_dec13_poort8.json"))}
pinn = {r["match"]: r for r in json.load(open("tmp-run/rb_dec13_pinnacle.json"))}
TIER = sel["tier"]
gemarkeerd = [r for r in shadow if r["meten"]]

state = json.load(open(STATE))
state["parameters"] = {
    "MAX_DEEP_ANALYSES": ranking.max_deep_analyses(DAY),
    "MAX_SHORTLIST": ranking.max_shortlist(DAY),
    "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
    "MIN_ODDS": 1.30, "MAX_ODDS": 6.00, "dagsoort": "zondag",
    "meetstand_LAT_PP": meetstand.LAT_PP,
    "meetstand_MAX_METEN_PER_RUN": meetstand.MAX_METEN_PER_RUN,
    "opmerking": "MAX_SHORTLIST en de twee drempels staan hier voor de volledigheid; de "
                 "meetstand publiceert niets en selecteert op meetstand_LAT_PP.",
}
beste_overall, beste_duel = max(((c, v) for v in sel["per_duel"].values() for c in v["alle"]),
                                key=lambda t: t[0]["edge_pp"])
state["meetstand"] = {
    "actief": True, "sinds": str(meetstand.MEETSTAND_SINDS), "dag_nummer": 7,
    "besluit": "gebruiker, 6 dec 2026 (§3 'Meetstand')",
    "methode_selecteert": "schoten-xG op football-data.co.uk (meetstand.xg_proxy_probs, uitweg c)",
    "methode_gelogd": "splitsmethode (meetstand.split_probs, uitweg b) — telt niet mee voor de selectie",
    "lat_pp": meetstand.LAT_PP,
    "in_picks_jsonl": 0,
    "schaduwrijen_geschreven": len(shadow),
    "hoogste_edge_pp": beste_overall["edge_pp"],
    "hoogste_edge_selectie": f"{beste_duel['match']} · {beste_overall['market_base']} "
                             f"{beste_overall['selection']} @{beste_overall['odds']:.4f} "
                             f"({beste_overall['book']}) · +{beste_overall['edge_pp']:.2f} pp",
    "hoogste_score_selectie": f"{shadow[0]['match']} · {shadow[0]['market']} "
                              f"@{shadow[0]['odds']:.4f} · kans "
                              f"{shadow[0]['my_prob']*100:.1f}% · +{shadow[0]['edge_pp']:.2f} pp",
    "gemarkeerd_voor_slotkoers": len(gemarkeerd),
    "rijen": [{"id": r["id"], "match": r["match"], "market": r["market"], "odds": r["odds"],
               "my_prob": r["my_prob"], "edge_pp": r["edge_pp"],
               "edge_split": r.get("edge_split"), "meten": r["meten"]} for r in shadow],
    "waarom": (f"{sum(v['n_selecties'] for v in sel['per_duel'].values())} selecties in de "
               f"koersband over {len(sel['per_duel'])} doorgerekende duels, waarvan "
               f"{sum(len(v['boven_de_lat']) for v in sel['per_duel'].values())} boven de lat van "
               f"{meetstand.LAT_PP} pp in {len(shadow)} duels. Regel 4 van de meetstand houdt daar "
               f"één rij per duel van over, dus {len(shadow)} meetrijen; alle drie passen binnen "
               f"meetstand.MAX_METEN_PER_RUN (5) en zijn gemarkeerd voor een slotkoers. Run B gaf "
               f"op 7 t/m 12 dec 0, 1, 1 en 7 rijen (10 en 11 dec niet gedraaid); de dagomvang is "
               f"vandaag kleiner dan gisteren (39 duels in het venster tegen 57, 16 door te "
               f"rekenen tegen 39) en de lat is onveranderd."),
    "poort_5": ("niet meetbaar (meetstand) — één methode, dus geen bevestiging door een tweede. "
                "Ter informatie: van de drie meetrijen wijst de splitsmethode er op TWEE dezelfde "
                "kant op (Carrarese +19,57 pp, Osnabrück +5,19 pp) en staat ze er op ÉÉN "
                "tegenover (Mallorca – Burgos CF, Burgos +0,75: −13,64 pp). Poort 5 zou dus één "
                "van de drie rijen hebben tegengehouden, tegen één van zeven gisteren en zeven "
                "van twaalf bij Run A op 12 dec. Noteren en niet handelen (§6d)."),
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft voor de dertiende dag 401, dus geen contextblok",
    "poorten_6_8_9": "niet toegepast: de backtest van 6 dec waartegen deze reeks wordt gelegd "
                     "selecteerde op dezelfde vier regels zonder die remmen.",
    "poort_8_informatief": {
        "zou_blokkeren": sum(1 for v in poort8.values() if v["poort8_open"] is False),
        "van": len(poort8),
        "ondergrens": 0.35,
        "per_rij": list(poort8.values()),
        "let_op": "NIET toegepast (zie poorten_6_8_9). Run A vond vandaag zes van zeven; samen "
                  "zijn dat negen van de tien meetrijen van 13 december op een kant die poort 8 "
                  "zou blokkeren. Tien gevallen op één dag is geen reeks (§6d eist ~30) en er is "
                  "geen parameter aangeraakt.",
    },
}
state["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 401 — vandaag opnieuw gemeten, niet overgenomen",
    "sinds": "2026-12-02",
    "dagen_op_rij": 13,
    "gemeten_hoe": "api_check.py, idcheck.py (33 van 33 id's, beide seizoensnotaties) en "
                   "shadow.py open (daglijsten van 12 en 13 dec)",
    "gevolg": "geen xG, geen context, geen uitslagen via Fotmob, geen fixtures; §3 Meetstand is "
              "daarop het antwoord",
    "fixtures_deze_run": "The Odds API /events (0 credits) gaf 30 duels in acht competities; "
                         "BetExplorer gaf dezelfde 30 én negen duels die /events helemaal niet "
                         "kán hebben, omdat vijf competities van deze runlijst geen sportkey "
                         "hebben (CZE 3, CRO 2, HUN 2, ROU 2; KKD had er geen). Totaal 39 duels "
                         "in het venster. Waar beide bronnen een competitie dekken, zijn ze het "
                         "volledig eens: 39 van de 39 duels zijn aan een BetExplorer-rij "
                         "gekoppeld.",
    "uitslagen_deze_run": "niets af te wikkelen: 0 echte picks op `pending` en de zeven "
                          "meetstandrijen van Run A van vandaag moeten nog aftrappen (8 tot 17 "
                          "uur te gaan). Stage 0 heeft daarom geen uitslagbron nodig gehad.",
}

comps = {}
for naam in rl["runlist"]:
    rows = [r for r in probs.values() if r["competition"] == naam]
    if not rows:
        comps[naam] = {"status": "GEEN WEDSTRIJD", "matches": [],
                       "note": "niets in het inzetvenster [08:00 NL 13 dec, 08:00 NL 14 dec); "
                               "bevestigd door The Odds API /events en BetExplorer"}
        continue
    matches = []
    for r in sorted(rows, key=lambda x: x["kickoff_nl"]):
        key = f"{naam}|{r['home']} – {r['away']}"
        prec = probs[key]
        d = sel["per_duel"].get(key)
        bxrow = mt["koppeling"].get(key)
        srow = next((s for s in shadow if s["match"] == f"{r['home']} – {r['away']}"), None)
        m = {"competition": naam, "match": f"{r['home']} – {r['away']}",
             "home": r["home"], "away": r["away"],
             "kickoff_utc": r["kickoff_utc"], "kickoff_nl": r["kickoff_nl"].split(" ")[1],
             "fixture_bron": ("alleen BetExplorer (geen sportkey bij The Odds API)"
                              if r.get("fixture_source") == "betexplorer"
                              else "The Odds API /events" + (" + BetExplorer" if bxrow else "")),
             "bet": False, "tier": TIER if d else "NONE",
             "meetstand_methode": "schoten-xG" if prec["xg_proxy"] else "geen schoten",
             "lambdas": ({"schoten_xg": [prec["xg_proxy"]["lambda_home"], prec["xg_proxy"]["lambda_away"]]}
                         if prec["xg_proxy"] else {}),
             "p_split_1x2": ([prec["split"]["home"], prec["split"]["draw"], prec["split"]["away"]]
                             if prec["split"] else None),
             "markets_checked": sel["markets_checked"].get(key, {}),
             "prijsbron": (d or {}).get("prijsbron"),
             "odds_1x2": bxrow["odds"] if bxrow else None,
             "odds_1x2_bron": (f"BetExplorer — marktgemiddelde over {bxrow['books']} boeken, "
                               "bookmaker niet herleidbaar" if bxrow
                               else "niet gevonden bij BetExplorer"),
             }
        if prec["competition"] in pinn or f"{r['home']} – {r['away']}" in pinn:
            pr = pinn.get(f"{r['home']} – {r['away']}")
            if pr:
                m["marktoordeel_pinnacle"] = {"odds_1x2": pr["odds_1x2"], "bron": pr["bron"],
                                              "markt_devig": pr["markt_devig"],
                                              "eigen": pr["eigen"], "verschil_pp": pr["verschil_pp"],
                                              "let_op": "alleen om je aan te toetsen (§3 Stage 5); "
                                                        "nooit in my_prob of prob_sources (§2)"}
        if srow:
            m["meetstand_rij"] = {"id": srow["id"], "market": srow["market"], "odds": srow["odds"],
                                  "my_prob": srow["my_prob"], "edge_pp": srow["edge_pp"],
                                  "edge_split": srow.get("edge_split"), "meten": srow["meten"],
                                  "failed_gate": "meetstand",
                                  "poort8_informatief": poort8.get(srow["match"])}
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
            if srow:
                m["reason"] = (f"MEETSTAND — geen bet (de meetstand publiceert niets), maar wel een "
                               f"meetrij: {srow['market']} @{srow['odds']:.4f} op "
                               f"+{srow['edge_pp']:.2f} pp, boven de lat van {meetstand.LAT_PP} pp."
                               + (" Gemarkeerd voor een slotkoers." if srow["meten"] else
                                  " NIET gemarkeerd: buiten de vijf hoogste van deze run "
                                  "(meetstand.MAX_METEN_PER_RUN)."))
            else:
                m["reason"] = (f"MEETSTAND — geen bet en geen meetrij: de sterkste van "
                               f"{d['n_selecties']} selecties is {d['beste']['market_base']} "
                               f"{d['beste']['selection']} @{d['beste']['odds']:.4f} op "
                               f"+{d['beste']['edge_pp']:.2f} pp, onder de lat van {meetstand.LAT_PP} pp.")
            if bxrow and prec["xg_proxy"] and prec["split"]:
                mk = calibration.devig(tuple(bxrow["odds"]))
                m["calibration"] = {
                    "market": [round(x, 5) for x in mk],
                    "p_xg_schoten": [prec["xg_proxy"]["home"], prec["xg_proxy"]["draw"], prec["xg_proxy"]["away"]],
                    "p_split": [prec["split"]["home"], prec["split"]["draw"], prec["split"]["away"]],
                    "bron_markt": "BetExplorer-marktgemiddelde, de-vigd (§6e)",
                    "let_op": "p_xg ONTBREEKT met opzet: Fotmob geeft 401, dus de gewone xG-methode "
                              "is deze run niet gedraaid. p_xg_schoten is de meetstandmethode en een "
                              "andere populatie.",
                }
        else:
            m["reason"] = (f"MEETSTAND — niet doorgerekend: {prec['xg_proxy_reden']}. "
                           "Dat is een gat in de meting, geen storing en geen actiepunt "
                           "(§3 Meetstand, punt 2).")
        matches.append(m)
    n_rij = sum(1 for m in matches if m.get("meetstand_rij"))
    if any(m.get("all_candidates") for m in matches):
        prijs = {m.get("prijsbron") for m in matches if m.get("prijsbron")}
        comps[naam] = {"status": "GEANALYSEERD", "matches": matches,
                       "note": f"{len(matches)} duel(s), meetstand op schoten-xG, 0 bets (de "
                               f"meetstand publiceert niets) en {n_rij} meetrij(en) in het "
                               f"schaduwlogboek"
                               + (f". Prijsbron: {', '.join(sorted(prijs))}" if prijs else "")}
    else:
        heeft_split = any(m.get("p_split_1x2") for m in matches)
        if heeft_split:
            note = ("football-data.co.uk dekt deze competitie wél, maar in een EXTRA bestand "
                    "zonder schotenkolommen — en de schoten zijn de invoer van de methode "
                    "waarop de meetstand selecteert. Prijzen zijn daarom niet ingekocht "
                    "('bekeken met een reden', geen gat). De splitsmethode werkte hier wél en "
                    "staat per duel in `p_split_1x2`, maar die selecteert onder de meetstand "
                    "niet (§3 Meetstand punt 2). Dat is een gat in de meting, geen storing en "
                    "geen actiepunt.")
        else:
            note = ("football-data.co.uk dekt deze competitie helemaal niet (geen divisiecode en "
                    "geen extra bestand), en Fotmob geeft voor de dertiende dag 401 — dus geen "
                    "enkele kansinput. §3 Meetstand punt 2 noemt KKD, CZE, HRV en HUN met naam: "
                    "label `meetstand: geen schoten`, een gat in de meting en geen actiepunt. "
                    "De fixtures komen hier van BetExplorer, de enige bron: er is geen sportkey "
                    "bij The Odds API, dus ook geen prijzen om op te zetten.")
        comps[naam] = {"status": "BUITEN DATADEKKING", "matches": matches, "note": note}
state["competitions"] = comps
state["credits"] = {
    "markten_gekocht": {"h2h": 1, "spreads": 1, "totals": 1, "btts": 0,
                        "double_chance": "uit de ±0.5-lijn van spreads"},
    "uitgegeven": 12,
    "waaraan": "4 bulk-aanroepen (h2h+spreads+totals) à 3 credits = 12. /events kostte 0 credits "
               "voor twaalf competities, en Stage 0 had niets om een slotkoers voor op te halen "
               "(0 echte picks en 0 gemarkeerde schaduwrijen zonder slotkoers).",
    "over": 9005, "plafond": odds_all["cap"], "plafond_bereikt": False,
    "niet_gekocht": odds_all["niet_gekocht"],
}
state["selectie_5b"] = {
    "kandidaten": sum(v["n_selecties"] for v in sel["per_duel"].values()),
    "boven_drempel": 0, "gepubliceerd": 0,
    "boven_de_meetlat": sum(len(v["boven_de_lat"]) for v in sel["per_duel"].values()),
    "duels_boven_de_meetlat": len(shadow),
    "gemarkeerd_voor_slotkoers": len(gemarkeerd),
    "reden": "meetstand: §3 verbiedt publiceren. Wat de meetlat van 12,0 pp haalt gaat als "
             "meetrij naar het schaduwlogboek; alle drie krijgen morgen een slotkoers.",
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("weggeschreven:", STATE)
for naam, c in comps.items():
    print(f"  {c['status']:22s} {naam:30s} {len(c['matches'])} duel(s)")
