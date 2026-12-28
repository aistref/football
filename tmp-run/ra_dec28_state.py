"""Stage 6 — het voortgangsbestand van Run A, 28 dec 2026 (MEETSTAND dag 22; prijsjacht dag 13).

Twee keuzes ongewijzigd overgenomen van 7 t/m 27 dec:
1. GEEN `near_miss`-blokken voor de kandidaten die de meetlat niet halen — die zouden een
   populatie van EEN methode (schoten-xG) in dezelfde reeks duwen als de kandidaten van twee
   methodes op Fotmob-xG (par. 5b `lijstlengte`, par. 1e `underdog_ruw`). Ze staan wel volledig in
   `all_candidates`, en `report.py` rendert daaruit de rangschikking en "Net niet".
2. De schoten-xG-kans gaat in het kalibratieblok als `p_xg_schoten` en niet als `p_xg`.
"""
import json
from datetime import date
from scripts import calibration, cups, meetstand, prijsjacht, ranking

DAY = date(2026, 12, 28)
STATE = f"data/run-state/{DAY}-run-a.json"

rl = json.load(open("tmp-run/ra_dec28_runlist.json"))
probs = json.load(open("tmp-run/ra_dec28_probs.json"))
sel = json.load(open("tmp-run/ra_dec28_select.json"))
mt = json.load(open("tmp-run/ra_dec28_match.json"))
pj = json.load(open("tmp-run/ra_dec28_prijsjacht.json"))
pjd = {f"{r['home']}|{r['away']}": r for r in json.load(open("tmp-run/ra_dec28_prijsjacht_diag.json"))}
meetrijen = json.load(open("tmp-run/ra_dec28_shadow.json"))
pinr = {r["match"]: r for r in json.load(open("tmp-run/ra_dec28_pinnacle.json"))}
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

# De duels die op de daglijsten stonden maar buiten het inzetvenster vielen: niet weglaten, want
# een lezer moet kunnen zien dat de Engelse rondes bestaan en bij de run van 29 dec horen.
BUITEN_VENSTER = {
    "Premier League (ENG)": "3 duels op 29 dec (20:30 en 21:15 NL)",
    "Championship (ENG)": "12 duels op 29 dec (19:00 t/m 21:15 NL)",
}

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
                 "selecteert op meetstand_LAT_PP. prijsjacht_BETS_PER_RUN (3) bindt evenmin: er "
                 "is nul signaal. MAX_DEEP_ANALYSES (40 op maandag) bindt niet: 3 duels in het "
                 "venster en alle 3 doorgerekend.",
}

alle_kand = [(c, v) for v in sel["per_duel"].values() for c in v["alle"]]
beste_overall, beste_duel = (max(alle_kand, key=lambda t: t[0]["edge_pp"]) if alle_kand else (None, None))
boven = [(c, v) for c, v in alle_kand if c["edge_pp"] >= meetstand.LAT_PP]

top_pin = [r["match"] for r in sorted((x for x in pinr.values() if x["verschil_pp"] is not None),
                                      key=lambda x: -x["verschil_pp"])]

mr = meetrijen[0] if meetrijen else None
state["meetstand"] = {
    "actief": True, "sinds": "2026-12-07", "dag_nummer": 22,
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
    "waarom": (f"Drie duels in het inzetvenster, alle drie met een schoten-xG-kans én een "
               f"splitskans. {sum(v['n_selecties'] for v in sel['per_duel'].values())} selecties "
               f"in de koersband, en EEN daarvan haalt de lat van {meetstand.LAT_PP} pp: "
               f"{mr['market']} @{mr['odds']:.4f} op +{mr['edge_pp']:.2f} pp. Dat is de eerste "
               f"meetrij van Run A sinds 24 december; de twee dagen ervoor stonden op nul."
               if mr else "geen meetrij"),
    "poort_5": ("niet meetbaar (meetstand) — één methode, dus geen bevestiging door een tweede. "
                "De splitsmethode staat er in elke rij naast gelogd (edge_split), maar telt niet "
                "mee voor de selectie."),
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 403, dus geen contextblok",
    "poorten_6_8_9": "niet toegepast: de backtest van 6 dec waartegen deze reeks wordt gelegd "
                     "selecteerde op dezelfde vier regels zonder die remmen.",
    "afwijking_pinnacle_rangorde": top_pin,
    "meetrij_tegen_pinnacle": {
        "duel": "FC Porto – C.D. Nacional",
        "meting": ("De enige meetrij van vandaag staat op het duel met de GROOTSTE afwijking "
                   "tussen de eigen schoten-xG-kans en de de-vigde Pinnacle-prijs (+10,33 pp van "
                   "de drie duels; gemiddelde 5,59 pp), en op de kant waar die afwijking vandaan "
                   "komt: het model geeft Porto 76,8% en Pinnacle 87,1%, dus het model vindt Porto "
                   "minder dominant dan de scherpste bookmaker. De handicap van +2,5 op Nacional "
                   "is dezelfde mening in een andere markt."),
        "rem": ("Dit is het spiegelbeeld van 27 december, toen het prijsjachtsignaal op dezelfde "
                "kant stond als de modelafwijking. Vandaag wijst de vergelijking de ANDERE kant "
                "op: Pinnacle spreekt deze meetrij tegen. Eén duel op één rundag; par. 6d vraagt "
                "~30 gevallen. Dit verzet geen parameter en is geen reden de lat te verzetten."),
    },
}

