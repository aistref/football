"""Stage 6 — het voortgangsbestand van Run B, 29 dec 2026 (MEETSTAND dag 23; prijsjacht dag 14)."""
import json, sys
sys.path.insert(0, "/home/user/football")
from datetime import date
from scripts import calibration, meetstand, prijsjacht, ranking

DAY = date(2026, 12, 29)
STATE = f"data/run-state/{DAY}-run-b.json"

rl = json.load(open("tmp-run/rb_dec29_runlist.json"))
probs = json.load(open("tmp-run/rb_dec29_probs.json"))
sel = json.load(open("tmp-run/rb_dec29_select.json"))
mt = json.load(open("tmp-run/rb_dec29_match.json"))
pj = json.load(open("tmp-run/rb_dec29_prijsjacht.json"))
pjd = {f"{r['home']}|{r['away']}": r for r in json.load(open("tmp-run/rb_dec29_prijsjacht_diag.json"))}
meetrijen = json.load(open("tmp-run/rb_dec29_shadow.json"))
pinr = {r["match"]: r for r in json.load(open("tmp-run/rb_dec29_pinnacle.json"))}
TIER = sel["tier"]

RUNLIST = [
    "Czech First League (CZE)", "Greek Super League (GRE)", "Eliteserien (NOR)",
    "Allsvenskan (SWE)", "Croatian HNL (CRO)", "Hungarian NB I (HUN)",
    "Romanian SuperLiga (ROU)", "Segunda División (ESP)", "Serie B (ITA)",
    "2. Bundesliga (GER)", "Swiss Super League (SUI)", "Austrian Bundesliga (AUT)",
    "Keuken Kampioen Divisie (NED)", "English League One (ENG)", "English League Two (ENG)",
    "MLS (USA)", "Série A (BRA)",
]

# Competities zonder ESPN-code: de twee die HTTP 400 gaven. `espn.py` schrijft voor dat een code
# niet geraden wordt, dus hiervoor is de ESPN-daglijst geen bron — niet "nul duels" maar "geen
# meting". Beide zijn met BetExplorer nagetrokken.
GEEN_ESPN_CODE = {
    "Croatian HNL (CRO)": "HTTP 400 op cro.1",
    "Hungarian NB I (HUN)": "HTTP 400 op hun.1",
}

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
                 "selecteert op meetstand_LAT_PP. prijsjacht_BETS_PER_RUN (3) bindt evenmin: er "
                 "is nul signaal. MAX_DEEP_ANALYSES (40 op dinsdag) bindt niet: 24 duels in het "
                 "venster en alle 24 doorgerekend.",
}

alle_kand = [(c, v) for v in sel["per_duel"].values() for c in v["alle"]]
beste_overall, beste_duel = (max(alle_kand, key=lambda t: t[0]["edge_pp"]) if alle_kand else (None, None))
boven = [(c, v) for c, v in alle_kand if c["edge_pp"] >= meetstand.LAT_PP]

top_pin = [r["match"] for r in sorted((x for x in pinr.values() if x["verschil_pp"] is not None),
                                      key=lambda x: -x["verschil_pp"])]
pin_gem = (sum(r["verschil_pp"] for r in pinr.values() if r["verschil_pp"] is not None)
           / max(1, sum(1 for r in pinr.values() if r["verschil_pp"] is not None)))
marges = [r["marge_pct"] for r in pinr.values() if r.get("marge_pct") is not None]

state["meetstand"] = {
    "actief": True, "sinds": "2026-12-07", "dag_nummer": 23,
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
    "waarom": (f"Vierentwintig duels in het inzetvenster — de twee Engelse divisies spelen allebei "
               f"een volledige ronde — en alle vierentwintig hebben zowel een schoten-xG-kans als "
               f"een splitskans. {sum(v['n_selecties'] for v in sel['per_duel'].values())} "
               f"selecties in de koersband, waarvan {len(boven)} de lat van {meetstand.LAT_PP} pp "
               f"halen, alle drie in hetzelfde duel. Dat is één meetrij; hij is gemarkeerd voor "
               f"een slotkoers (MAX_METEN_PER_RUN = {meetstand.MAX_METEN_PER_RUN}, dus de cap "
               f"bindt niet)."),
    "poort_5": ("niet meetbaar (meetstand) — één methode, dus geen bevestiging door een tweede. "
                "De splitsmethode staat er in elke rij naast gelogd (edge_split), maar telt niet "
                "mee voor de selectie. Bij de rij van vandaag STEUNT die tweede doorsnede de "
                "selectie wel: +12,67 pp naast +12,33 pp."),
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 403, dus geen contextblok",
    "poorten_6_8_9": "niet toegepast: de backtest van 6 dec waartegen deze reeks wordt gelegd "
                     "selecteerde op dezelfde vier regels zonder die remmen.",
    "afwijking_pinnacle_rangorde": top_pin,
    "afwijking_pinnacle_gemiddeld_pp": round(pin_gem, 2),
    "pinnacle_marge_pct_bereik": [min(marges), max(marges)] if marges else None,
    "meetrij_tegen_pinnacle": {
        "meting": ("Het enige duel met een meetrij — Stockport County – Huddersfield Town — is "
                   "óók het duel met de GROOTSTE afwijking tussen de eigen schoten-xG-kans en de "
                   "de-vigde Pinnacle-prijs: +14,52 pp tegen een gemiddelde van 5,42 pp over alle "
                   "vierentwintig duels. En net als bij de vier rijen van Run A vanochtend staat "
                   "de rij op de kant die Pinnacle de mindere noemt: Pinnacle geeft Huddersfield "
                   "28,2% en het model 42,7%."),
        "rem": ("Eén rij op één dag is geen reeks; par. 6d vraagt ~30 gevallen. Samen met de vier "
                "van Run A staat de samenval nu op vijf van vijf op één dag, en dat is nog steeds "
                "één waarneming — de meetstand selecteert op de afstand tot de BESTE prijs, en de "
                "de-vigde Pinnacle-prijs ligt daar dicht bij, dus de twee rangordes hangen van "
                "nature samen. Er is vandaag geen parameter verzet en geen lat verschoven."),
    },
}

