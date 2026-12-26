"""Stage 6 — het voortgangsbestand van Run A, 26 dec 2026 (MEETSTAND dag 20; prijsjacht dag 11,
tiende dag met echte bets).

Twee keuzes ongewijzigd overgenomen van 7 t/m 24 dec:
1. GEEN `near_miss`-blokken voor de kandidaten die de meetlat niet halen — die zouden een
   populatie van EEN methode (schoten-xG) in dezelfde reeks duwen als de kandidaten van twee
   methodes op Fotmob-xG (par. 5b `lijstlengte`, par. 1e `underdog_ruw`). Ze staan wel volledig in
   `all_candidates`, en `report.py` rendert daaruit de rangschikking en "Net niet".
2. De schoten-xG-kans gaat in het kalibratieblok als `p_xg_schoten` en niet als `p_xg`.
"""
import json
from datetime import date
from scripts import calibration, cups, meetstand, prijsjacht, ranking

DAY = date(2026, 12, 26)
STATE = f"data/run-state/{DAY}-run-a.json"

rl = json.load(open("tmp-run/ra_dec26_runlist.json"))
probs = json.load(open("tmp-run/ra_dec26_probs.json"))
sel = json.load(open("tmp-run/ra_dec26_select.json"))
mt = json.load(open("tmp-run/ra_dec26_match.json"))
pj = json.load(open("tmp-run/ra_dec26_prijsjacht.json"))
pjd = {f"{r['home']}|{r['away']}": r for r in json.load(open("tmp-run/ra_dec26_prijsjacht_diag.json"))}
bets = json.load(open("tmp-run/ra_dec26_bets.json"))
meetrijen = json.load(open("tmp-run/ra_dec26_shadow.json"))
pinr = {r["match"]: r for r in json.load(open("tmp-run/ra_dec26_pinnacle.json"))}
TIER = sel["tier"]

RUNLIST = [
    "Premier League (ENG)", "Serie A (ITA)", "La Liga (ESP)", "Bundesliga (GER)", "Ligue 1 (FRA)",
    "Championship (ENG)", "Eredivisie (NED)", "Primeira Liga (POR)", "Belgian Pro League (BEL)",
    "Süper Lig (TUR)", "Scottish Premiership (SCO)", "Danish Superliga (DEN)", "Ekstraklasa (POL)",
    "UEFA Champions League", "UEFA Europa League", "UEFA Conference League",
    "FA Cup (ENG)", "Coppa Italia (ITA)", "KNVB Beker (NED)", "DFB Pokal (GER)",
    "Copa del Rey (ESP)", "League Cup (ENG)",
]
# `filter_runlist` wil een dict (naam -> id); de id's doen hier niet mee, want de daglijst
# komt van ESPN en niet van Fotmob. EARLY_START loopt van 16 dec 2026 t/m 30 jun 2027, dus alle
# zes de bekers staan vandaag gewoon op de runlijst.
mee, buiten = cups.filter_runlist({k: 0 for k in RUNLIST}, DAY)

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
                 "selecteert op meetstand_LAT_PP. De gepubliceerde bets komen van prijsjacht en "
                 "worden begrensd door prijsjacht_BETS_PER_RUN (3); die bindt vandaag NIET, want "
                 "er zijn maar twee signalen. MAX_DEEP_ANALYSES (55 op zaterdag) bindt ook niet: "
                 "29 duels in het venster en alle 29 doorgerekend.",
}

alle_kand = [(c, v) for v in sel["per_duel"].values() for c in v["alle"]]
beste_overall, beste_duel = (max(alle_kand, key=lambda t: t[0]["edge_pp"]) if alle_kand else (None, None))
boven = [(c, v) for c, v in alle_kand if c["edge_pp"] >= meetstand.LAT_PP]

# De vijf duels boven de lat tegen de vijf grootste afwijkingen van Pinnacle (stap 2 van Stage 5).
lat_duels = {r["match"] for r in meetrijen}
top5_pin = [r["match"] for r in sorted((x for x in pinr.values() if x["verschil_pp"] is not None),
                                       key=lambda x: -x["verschil_pp"])[:5]]
