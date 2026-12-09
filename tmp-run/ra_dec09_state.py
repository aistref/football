"""Stage 6 — het voortgangsbestand van Run A, 9 dec 2026 (MEETSTAND).

Twee bewuste keuzes, beide om populaties gescheiden te houden (§1e, §5a, §5b), ongewijzigd
overgenomen van 7 dec:

1. GEEN `near_miss`-blokken voor de kandidaten die de lat NIET halen. `shadow.py collect` zou die
   als schaduwrij onder hun eigen poortnaam wegschrijven, en dan belandt een kandidaat van EEN
   methode (schoten-xG op football-data.co.uk) in dezelfde reeks als de kandidaten van TWEE
   methodes op Fotmob-xG. Dat is de vermenging die §5b bij `lijstlengte` en §1e bij
   `underdog_ruw` verbieden. Bijkomend: Fotmob geeft 401, dus zo'n rij zou niet afgewikkeld
   kunnen worden en als `te lang open` bij Run D terugkomen. Ze staan wel volledig in
   `all_candidates`.
   Wat de lat WEL haalt gaat via `meetstand.shadow_row` met `failed_gate = "meetstand"` naar
   `data/shadow.jsonl` — een eigen reeks, en vandaag voor het eerst niet leeg.
2. De schoten-xG-kans gaat in het kalibratieblok als `p_xg_schoten` en niet als `p_xg`.
"""
import json
from datetime import date
from scripts import calibration, cups, meetstand, ranking, teamnames

DAY = date(2026, 12, 9)
STATE = f"data/run-state/{DAY}-run-a.json"

rl = json.load(open("tmp-run/ra_dec09_runlist.json"))
probs = json.load(open("tmp-run/ra_dec09_probs.json"))
sel = json.load(open("tmp-run/ra_dec09_select.json"))
mt = json.load(open("tmp-run/ra_dec09_match.json"))
odds_all = json.load(open("tmp-run/ra_dec09_odds.json"))
shadow = json.load(open("tmp-run/ra_dec09_shadow.json"))
TIER = sel["tier"]
gemarkeerd = {r["match"] for r in shadow if r["meten"]}