evs = sorted((d["beste_ev"] for d in pjd.values() if d["beste_ev"] is not None), reverse=True)
beste_pjd = max(pjd.values(), key=lambda r: (r["beste_ev"] if r["beste_ev"] is not None else -9))
state["prijsjacht"] = {
    "actief": True, "sinds": "2026-12-16", "dag_nummer": 14,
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
    "beste_ev_selectie": (f"{beste_pjd['home']} – {beste_pjd['away']} · {beste_pjd['beste_sel']} "
                          f"bij Unibet NL · {beste_pjd['beste_ev']*100:+.2f}% boven de eerlijke "
                          f"Pinnacle-prijs, en daarmee 0,07 procentpunt ONDER de lat van 2,0%."),
    "ev_verdeling": {"boven_2pct": sum(1 for e in evs if e >= 0.02),
                     "tussen_0_en_2pct": sum(1 for e in evs if 0 <= e < 0.02),
                     "onder_0": sum(1 for e in evs if e < 0),
                     "hoogste": evs[0] if evs else None, "laagste": evs[-1] if evs else None},
    "ev_per_duel": [{"match": f"{r['home']} – {r['away']}", "competition": r["comp"],
                     "beste_ev": r["beste_ev"], "beste_selectie": r["beste_sel"],
                     "unibet_markten": r["unibet_markten"], "boeken": r["boeken"]}
                    for r in sorted(pjd.values(), key=lambda r: -(r["beste_ev"] or -9))],
    "waarom": ("Nul signalen op vierentwintig duels bij volledige dekking: Pinnacle noteert alle "
               "vierentwintig en Unibet NL ook, met zowel h2h als totals. De vergelijking kon dus "
               "overal worden gemaakt en de vertaler was nergens nodig. De hoogste EV van de dag "
               "is +1,93% (Rochdale – Salford City, 1X2 Rochdale wint @3,65) en komt 0,07 "
               "procentpunt tekort; de laagste is −6,56%. Eén van de vierentwintig staat boven "
               "nul en geen enkele boven de lat van 2,0%. Nul bets is hier de uitkomst van die "
               "lat en niet van een ontbrekende bron."),
    "per_competitie": pj["per_comp"],
    "clusterzin": ("Betcity, Hommerson en Oranje Casino lopen meestal gelijk met Unibet; bij "
                   "Holland Casino, bet365, Circus en Toto zelf kijken (waarneming van de "
                   "gebruiker, regel 11)."),
}

state["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 403 (Cloudflare-botcontrole), vandaag opnieuw gemeten via idcheck.py",
    "sinds": "2026-12-02",
    "dagen_op_rij": 28,
    "gevolg": "geen xG, geen context (poort 7 niet meetbaar), geen uitslagen via Fotmob, geen "
              "fixtures en geen marktvorm (scripts/marketform.py leest Fotmob) en geen "
              "voorbeschouwingsblok (par. 6b-5i, scripts/preview.py); par. 3 Meetstand is daarop "
              "het antwoord",
    "idcheck": "33 van 33 fotmob_id's uit coverage.json geven HTTP 403 — geen van de "
               "competities is stil uit de runlijst verdwenen; het is één bron die dicht staat "
               "en niet zeventien kapotte id's. Afsluitcode 0.",
    "understat": "niet opnieuw gemeten: geen van de vijf Understat-competities (EPL, La Liga, "
                 "Bundesliga, Serie A, Ligue 1) staat op de Run B-runlijst, dus de bron had "
                 "vandaag hoe dan ook niets kunnen bijdragen",
    "fixtures_deze_run": "ESPN site-API gaf 24 duels in het inzetvenster; The Odds API /events "
                         "bevestigde alle 24 op aftrap plus naam en de twee BetExplorer-"
                         "fixturepagina's (24 + 24 rijen) bevestigden er eveneens 24. Drie "
                         "onafhankelijke daglijsten, geen enkel duel met maar één bron.",
    "uitslagen_deze_run": "niets af te wikkelen: ledger.py open vond nul picks en shadow.py open "
                          "vond vier meetrijen van Run A van vanochtend die vanavond pas "
                          "afgetrapt worden.",
}