overlap = sorted(lat_duels & set(top5_pin))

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
    "waarom": (f"De ruimste dag van de meetstand sinds 12 december: 29 van 29 duels in het "
               f"inzetvenster kregen een schoten-xG-kans en alle 29 ook een splitskans. "
               f"{len(boven)} van de {sum(v['n_selecties'] for v in sel['per_duel'].values())} "
               f"selecties in de koersband staan boven de lat van {meetstand.LAT_PP} pp, verdeeld "
               f"over {len(meetrijen)} duels; van elk duel gaat de sterkste selection_score als "
               f"meetrij mee en de drie hoogste zijn gemarkeerd voor een slotkoers "
               f"(MAX_METEN_PER_RUN = {meetstand.MAX_METEN_PER_RUN})."),
    "alle_twaalf_op_de_zwakkere_kant": True,
    "poort_8_naast_de_lat": ("Alle twaalf selecties boven de lat staan op de ZWAKKERE kant "
                             "(handicap of double chance op de underdog). Poort 8 zou alle vijf "
                             "de meetrijen tegenhouden; de meetstand past hem met opzet niet toe, "
                             "want de backtest van 6 dec waartegen deze reeks wordt gelegd "
                             "selecteerde zonder die rem. Vijfde dag op rij met dit patroon."),
    "lat_valt_samen_met_de_grootste_afwijking_van_pinnacle": {
        "duels_boven_de_lat": sorted(lat_duels),
        "top5_grootste_afwijking_pinnacle": top5_pin,
        "overlap": overlap,
        "meting": (f"{len(overlap)} van de 5 duels boven de lat zijn ook de 5 duels met de "
                   f"grootste afwijking tussen de eigen schoten-xG-kans en de de-vigde "
                   f"Pinnacle-prijs. De lat van 12 pp selecteert dus niet op marge tegen de markt "
                   f"maar op ONENIGHEID met de scherpste bookmaker, en steeds in dezelfde "
                   f"richting: de eigen methode geeft de underdog meer kans. Gemiddelde maximale "
                   f"afwijking over alle 29 duels: 6,80 pp; over deze vijf 15,53 pp."),
        "rem": "Eén dag, vijf duels. Par. 6d vraagt ~30 gevallen voordat een reeks gelezen mag "
               "worden; dit is een waarneming over één rundag en verzet geen parameter.",
    },
    "poort_5": ("niet meetbaar (meetstand) — één methode, dus geen bevestiging door een tweede. "
                "Ter informatie: van de vijf meetrijen spreekt de splitsmethode er DRIE tegen "
                "(Ipswich – Brentford op -14,68 pp, Celtic – Motherwell op -10,83 pp en "
                "Wolves – Swansea op -6,52 pp) en bevestigt ze er twee, bij Hull – Liverpool "
                "zelfs veel ruimer (+30,39 tegen +13,35 pp). Onder het gewone regime had poort 5 "
                "er dus drie van de vijf tegengehouden met reden 'data conflicterend'."),
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 403, dus geen contextblok",
    "poorten_6_8_9": "niet toegepast: de backtest van 6 dec waartegen deze reeks wordt gelegd "
                     "selecteerde op dezelfde vier regels zonder die remmen.",
}