state = json.load(open(STATE))
state["parameters"] = {
    "MAX_DEEP_ANALYSES": ranking.max_deep_analyses(DAY),
    "MAX_SHORTLIST": ranking.max_shortlist(DAY),
    "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
    "MIN_ODDS": 1.30, "MAX_ODDS": 6.00, "dagsoort": "woensdag",
    "meetstand_LAT_PP": meetstand.LAT_PP,
    "meetstand_MAX_METEN_PER_RUN": meetstand.MAX_METEN_PER_RUN,
    "opmerking": "MAX_SHORTLIST en de twee drempels staan hier voor de volledigheid; de "
                 "meetstand publiceert niets en selecteert op meetstand_LAT_PP.",
}
state["meetstand"] = {
    "actief": True, "sinds": str(meetstand.MEETSTAND_SINDS),
    "besluit": "gebruiker, 6 dec 2026 (§3 'Meetstand')",
    "methode_selecteert": "schoten-xG op football-data.co.uk (meetstand.xg_proxy_probs, uitweg c)",
    "methode_gelogd": "splitsmethode (meetstand.split_probs, uitweg b) — telt niet mee voor de selectie",
    "lat_pp": meetstand.LAT_PP,
    "in_picks_jsonl": 0,
    "schaduwrijen_geschreven": len(shadow),
    "hoogste_edge_pp": 9.15,
    "hoogste_edge_selectie": "Derby County – Bristol City · 1X2 Bristol City wint @2,7444 (Betfair, "
                             "2,80 bruto) · kans 45,6% · +9,15 pp",
    "hoogste_score_selectie": "Derby County – Bristol City · Draw No Bet Bristol City @1,96 "
                              "(Pinnacle) · kans 58,9% · +7,90 pp · score 2,328",
    "gemarkeerd_voor_slotkoers": len(gemarkeerd),
    "rijen": [{"id": r["id"], "match": r["match"], "market": r["market"], "odds": r["odds"],
               "my_prob": r["my_prob"], "edge_pp": r["edge_pp"],
               "edge_split": r.get("edge_split"), "meten": r["meten"]} for r in shadow],
    "waarom": ("56 selecties in de koersband over 5 duels, en GEEN ENKELE boven de lat van "
               "12,0 pp. De sterkste is 1X2 Bristol City @2,7444 (Betfair) op +9,15 pp — 2,85 pp "
               "te weinig. De meetreeks groeit vandaag dus niet; dat is een geldige uitkomst en "
               "geen storing (de lat is met opzet vier punten boven de gewone drempel van §0, "
               "omdat er maar één methode draait)."),
    "poort_5": "niet meetbaar (meetstand) — één methode, dus geen bevestiging door een tweede. "
               "Ter informatie: op de vier Championship-duels geeft de splitsmethode edges van "
               "+18 tot +25 pp waar de schoten-xG-methode op +3 tot +9 pp uitkomt, dus drie keer "
               "zo groot. Op het La Liga-duel vallen de twee vrijwel samen (+8,61 tegen "
               "+8,30 pp). Zou de splitsmethode selecteren, dan had deze dag vier meetrijen "
               "gegeven in plaats van nul — en de backtest van 6 dec zegt juist dat die methode "
               "geen informatie draagt.",
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 401, dus geen contextblok",
    "poorten_6_8_9": "niet toegepast: de backtest van 6 dec waartegen deze reeks wordt gelegd "
                     "selecteerde op dezelfde vier regels zonder die remmen.",
}
state["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 401 — vandaag opnieuw gemeten, niet overgenomen",
    "sinds": "2026-12-02",
    "dagen_op_rij": 8,
    "gemeten": {"api/data/matches?date=20261209": "HTTP 401",
                "api/data/leagues?id=47&season=2026/2027": "HTTP 401"},
    "understat": "HTTP 200 maar exact dezelfde 26.719-byte foutpagina (errors.css, geen "
                 "`teamsData`) op de competitiepagina én op de voorpagina — vandaag opnieuw "
                 "gemeten, identiek aan 8 dec. Tweede dag op rij met dezelfde byteomvang, dus "
                 "ook geen onderhoud dat vordert.",
    "gevolg": "geen xG, geen context, geen uitslagen, geen fixtures; §3 Meetstand is daarop het antwoord",
    "fixtures_deze_run": "The Odds API /events (0 credits) gaf 13 duels; BetExplorer voegde er "
                        "één toe die /events helemaal niet heeft (Rayo Vallecano – Athletic "
                        "Bilbao, uitgestelde 8e speelronde van La Liga, 20:00 NL). Samen 14, en "
                        "alle 14 staan in beide bronnen.",
    "uitslagen_deze_run": "WEL nodig en op een derde bron gevonden: twee meetstandrijen van 8 dec "
                         "stonden open en football-data.co.uk staat nog op 6 dec, dus de "
                         "eindstanden komen van de resultatenpagina van BetExplorer "
                         "(QPR 0–1 Wolves, Ascoli 3–3 Juve Stabia). Dat is de eerste keer onder "
                         "de meetstand dat geen van de twee gewone uitslagbronnen leverde.",
}