comps = {}
for naam in RUNLIST:
    rows = rl["per_comp"].get(naam, [])
    if not rows:
        if naam in GEEN_ESPN_CODE:
            note = (f"GEEN WEDSTRIJD — maar NIET door de ESPN site-API bevestigd: die kent geen "
                    f"code voor deze competitie ({GEEN_ESPN_CODE[naam]}), en espn.py schrijft "
                    f"voor dat een code niet geraden wordt. De BetExplorer-fixturepagina is de "
                    f"enige route en geeft winterstop: geen duel in het inzetvenster. Dit is dus "
                    f"een meting met één bron in plaats van drie.")
        else:
            note = ("niets in het inzetvenster [08:00 NL 29 dec, 08:00 NL 30 dec); de ESPN-"
                    "daglijsten van 29 én 30 dec gaven nul duels — winterstop of een ronde die "
                    "verder weg ligt, geen gat en geen afkapping")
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
                m["reason"] = (f"MEETSTAND — geen bet (par. 3 punt 1), wél een meetrij: "
                               f"{rij['market']} @{rij['odds']:.4f} op +{rij['edge_pp']:.2f} pp, "
                               f"de hoogste selection_score van de "
                               f"{len(d['boven_de_lat'])} selectie(s) van dit duel boven de lat "
                               f"van {meetstand.LAT_PP} pp. De rij gaat met "
                               f"failed_gate = 'meetstand' het schaduwlogboek in"
                               + (" en is gemarkeerd voor een slotkoers."
                                  if rij.get("meten") else
                                  "; hij is NIET gemarkeerd voor een slotkoers."))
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
                           f"{n_rij} meetrij(en), 0 prijsjachtbets. "
                           f"Prijsbron: The Odds API bulk (h2h+spreads+totals, regio eu); "
                           f"Pinnacle apart de-vigd voor stap 2 en het kalibratieblok."}
state["competitions"] = comps

state["credits"] = {
    "markten_gekocht": {"h2h": 2, "spreads": 2, "totals": 2, "btts": 0,
                        "double_chance": "uit de ±0.5-lijn van spreads"},
    "uitgegeven": 6,
    "waaraan": "2 bulk-aanroepen (h2h+spreads+totals, regio eu) à 3 credits voor de prijzen van "
               "de twee competities met duels. Stage 0 kostte niets: er was geen pick en geen "
               "schaduwrij met een voorbije aftrap, dus closing.py capture vond nul regels. De "
               "meetrij van vandaag krijgt zijn slotkoers morgen. football-data.co.uk, "
               "BetExplorer en de ESPN site-API kosten niets.",
    "verspild": 0,
    "over": 5985, "plafond": 400, "plafond_bereikt": False,
    "marktbalans": "geslaagd op beide competities: elk kreeg in dezelfde bulk-aanroep een "
                   "doelpuntenmarkt (totals) én drie uitkomstmarkten (h2h plus de 0.0- en "
                   "±0.5-lijn uit spreads). Twee van twee. split_budget bindt niet.",
    "niet_gekocht": {"BTTS": "niet opgevraagd — 2 credits per duel (48 voor deze dag), en het "
                             "modelspoor publiceert onder de meetstand niets (par. 1a stap 2)"},
}

state["selectie_5b"] = {
    "kandidaten": sum(v["n_selecties"] for v in sel["per_duel"].values()),
    "boven_drempel": 0, "gepubliceerd": 0,
    "boven_de_meetlat": len(boven),
    "duels_boven_de_meetlat": sum(1 for v in sel["per_duel"].values() if v["boven_de_lat"]),
    "gemarkeerd_voor_slotkoers": sum(1 for r in meetrijen if r.get("meten")),
    "prijsjachtsignalen": 0,
    "reden": "Het modelspoor publiceert onder de meetstand niets (par. 3 punt 1); de drie "
             "selecties boven de meetlat van 12,0 pp — alle drie in hetzelfde duel — zijn één "
             "schaduwrij geworden, geen bet. Het prijsjachtspoor gaf nul signalen: de hoogste EV "
             "van de dag is +1,93%, 0,07 procentpunt onder de lat van 2,0%. Nul gepubliceerde "
             "bets is daarmee de uitkomst van twee latten en niet van een ontbrekende bron.",
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("weggeschreven:", STATE)
for naam, c in comps.items():
    print(f"  {c['status']:22s} {naam:30s} {len(c['matches'])} duel(s)")