evs = sorted((d["beste_ev"] for d in pjd.values() if d["beste_ev"] is not None), reverse=True)
state["prijsjacht"] = {
    "actief": True, "sinds": "2026-12-16", "dag_nummer": 13,
    "besluit": "gebruiker, 16 dec 2026 (par. 3 Meetstand, regel 10-18)",
    "echte_bets_sinds": "2026-12-17 (regel 14)",
    "boek": "unibet_nl (de enige Nederlandse bookmaker van de gebruiker in The Odds API)",
    "min_ev": prijsjacht.MIN_EV,
    "odds_captured_at": None,
    "duels_met_prijzen": len(pjd),
    "duels_met_pinnacle": sum(1 for r in pjd.values() if r["pinnacle"]),
    "duels_met_unibet_nl": sum(1 for r in pjd.values() if r["unibet"]),
    "signalen": 0, "bets": 0, "schaduwrijen": 0, "vertaler_gebruikt": 0,
    "beste_ev": evs[0] if evs else None,
    "beste_ev_selectie": ("CS Maritimo – Braga · Over/Under Over 2.5 @1.92 bij Unibet NL · "
                          "−0,04% onder de eerlijke Pinnacle-prijs — vier honderdsten van een "
                          "procent onder nul, en dus ruim twee procentpunt onder de lat van 2,0%."),
    "ev_verdeling": {"boven_2pct": sum(1 for e in evs if e >= 0.02),
                     "tussen_0_en_2pct": sum(1 for e in evs if 0 <= e < 0.02),
                     "onder_0": sum(1 for e in evs if e < 0),
                     "hoogste": evs[0] if evs else None, "laagste": evs[-1] if evs else None},
    "ev_per_duel": [{"match": f"{r['home']} – {r['away']}", "competition": r["comp"],
                     "beste_ev": r["beste_ev"], "beste_selectie": r["beste_sel"],
                     "unibet_markten": r["unibet_markten"], "boeken": r["boeken"]}
                    for r in sorted(pjd.values(), key=lambda r: -(r["beste_ev"] or -9))],
    "waarom": ("Nul signalen op drie duels. Pinnacle noteert alle drie de duels en Unibet NL ook, "
               "dus er is nergens een gat in de vergelijking en de vertaler was niet nodig — de "
               "prijzen van Unibet NL stáán gewoon niet boven de eerlijke prijs. De hoogste EV "
               "van de dag is −0,04%, de laagste −6,73%. Unibet NL levert bij The Odds API alleen "
               "h2h en totals, op alle drie de duels allebei. Nul bets is hier de uitkomst van de "
               "lat en niet van een ontbrekende bron."),
    "per_competitie": pj["per_comp"],
    "clusterzin": ("Betcity, Hommerson en Oranje Casino lopen meestal gelijk met Unibet; bij "
                   "Holland Casino, bet365, Circus en Toto zelf kijken (waarneming van de "
                   "gebruiker, regel 11)."),
}

state["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 403 (Cloudflare-botcontrole), vandaag opnieuw gemeten",
    "sinds": "2026-12-02",
    "dagen_op_rij": 27,
    "gevolg": "geen xG, geen context (poort 7 niet meetbaar), geen uitslagen via Fotmob, geen "
              "fixtures en geen marktvorm (scripts/marketform.py leest Fotmob) en geen "
              "voorbeschouwingsblok (par. 6b-5i, scripts/preview.py); par. 3 Meetstand is daarop "
              "het antwoord",
    "understat": "foutpagina op getLeagueData (geen JSON, 26.719 bytes) — onveranderd sinds 9 dec",
    "fixtures_deze_run": "ESPN site-API gaf 3 duels in het inzetvenster; The Odds API /events gaf "
                         "er onafhankelijk ook 3 en koppelde alle 3 op naam. De BetExplorer-"
                         "fixturepagina (10 rijen) bevestigde alle 3. Geen van de drie bronnen "
                         "heeft een duel dat de andere twee missen.",
    "uitslagen_deze_run": "drie prijsjachtpicks van 27 dec afgewikkeld op de ESPN site-API; alle "
                          "drie de standen zijn tegen een tweede route gecontroleerd (ledger.py "
                          "open las dezelfde uitslagen).",
}