sig = pj["beste"][0] if pj["beste"] else None
evs = sorted((d["beste_ev"] for d in pjd.values() if d["beste_ev"] is not None), reverse=True)
state["prijsjacht"] = {
    "actief": True, "sinds": "2026-12-16", "dag_nummer": 11,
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
    "beste_ev": sig["ev"] if sig else None,
    "beste_ev_selectie": (f"{sig['home']} – {sig['away']} · {sig['market_base']} {sig['selection']} "
                          f"@{sig['price']:.2f} bij Unibet NL · {sig['ev']:+.2%} boven de eerlijke "
                          f"{sig['bron_eerlijk']}-prijs" if sig else None),
    "derde_ev_net_onder_de_lat": ("Aston Villa – Leeds United, X (gelijkspel) @3.70, op +1,87% — "
                                  "13 honderdsten onder de lat van 2,0%. Geen bet, en ook geen "
                                  "schaduwrij: regel 10 markeert alleen signalen."),
    "ev_verdeling": {"boven_2pct": sum(1 for e in evs if e >= 0.02),
                     "tussen_0_en_2pct": sum(1 for e in evs if 0 <= e < 0.02),
                     "onder_0": sum(1 for e in evs if e < 0),
                     "hoogste": evs[0] if evs else None, "laagste": evs[-1] if evs else None},
    "ev_per_duel": [{"match": f"{r['home']} – {r['away']}", "competition": r["comp"],
                     "beste_ev": r["beste_ev"], "beste_selectie": r["beste_sel"],
                     "unibet_markten": r["unibet_markten"], "boeken": r["boeken"]}
                    for r in sorted(pjd.values(), key=lambda r: -(r["beste_ev"] or -9))],
    "waarom": ("Twee signalen op 29 duels, na VIER nulronden op rij (21 t/m 24 dec, waarvan drie "
               "met selecties en één zonder kalender). Pinnacle noteert alle 29 duels en Unibet NL "
               "ook, dus er is nergens een gat in de vergelijking en de vertaler was niet nodig. "
               "BETS_PER_RUN (3) bindt NIET: er zijn maar twee signalen, dus beide worden een bet "
               "en er blijft geen signaal over om als schaduwrij mee te geven. Beide zijn een 1X2 "
               "op een underdog-zege; Unibet NL levert bij The Odds API alleen h2h en totals, en "
               "op alle 29 duels allebei."),
    "per_competitie": pj["per_comp"],
    "stop_en_doorgaregel": {
        "afgewikkelde_prijsjachtpicks_met_slotkoers": 11,
        "van_de_30_die_de_regel_vraagt": 30,
        "gem_clv_pinnacle": 0.079,
        "lopende_stand_eenheden": 2.30, "lopende_stand_euro": 11.50,
        "verliesgrens_eenheden": -50,
        "opmerking": "11 van de 30 afgewikkelde picks met slotkoers; er is niets te lezen en "
                     "niets voor te leggen (par. 9, rem 3). De lopende stand is +2,30 eenheden "
                     "(+€11,50); de verliesgrens van -50 eenheden is niet in zicht.",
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
    "understat": "foutpagina op getLeagueData (geen JSON) — onveranderd sinds 9 dec",
    "fixtures_deze_run": "ESPN site-API gaf 29 duels in het inzetvenster; The Odds API /events "
                         "gaf er onafhankelijk ook 29 en koppelde 28 op naam plus de 29e op "
                         "aftrap. BetExplorer bevestigde er 26 op naam. Geen van de drie bronnen "
                         "heeft een duel dat de andere twee missen.",
    "uitslagen_deze_run": "niets af te wikkelen: 23, 24 en 25 dec gaven geen duels in de "
                          "Run A-runlijst, dus er stonden geen picks of schaduwrijen open.",
}

comps = {}
for naam in RUNLIST:
    rows = rl["per_comp"].get(naam, [])
    if naam in buiten:
        comps[naam] = {"status": "BUITEN DE RUNLIJST", "matches": [], "note": cups.reason(naam, DAY)}
        continue
    if not rows:
        note = ("niets in het inzetvenster [08:00 NL 26 dec, 08:00 NL 27 dec); "
                "bevestigd door The Odds API /events")
        if naam == "Ekstraklasa (POL)":
            note = ("winterstop — de ESPN site-API kent geen Ekstraklasa-code (vier varianten "
                    "geprobeerd, alle vier HTTP 400; par. 'raad geen codes'), en de "
                    "BetExplorer-pagina geeft nul fixturerijen met 29/30 januari 2027 als "
                    "eerstvolgende speeldatum. Positieve controle: dezelfde fetcher gaf voor de "
                    "Premier League 24 rijen en voor de Championship 36, dus de bron antwoordt.")
        elif naam == "Primeira Liga (POR)":
            note = ("één duel op de daglijst van 27 dec, maar buiten het inzetvenster "
                    "[08:00 NL 26 dec, 08:00 NL 27 dec) — het hoort bij de run van morgen")
        comps[naam] = {"status": "GEEN WEDSTRIJD", "matches": [], "note": note}
        continue
    matches = []
    for r in rows:
        key = f"{naam}|{r['home']} – {r['away']}"
        prec = probs.get(key)
        d = sel["per_duel"].get(key)
        dg = pjd.get(f"{r['home']}|{r['away']}")
        pick = next((p for p in bets["picks"] if p["home"] == r["home"] and p["away"] == r["away"]), None)
        meetrij = next((m for m in meetrijen if m["match"] == f"{r['home']} – {r['away']}"), None)
        pr = pinr.get(f"{r['home']} – {r['away']}")
        m = {"competition": naam, "match": f"{r['home']} – {r['away']}",
             "home": r["home"], "away": r["away"],
             "kickoff_utc": r["kickoff_utc"], "kickoff_nl": r["kickoff_nl"],
             "fixture_bron": "ESPN site-API + The Odds API /events + BetExplorer",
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
             "pinnacle_devig_1x2": pr["markt_devig"] if pr else None,
             "pinnacle_bron": pr["bron"] if pr else None,
             "pinnacle_marge_pct": (pr or {}).get("marge_pct"),
             "afwijking_vs_pinnacle_pp": pr["verschil_pp"] if pr else None,
             "prijsjacht_signaal": ({"selection": pick["selection"], "odds": pick["odds"],
                                     "ev": pick["ev"], "bron_eerlijk": pick["bron_eerlijk"],
                                     "bet": True} if pick else
                                    ({"beste_ev": dg["beste_ev"], "beste_selectie": dg["beste_sel"],
                                      "bet": False,
                                      "reden": ("boven de lat van 2,0% maar afgekapt door "
                                                "BETS_PER_RUN"
                                                if (dg.get("beste_ev") or -9) >= prijsjacht.MIN_EV
                                                else "onder de lat van 2,0%")}
                                     if dg else None)),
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
            if pick:
                m["reason"] += (f" De gepubliceerde bet van dit duel komt NIET uit dit spoor maar "
                                f"uit prijsjacht ({pick['selection']} @{pick['odds']:.2f}, "
                                f"{pick['ev']:+.2%} boven eerlijk) en draagt geen eigen kans.")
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
    n_bet = sum(1 for mm in matches if mm["bet"])
    n_meet = sum(1 for mm in matches if mm.get("meetrij"))
    comps[naam] = {"status": "GEANALYSEERD", "matches": matches,
                   "note": f"{len(matches)} duel(s), alle {n_door} doorgerekend op schoten-xG; "
                           f"{n_meet} meetrij(en), {n_bet} prijsjachtbet(s). "
                           f"Prijsbron: The Odds API bulk (h2h+spreads+totals, regio eu); "
                           f"Pinnacle apart de-vigd voor stap 2 en het kalibratieblok."}
state["competitions"] = comps

state["credits"] = {
    "markten_gekocht": {"h2h": 1, "spreads": 1, "totals": 1, "btts": 0,
                        "double_chance": "uit de ±0.5-lijn van spreads"},
    "uitgegeven": 24,
    "waaraan": "8 bulk-aanroepen (h2h+spreads+totals, regio eu) à 3 credits = 24. Dat zijn er VIER "
               "te veel: de eerste vier aanroepen zijn wel betaald maar hun antwoord is door een "
               "eigen fout (verkeerde veldnaam op OddsResponse) weggegooid, waarna dezelfde vier "
               "competities opnieuw zijn opgehaald. 12 van de 24 credits zijn dus verspild. "
               "Stage 0 kostte 0 (niets af te wikkelen en niets te markeren uit eerdere runs); "
               "football-data.co.uk, BetExplorer en de ESPN site-API kosten niets.",
    "verspild": 12,
    "over": 6208, "plafond": 400, "plafond_bereikt": False,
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
    "reden": "Het modelspoor publiceert onder de meetstand niets (par. 3 punt 1), ook niet nu vijf "
             "duels de meetlat halen; die vijf gaan als schaduwrij mee. De twee gepubliceerde "
             "regels komen allebei van prijsjacht (regel 14) en dragen geen eigen kansschatting.",
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("weggeschreven:", STATE)
for naam, c in comps.items():
    print(f"  {c['status']:22s} {naam:30s} {len(c['matches'])} duel(s)")
print("\noverlap lat x top5-afwijking-Pinnacle:", overlap)