comps = {}
for naam in list(rl["mee"]) + list(rl["buiten"]):
    rows = rl["per_comp"].get(naam, [])
    if naam in rl["buiten"]:
        comps[naam] = {"status": "BUITEN DE RUNLIJST", "matches": [], "note": cups.reason(naam, DAY)}
        continue
    if not rows:
        comps[naam] = {"status": "GEEN WEDSTRIJD", "matches": [],
                       "note": "niets in het inzetvenster [08:00 NL 9 dec, 08:00 NL 10 dec); "
                               "bevestigd door The Odds API /events en BetExplorer"}
        continue
    matches = []
    for r in rows:
        key = f"{naam}|{r['home']} – {r['away']}"
        prec = probs[key]
        d = sel["per_duel"].get(key)
        bxrow = mt["koppeling"].get(key)
        srow = next((s for s in shadow if s["match"] == f"{r['home']} – {r['away']}"), None)
        m = {"competition": naam, "match": f"{r['home']} – {r['away']}",
             "home": r["home"], "away": r["away"],
             "kickoff_utc": r["kickoff_utc"], "kickoff_nl": r["kickoff_nl"].split(" ")[1],
             "fixture_bron": "The Odds API /events" + (" + BetExplorer" if bxrow else ""),
             "bet": False, "tier": TIER if d else "NONE",
             "meetstand_methode": "schoten-xG" if prec["xg_proxy"] else "geen schoten",
             "lambdas": ({"schoten_xg": [prec["xg_proxy"]["lambda_home"], prec["xg_proxy"]["lambda_away"]]}
                         if prec["xg_proxy"] else {}),
             "p_split_1x2": ([prec["split"]["home"], prec["split"]["draw"], prec["split"]["away"]]
                             if prec["split"] else None),
             "markets_checked": sel["markets_checked"].get(key, {}),
             "prijsbron": (d or {}).get("prijsbron"),
             "odds_1x2": bxrow["odds"] if bxrow else None,
             "odds_1x2_bron": ("BetExplorer — marktgemiddelde over "
                               f"{bxrow['books']} boeken, bookmaker niet herleidbaar"
                               if bxrow else "niet gevonden bij BetExplorer"),
             }
        if srow:
            m["meetstand_rij"] = {"id": srow["id"], "market": srow["market"], "odds": srow["odds"],
                                  "my_prob": srow["my_prob"], "edge_pp": srow["edge_pp"],
                                  "edge_split": srow.get("edge_split"), "meten": srow["meten"],
                                  "failed_gate": "meetstand"}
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
                               f"+{srow['edge_pp']:.2f} pp, boven de lat van {meetstand.LAT_PP} pp. "
                               f"Gemarkeerd voor een slotkoers.")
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
    if any(m.get("all_candidates") for m in matches):
        n = len(matches)
        prijs = {m.get("prijsbron") for m in matches if m.get("prijsbron")}
        comps[naam] = {"status": "GEANALYSEERD", "matches": matches,
                       "note": f"{n} duel(s), meetstand op schoten-xG, 0 bets (de meetstand "
                               f"publiceert niets) en {len(shadow)} meetrij in het schaduwlogboek: "
                               f"geen enkele selectie haalde de lat van {meetstand.LAT_PP} pp"
                               + (f". Prijsbron: {', '.join(sorted(prijs))}" if prijs else "")}
    else:
        comps[naam] = {"status": "BUITEN DATADEKKING", "matches": matches,
                       "note": "football-data.co.uk dekt deze competitie niet (het is een "
                               "kruis-grenstoernooi en staat in geen enkel landenbestand), en "
                               "Fotmob geeft voor de achtste dag 401 — dus geen kansinput voor de "
                               "meetstandmethode en geen `interleague`-omrekening. Prijzen zijn "
                               "daarom niet ingekocht. Tweede Europese speelronde op rij die "
                               "volledig buiten de meting valt."}
state["competitions"] = comps
state["credits"] = {
    "markten_gekocht": {"h2h": 1, "spreads": 1, "totals": 1, "btts": 0,
                        "double_chance": "uit de ±0.5-lijn van spreads"},
    "uitgegeven": 45, "waaraan": "1 bulk-aanroep (h2h+spreads+totals) à 3 credits voor de "
                                 "Championship, plus 42 credits voor de twee slotkoersen van "
                                 "Stage 0 (shadow); /events kostte 0 credits",
    "over": 9276, "plafond": odds_all["cap"], "plafond_bereikt": False,
    "niet_gekocht": odds_all["niet_gekocht"],
}
state["selectie_5b"] = {
    "kandidaten": sum(v["n_selecties"] for v in sel["per_duel"].values()),
    "boven_drempel": 0, "gepubliceerd": 0,
    "boven_de_meetlat": sum(len(v["boven_de_lat"]) for v in sel["per_duel"].values()),
    "reden": "meetstand: §3 verbiedt publiceren. En vandaag haalt ook geen enkele selectie de "
             "meetlat van 12,0 pp, dus er gaat ook geen meetrij naar het schaduwlogboek.",
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("weggeschreven:", STATE)
for naam, c in comps.items():
    print(f"  {c['status']:22s} {naam:30s} {len(c['matches'])} duel(s)")