comps = {}
for naam in RUNLIST:
    rows = rl["per_comp"].get(naam, [])
    if naam in buiten:
        comps[naam] = {"status": "BUITEN DE RUNLIJST", "matches": [], "note": cups.reason(naam, DAY)}
        continue
    if not rows:
        note = ("niets in het inzetvenster [08:00 NL 28 dec, 08:00 NL 29 dec); "
                "bevestigd door de ESPN site-API")
        if naam in BUITEN_VENSTER:
            note = (f"GEEN WEDSTRIJD in het inzetvenster, maar wél op de kalender: "
                    f"{BUITEN_VENSTER[naam]}. Die ronde valt buiten "
                    f"[08:00 NL 28 dec, 08:00 NL 29 dec) en hoort bij de run van 29 december — "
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
                                     "bet": False,
                                     "reden": ("boven de lat van 2,0% maar afgekapt door BETS_PER_RUN"
                                               if (dg.get("beste_ev") or -9) >= prijsjacht.MIN_EV
                                               else "onder de lat van 2,0%")}
                                    if dg else None),
             "meetrij": ({"id": rij["id"], "market": rij["market"], "odds": rij["odds"],
                          "my_prob": rij["my_prob"], "edge_pp": rij["edge_pp"],
                          "edge_split": rij.get("edge_split"), "meten": rij.get("meten")}
                         if rij else None),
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
            if rij:
                m["reason"] = (f"MEETSTAND — geen bet (par. 3 punt 1), wél een meetrij: de "
                               f"sterkste van {d['n_selecties']} selecties is "
                               f"{d['beste']['market_base']} {d['beste']['selection']} "
                               f"@{d['beste']['odds']:.4f} op +{d['beste']['edge_pp']:.2f} pp, "
                               f"boven de lat van {meetstand.LAT_PP} pp. De rij is gemarkeerd voor "
                               f"een slotkoers en gaat met failed_gate = 'meetstand' het "
                               f"schaduwlogboek in.")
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
    comps[naam] = {"status": "GEANALYSEERD", "matches": matches,
                   "note": f"{len(matches)} duel(s), alle {n_door} doorgerekend op schoten-xG; "
                           f"{n_rij} meetrij, 0 prijsjachtbets. "
                           f"Prijsbron: The Odds API bulk (h2h+spreads+totals, regio eu); "
                           f"Pinnacle apart de-vigd voor stap 2 en het kalibratieblok."}
state["competitions"] = comps

state["credits"] = {
    "markten_gekocht": {"h2h": 1, "spreads": 1, "totals": 1, "btts": 0,
                        "double_chance": "uit de ±0.5-lijn van spreads"},
    "uitgegeven": 36,
    "waaraan": "1 bulk-aanroep (h2h+spreads+totals, regio eu) à 3 credits voor de prijzen van "
               "vandaag, plus 33 voor Stage 0: de slotkoers van de drie prijsjachtpicks van "
               "27 dec. De gemarkeerde schaduwrij van vandaag krijgt zijn slotkoers pas morgen. "
               "football-data.co.uk, BetExplorer en de ESPN site-API kosten niets.",
    "verspild": 0,
    "over": 6021, "plafond": 400, "plafond_bereikt": False,
    "marktbalans": "geslaagd, maar met de kleinst mogelijke teller: er is één competitie met "
                   "duels en die kreeg in dezelfde bulk-aanroep een doelpuntenmarkt (totals) én "
                   "drie uitkomstmarkten (h2h plus de 0.0- en ±0.5-lijn uit spreads). Eén van "
                   "één. split_budget bindt niet: het plafond (400) is ruim groter dan de ene "
                   "inkoopbare competitie.",
    "niet_gekocht": {"BTTS": "niet opgevraagd — 2 credits per duel, en het modelspoor publiceert "
                             "onder de meetstand niets (par. 1a stap 2)"},
}

state["selectie_5b"] = {
    "kandidaten": sum(v["n_selecties"] for v in sel["per_duel"].values()),
    "boven_drempel": 0, "gepubliceerd": 0,
    "boven_de_meetlat": len(boven),
    "duels_boven_de_meetlat": sum(1 for v in sel["per_duel"].values() if v["boven_de_lat"]),
    "gemarkeerd_voor_slotkoers": sum(1 for r in meetrijen if r.get("meten")),
    "prijsjachtsignalen": 0,
    "reden": "Het modelspoor publiceert onder de meetstand niets (par. 3 punt 1); de ene selectie "
             "boven de meetlat van 12,0 pp is een schaduwrij geworden, geen bet. Het "
             "prijsjachtspoor gaf nul signalen: de hoogste EV van de dag is −0,04%, onder de lat "
             "van 2,0%. Nul gepubliceerde bets is daarmee de uitkomst van twee latten en niet van "
             "een ontbrekende bron.",
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("weggeschreven:", STATE)
for naam, c in comps.items():
    print(f"  {c['status']:22s} {naam:30s} {len(c['matches'])} duel(s)")
