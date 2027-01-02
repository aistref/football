"""Stage 6 — het voortgangsbestand van Run B, 2 jan 2027.

Meetstand dag 27, prijsjacht dag 18. Tweede dag waarop par. 3 'Vanaf 1 januari 2027' voor Run B
bindt: de gemarkeerde schoten-xG-meetrij is een echte bet (strategie 'analyse', EUR 1).
"""
import sys
sys.path.insert(0, "/home/user/football")
import json
from datetime import date
from scripts import calibration, meetstand, prijsjacht, ranking

DAY = date(2027, 1, 2)
STATE = f"data/run-state/{DAY}-run-b.json"
SC = "tmp-run"

rl = json.load(open(f"{SC}/rb_jan02_runlist.json"))
probs = json.load(open(f"{SC}/rb_jan02_probs.json"))
sel = json.load(open(f"{SC}/rb_jan02_select.json"))
pj = json.load(open(f"{SC}/rb_jan02_prijsjacht.json"))
pjd = {f"{r['home']}|{r['away']}": r for r in json.load(open(f"{SC}/rb_jan02_prijsjacht_diag.json"))}
BETS = json.load(open(f"{SC}/rb_jan02_bets.json"))
sigs = json.load(open(f"{SC}/rb_jan02_sigs.json"))
pinr = {r["match"]: r for r in json.load(open(f"{SC}/rb_jan02_pinnacle.json"))}
ev2 = json.load(open(f"{SC}/rb_jan02_events.json"))["events"]
bx2 = json.load(open(f"{SC}/rb_jan02_bx2.json"))
TIER = sel["tier"]

ANALYSE = {f"{p['home']}|{p['away']}": p for p in BETS["analyse_picks"]}
# De prijsjachtpicks dragen de namen van The Odds API, de runlijst die van ESPN: "Granada CF"
# tegen "Granada" en "Sabadell FC" tegen "CD Sabadell". Koppelen op de naam alleen liet beide
# prijsjachtbets stil buiten hun duel vallen — `bet` bleef False en het dagrapport zou twee
# gepubliceerde bets nergens getoond hebben, terwijl ze wel in picks.jsonl staan. Precies de
# stille faalvorm van `find_event` in rb_jan02_select.py, nu op de andere kant van de koppeling.
#
# Koppel daarom op het GEPARSTE aftrapmoment plus naamgelijkenis, met de eis dat er precies één
# kandidaat overblijft. De aftrap alleen is niet genoeg: vijf van de negen duels trappen om
# 15:00Z af.
from scripts.runwindow import parse_kickoff as _pk
import difflib as _dl
from scripts import teamnames as _tn


def _sim(x, y):
    return _dl.SequenceMatcher(None, _tn.norm(x), _tn.norm(y)).ratio()


def _prijsbet_voor(home, away, kickoff_utc):
    want = _pk(kickoff_utc)
    kand = [p for p in BETS["prijs_picks"]
            if p.get("kickoff") and _pk(p["kickoff"]) == want
            and max(_sim(home, p["home"]), _sim(away, p["away"])) >= 0.60]
    return kand[0] if len(kand) == 1 else None


PRIJS = {f"{p['home']}|{p['away']}": p for p in BETS["prijs_picks"]}

RUNLIST = [
    "Czech First League (CZE)", "Greek Super League (GRE)", "Eliteserien (NOR)",
    "Allsvenskan (SWE)", "Croatian HNL (CRO)", "Hungarian NB I (HUN)",
    "Romanian SuperLiga (ROU)", "Segunda División (ESP)", "Serie B (ITA)",
    "2. Bundesliga (GER)", "Swiss Super League (SUI)", "Austrian Bundesliga (AUT)",
    "Keuken Kampioen Divisie (NED)", "English League One (ENG)", "English League Two (ENG)",
    "MLS (USA)", "Série A (BRA)",
]

HERVAT = {
    "Keuken Kampioen Divisie (NED)": ("2027-01-08", "BetExplorer: 8 jan 20:00; geen sportkey, dus BetExplorer is de enige bron"),
    "Greek Super League (GRE)": ("2027-01-09", "/events geeft nul toekomstige events; BetExplorer en de run van 1 jan: 9 jan"),
    "Serie B (ITA)": ("2027-01-09", "/events: 10 events, eerstvolgende 9 jan 14:00Z"),
    "2. Bundesliga (GER)": ("2027-01-15", "/events: 8 events, eerstvolgende 15 jan 17:30Z"),
    "Romanian SuperLiga (ROU)": ("2027-01-15", "BetExplorer: 15 jan 19:00; geen sportkey"),
    "Swiss Super League (SUI)": ("2027-01-16", "/events: 6 events, eerstvolgende 16 jan 17:00Z"),
    "Croatian HNL (CRO)": ("2027-01-19", "BetExplorer: 19 jan 17:00; geen sportkey en ESPN cro.1 geeft HTTP 400"),
    "Austrian Bundesliga (AUT)": ("2027-01-22", "/events: 6 events, eerstvolgende 22 jan 18:30Z"),
    "Série A (BRA)": ("2027-01-27", "/events: 10 events, eerstvolgende 27 jan 18:00Z"),
    "Czech First League (CZE)": ("2027-01-30", "BetExplorer: 30 jan 12:30; geen sportkey"),
    "Hungarian NB I (HUN)": ("2027-01-30", "BetExplorer: 30 jan 14:00; geen sportkey en ESPN hun.1 geeft HTTP 400"),
    "MLS (USA)": ("2027-02-20", "/events geeft nul toekomstige events; BetExplorer op 1 jan: 20 feb 02:00"),
    "Eliteserien (NOR)": ("2027-03-13", "/events geeft nul toekomstige events; seizoen 2027 nog niet begonnen"),
    "Allsvenskan (SWE)": ("2027-04-04", "/events geeft nul toekomstige events; seizoen 2027 nog niet begonnen"),
}

state = json.load(open(STATE))
state["parameters"] = {
    "MAX_DEEP_ANALYSES": ranking.max_deep_analyses(DAY),
    "MAX_SHORTLIST": ranking.max_shortlist(DAY),
    "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
    "MIN_ODDS": 1.30, "MAX_ODDS": 6.00, "dagsoort": "zaterdag",
    "meetstand_LAT_PP": meetstand.LAT_PP,
    "meetstand_MAX_METEN_PER_RUN": meetstand.MAX_METEN_PER_RUN,
    "meetstand_GELD_VANAF": meetstand.GELD_VANAF.isoformat(),
    "prijsjacht_MIN_EV": prijsjacht.MIN_EV,
    "prijsjacht_MAX_METEN_PER_RUN": prijsjacht.MAX_METEN_PER_RUN,
    "prijsjacht_BETS_PER_RUN": prijsjacht.BETS_PER_RUN,
    "prijsjacht_MAX_UUR": prijsjacht.MAX_UUR,
    "inzet_per_bet_eur": prijsjacht.eenheid_euro(DAY),
    "opmerking": (
        "Geen enkel plafond bindt vandaag. MAX_DEEP_ANALYSES (55 op zaterdag) niet: negen duels in "
        "het venster en alle negen doorgerekend. meetstand_MAX_METEN_PER_RUN (3) niet: er is één "
        "selectie boven de lat, dus één meetrij, en die is meteen de enige analysebet — er blijft "
        "geen schaduwrij over. prijsjacht_BETS_PER_RUN (3) niet: twee signalen boven de lat van "
        "2,0% en allebei gepubliceerd. MAX_SHORTLIST (5 op zaterdag) en de twee drempels van par. 0 "
        "(8,0 / 16,0 pp) horen bij het oude modelspoor, dat onder de meetstand niets publiceert; "
        "het analysespoor selecteert op meetstand_LAT_PP."),
}

alle_kand = [(c, v) for v in sel["per_duel"].values() for c in v["alle"]]
beste_overall, beste_duel = (max(alle_kand, key=lambda t: t[0]["edge_pp"]) if alle_kand else (None, None))
boven = [(c, v) for c, v in alle_kand if c["edge_pp"] >= meetstand.LAT_PP]

top_pin = [r["match"] for r in sorted((x for x in pinr.values() if x["verschil_pp"] is not None),
                                      key=lambda x: -x["verschil_pp"])]
pin_vals = [r["verschil_pp"] for r in pinr.values() if r["verschil_pp"] is not None]
pin_gem = sum(pin_vals) / max(1, len(pin_vals))

state["meetstand"] = {
    "actief": True, "sinds": "2026-12-07", "dag_nummer": 27,
    "besluit": ("gebruiker, 6 dec 2026 (par. 3 'Meetstand'). De papieren meting liep t/m 31 dec 2026 "
                "(besluit 27 dec) en is op 42 rijen gesloten; sinds 1 januari staat er geld op de "
                "gemarkeerde rijen (besluit 30 dec, par. 3 'Vanaf 1 januari 2027' en par. 6h). De "
                "vraag van punt 8 is beantwoord en wordt NIET opnieuw gesteld."),
    "methode_selecteert": "schoten-xG op football-data.co.uk (meetstand.xg_proxy_probs, uitweg c)",
    "methode_gelogd": "splitsmethode (meetstand.split_probs, uitweg b) — telt niet mee voor de selectie",
    "lat_pp": meetstand.LAT_PP,
    "in_picks_jsonl": len(BETS["analyse_picks"]),
    "duels_doorgerekend": len(sel["per_duel"]),
    "duels_in_het_venster": sum(len(v) for v in rl["per_comp"].values()),
    "meetrijen_totaal": BETS["meetrijen_totaal"],
    "schaduwrijen_geschreven": len(BETS["meet_schaduw"]),
    "analysebets": len(BETS["analyse_picks"]),
    "hoogste_edge_pp": beste_overall["edge_pp"] if beste_overall else None,
    "hoogste_edge_selectie": (f"{beste_duel['match']} · {beste_overall['market_base']} "
                              f"{beste_overall['selection']} @{beste_overall['odds']:.4f} "
                              f"({beste_overall['book']}) · +{beste_overall['edge_pp']:.2f} pp"
                              if beste_overall else None),
    "gemarkeerd_voor_slotkoers": 0,
    "analysebets_detail": [{"id": p["id"], "match": f"{p['home']} – {p['away']}",
                            "market": p["market"], "selection": p["selection"], "odds": p["odds"],
                            "my_prob": p["my_prob"], "edge_pp": p["edge_pp"],
                            "odds_source": p["odds_source"], "inzet_eur": 1}
                           for p in BETS["analyse_picks"]],
    "naamkoppeling": ("Eibar – Real Sociedad II viel eerst uit de meting met 'ploeg niet gevonden'. "
                      "football-data.co.uk schrijft het tweede elftal als 'Sociedad B'; na een alias "
                      "in scripts/teamnames.py rekent het duel gewoon door. 'Celta B' / 'Celta Vigo II' "
                      "is er in dezelfde beweging bij gezet, want dat is dezelfde vorm in dezelfde "
                      "competitie. Negen van negen duels hebben nu een schoten-xG-kans."),
    "poort_5": ("niet meetbaar (meetstand) — één methode, dus geen bevestiging door een tweede. De "
                "splitsmethode staat ernaast gelogd en wijst op deze rij DEZELFDE kant op, maar "
                "sterker; ze telt niet mee voor de selectie."),
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 403, dus geen contextblok",
    "poorten_6_8_9": ("niet toegepast: de backtest van 6 dec waartegen deze reeks wordt gelegd "
                      "selecteerde op dezelfde vier regels zonder die remmen."),
    "afwijking_pinnacle_rangorde": top_pin,
    "afwijking_pinnacle_gemiddeld_pp": round(pin_gem, 2),
    "let_op_de_bet": (
        "Stockport County – Burton Albion is met +15,44 pp de GROOTSTE afwijking van Pinnacle van "
        "de hele dag, en de afwijking wijst de kant op waar par. 6e de methode scheef meet: de "
        "schoten-xG geeft Stockport 59,4% waar de margevrije Pinnacle-prijs op 74,8% uitkomt, dus "
        "het model onderschat de favoriet met ruim vijftien punten en de bet staat op een handicap "
        "aan de ZWAKKERE kant. Dat is dezelfde samenval die Run A vanochtend op alle acht zijn "
        "meetrijen zag en die de leeswijzer van par. 5f beschrijft. Het is geen reden om de bet "
        "tegen te houden — de meetstand selecteert op vier regels en poort 8 hoort daar met opzet "
        "niet bij — maar het is wél de reden om hem als High risico te lezen."),
}

evs = sorted((d["beste_ev"] for d in pjd.values() if d["beste_ev"] is not None), reverse=True)
state["prijsjacht"] = {
    "actief": True, "sinds": "2026-12-16", "dag_nummer": 18,
    "besluit": "gebruiker, 16 dec 2026 (par. 3 Meetstand, regel 10-18)",
    "echte_bets_sinds": "2026-12-17 (regel 14)",
    "boek": "unibet_nl (de enige Nederlandse bookmaker van de gebruiker in The Odds API)",
    "min_ev": prijsjacht.MIN_EV,
    "odds_captured_at": BETS["captured_at"],
    "duels_met_prijzen": len(pjd),
    "duels_met_pinnacle": sum(1 for r in pjd.values() if r["pinnacle"]),
    "duels_met_unibet_nl": sum(1 for r in pjd.values() if r["unibet"]),
    "signalen": len(sigs["best"]), "bets": len(BETS["prijs_picks"]),
    "schaduwrijen": len(BETS["prijs_schaduw"]),
    "inzet_per_bet_eur": 1, "inzet_per_bet_eenheden": 1,
    "beste_ev": evs[0] if evs else None,
    "bets_detail": [{"id": p["id"], "match": f"{p['home']} – {p['away']}", "market": p["market"],
                     "selection": p["selection"], "odds": p["odds"], "ev": p["ev"],
                     "bron_eerlijk": p["bron_eerlijk"], "inzet_eur": 1}
                    for p in BETS["prijs_picks"]],
    "ev_verdeling": {"boven_2pct": sum(1 for e in evs if e >= 0.02),
                     "tussen_0_en_2pct": sum(1 for e in evs if 0 <= e < 0.02),
                     "onder_0": sum(1 for e in evs if e < 0),
                     "hoogste": evs[0] if evs else None, "laagste": evs[-1] if evs else None},
    "ev_per_duel": [{"match": f"{r['home']} – {r['away']}", "competition": r["comp"],
                     "beste_ev": r["beste_ev"], "beste_selectie": r["beste_sel"],
                     "unibet_markten": r["unibet_markten"], "boeken": r["boeken"]}
                    for r in sorted(pjd.values(), key=lambda r: -(r["beste_ev"] or -9))],
    "waarom": ("Twee signalen op negen duels, allebei in de Segunda División en allebei 1X2 — het "
               "gelijkspel bij Granada – Almería (+6,57%) en de uitzege van Sabadell bij Girona "
               "(+5,35%). Allebei worden ze een bet: BETS_PER_RUN (3) bindt niet. De rest van de "
               "dag staat er ruim onder; na de twee is de hoogste +0,76% en de laagste −20,76%. "
               "Unibet NL noteert acht van de negen duels (veertig uitkomsten met een eerlijke "
               "prijs ernaast); het negende is Eibar – Real Sociedad II."),
    "per_competitie": pj["per_comp"],
    "clusterzin": ("Betcity, Hommerson en Oranje Casino lopen meestal gelijk met Unibet; bij "
                   "Holland Casino, bet365, Circus en Toto zelf kijken (waarneming van de "
                   "gebruiker, regel 11)."),
}

state["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 403 (Cloudflare-botcontrole)",
    "sinds": "2026-12-02",
    "dagen_op_rij": 32,
    "gevolg": ("geen xG, geen context (poort 7 niet meetbaar), geen uitslagen via Fotmob, geen "
               "fixtures en geen marktvorm (scripts/marketform.py leest Fotmob) en geen "
               "voorbeschouwingsblok (par. 6b-5i, scripts/preview.py); par. 3 Meetstand is daarop "
               "het antwoord"),
    "idcheck": ("33 van de 33 id's geeft HTTP 403 op /api/data/leagues, voor zowel 2025/2026 als "
                "2025. Eén bron die dicht staat, niet 33 kapotte id's: een fout id geeft 32 keer "
                "een bruikbare stand en één keer een lege, en dit geeft 33 keer exact dezelfde "
                "HTTP-fout."),
    "understat": "niet gemeten — geen van de vijf competities die die bron dekt staat op deze runlijst",
    "fixtures_deze_run": (
        "drie bronnen en ze zijn het over alle zeventien competities eens. ESPN site-API: negen "
        "duels in het venster over vijftien werkende codes; cro.1 en hun.1 geven HTTP 400 en zijn "
        "niet geraden. The Odds API /events (0 credits, twaalf sportkeys): dezelfde negen, en voor "
        "elke stille competitie een eerstvolgende speeldatum. BetExplorer /fixtures/ voor de vijf "
        "zonder sportkey: alle vijf HTTP 200 met samen 176 gedateerde cellen en nul op de rundag."),
    "betexplorer_nul_is_gemeten": (
        "LET OP, bevinding van deze run. betexplorer.fetch_league_fixtures gaf voor CZE, CRO en HUN "
        "nul RIJEN terwijl die pagina's leven (161 kB, 157 kB en 155 kB met 49, 20 en 30 gedateerde "
        "cellen). Dat is geen storing: die functie geeft rijen mét 1X2-odds terug, en deze drie "
        "hervatten pas op 19 en 30 januari, waar de boeken nog geen prijzen voor hebben gezet. Het "
        "is wél precies de stille faalvorm waar run-b.md voor waarschuwt — nul rijen is niet te "
        "onderscheiden van een dode bron. De datumcellen zijn daarom rechtstreeks gelezen "
        "(tmp-run/rb_jan02_bx2.py) en die geven hetzelfde antwoord op de enige vraag van Stage 1. "
        "Voor CRO en HUN is dit de ENIGE werkende bron, want ESPN geeft daar HTTP 400 en er is "
        "geen sportkey."),
    "uitslagen_deze_run": (
        "niets af te wikkelen. De zes openstaande picks zijn alle zes van Run A van vanochtend en "
        "trappen vanmiddag en vanavond pas af; de vijf openstaande schaduwrijen eveneens. Er stond "
        "niets ouders open — Run A heeft de drie picks van 1 januari vanochtend afgewikkeld."),
}

comps = {}
for naam in RUNLIST:
    rows = rl["per_comp"].get(naam, [])
    if not rows:
        dat, waarom = HERVAT.get(naam, (None, ""))
        e = ev2.get(naam)
        note = ("niets in het inzetvenster [08:00 NL 2 jan, 08:00 NL 3 jan). "
                + (f"Eerstvolgende speelronde {dat} — {waarom}." if dat else ""))
        comps[naam] = {"status": "GEEN WEDSTRIJD", "matches": [], "note": note, "hervat": dat,
                       "odds_api_events_totaal": (e.get("totaal") if isinstance(e, dict) else e),
                       "betexplorer_cellen": bx2.get(naam, {}).get("datumcellen")}
        continue
    matches = []
    for r in rows:
        key = f"{naam}|{r['home']} – {r['away']}"
        mkey = f"{r['home']}|{r['away']}"
        prec = probs.get(key)
        d = sel["per_duel"].get(key)
        dg = pjd.get(mkey)
        pr = pinr.get(f"{r['home']} – {r['away']}")
        abet = ANALYSE.get(mkey)
        pbet = PRIJS.get(mkey) or _prijsbet_voor(r["home"], r["away"], r["kickoff_utc"])
        if dg is None:
            kand = [v for v in pjd.values() if v.get("kickoff_nl") == r["kickoff_nl"]
                    and max(_sim(r["home"], v["home"]), _sim(r["away"], v["away"])) >= 0.60]
            dg = kand[0] if len(kand) == 1 else None
        m = {"competition": naam, "match": f"{r['home']} – {r['away']}",
             "home": r["home"], "away": r["away"],
             "kickoff_utc": r["kickoff_utc"], "kickoff_nl": r["kickoff_nl"],
             "fixture_bron": "ESPN site-API + The Odds API /events",
             "bet": bool(abet or pbet),
             "pick_id": [p["id"] for p in (abet, pbet) if p] or None,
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
                                     "bet": bool(pbet),
                                     "reden": ("gepubliceerd als bet (regel 14)" if pbet
                                               else "onder de lat van 2,0%")}
                                    if dg else None),
             "analysebet": ({"id": abet["id"], "market": abet["market"], "selection": abet["selection"],
                             "odds": abet["odds"], "my_prob": abet["my_prob"],
                             "edge_pp": abet["edge_pp"], "inzet_eur": 1} if abet else None),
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
            delen = []
            if abet:
                delen.append(
                    f"BET (analyse, par. 3 'Vanaf 1 januari 2027'): {abet['market']} "
                    f"{abet['selection']} @{abet['odds']:.4f} ({abet['odds_source']}), eigen kans "
                    f"{abet['my_prob']*100:.1f}% tegen {abet['implied_prob']*100:.1f}% van de markt, "
                    f"+{abet['edge_pp']:.2f} pp. Hoogste selection_score van de "
                    f"{len(d['boven_de_lat'])} selectie(s) van dit duel boven de meetlat van "
                    f"{meetstand.LAT_PP} pp (regel 4). Inzet 1 eenheid (EUR 1).")
            if pbet:
                delen.append(
                    f"BET (prijsjacht, regel 14): {pbet['market']} {pbet['selection']} "
                    f"@{pbet['odds']:.2f} bij Unibet NL, +{pbet['ev']*100:.2f}% boven de eerlijke "
                    f"prijs van {pbet['bron_eerlijk']}. Inzet 1 eenheid (EUR 1).")
            if not delen:
                delen.append(
                    f"GEEN BET: de sterkste van {d['n_selecties']} selecties is "
                    f"{d['beste']['market_base']} {d['beste']['selection']} "
                    f"@{d['beste']['odds']:.4f} op +{d['beste']['edge_pp']:.2f} pp, onder de "
                    f"meetlat van {meetstand.LAT_PP} pp"
                    + (f"; het beste prijsjachtsignaal staat op "
                       f"{dg['beste_ev']*100:+.2f}%, onder de lat van 2,0%."
                       if dg and dg.get("beste_ev") is not None else "."))
            elif not pbet and dg and dg.get("beste_ev") is not None:
                delen.append(
                    f"Het prijsjachtspoor publiceert hier niets: het beste Unibet NL-signaal staat "
                    f"op {dg['beste_ev']*100:+.2f}%, onder de lat van 2,0%.")
            elif not abet and d:
                delen.append(
                    f"Het analysespoor publiceert hier niets: de sterkste van {d['n_selecties']} "
                    f"selecties staat op +{d['beste']['edge_pp']:.2f} pp, onder de meetlat van "
                    f"{meetstand.LAT_PP} pp.")
            m["reason"] = " ".join(x for x in delen if x)
            if pr and pr.get("pinnacle_odds") and prec and prec.get("xg_proxy") and prec.get("split"):
                mk = calibration.devig(tuple(pr["pinnacle_odds"]))
                m["calibration"] = {
                    "market": [round(x, 5) for x in mk],
                    "p_xg_schoten": [prec["xg_proxy"]["home"], prec["xg_proxy"]["draw"], prec["xg_proxy"]["away"]],
                    "p_split": [prec["split"]["home"], prec["split"]["draw"], prec["split"]["away"]],
                    "bron_markt": "Pinnacle via The Odds API, de-vigd (par. 6e)",
                    "let_op": ("p_xg ONTBREEKT met opzet: Fotmob geeft 403, dus de gewone "
                               "xG-methode is deze run niet gedraaid. p_xg_schoten is de "
                               "meetstandmethode en een andere populatie."),
                }
        matches.append(m)
    n_door = sum(1 for mm in matches if mm.get("all_candidates"))
    n_abet = sum(1 for mm in matches if mm.get("analysebet"))
    n_pbet = sum(1 for mm in matches if mm.get("prijsjacht_signaal") and mm["prijsjacht_signaal"]["bet"])
    comps[naam] = {"status": "GEANALYSEERD", "matches": matches,
                   "note": (f"{len(matches)} duel(s), alle {n_door} doorgerekend op schoten-xG; "
                            f"{n_abet} analysebet(s), {n_pbet} prijsjachtbet(s). "
                            f"Prijsbron: The Odds API bulk (h2h+spreads+totals, regio eu); "
                            f"Pinnacle apart de-vigd voor stap 2 en het kalibratieblok.")}
state["competitions"] = comps

state["credits"] = {
    "markten_gekocht": {"h2h": 3, "spreads": 3, "totals": 3, "btts": 0,
                        "double_chance": "uit de ±0.5-lijn van spreads"},
    "uitgegeven": 9,
    "waaraan": ("3 bulk-aanroepen (h2h+spreads+totals, regio eu) à 3 credits voor de prijzen van de "
                "drie competities met duels. Stage 0 kostte niets: er stond geen pick en geen "
                "gemarkeerde schaduwrij zonder slotkoers open. football-data.co.uk, de ESPN "
                "site-API, BetExplorer en de /events-route van The Odds API kosten niets."),
    "verspild": 0,
    "over": 19922, "plafond": 400, "plafond_bereikt": False,
    "maandtegoed": ("per 1 januari teruggezet naar 20.000 (par. 3 Meetstand punt 5 en punt 7); "
                    "stand na Run A van vanochtend was 19.931."),
    "marktbalans": ("geslaagd op alle drie de competities: elk kreeg in dezelfde bulk-aanroep een "
                    "doelpuntenmarkt (totals) én drie uitkomstmarkten (h2h plus de 0.0- en "
                    "±0.5-lijn uit spreads). Drie van drie."),
    "niet_gekocht": {"BTTS": ("niet opgevraagd — 2 credits per duel (18 voor deze dag) en geen van "
                              "beide sporen selecteert op BTTS (par. 1a stap 2)")},
}

state["selectie_5b"] = {
    "kandidaten": sum(v["n_selecties"] for v in sel["per_duel"].values()),
    "boven_drempel": 0,
    "gepubliceerd": len(BETS["analyse_picks"]) + len(BETS["prijs_picks"]),
    "boven_de_meetlat": len(boven),
    "duels_boven_de_meetlat": sum(1 for v in sel["per_duel"].values() if v["boven_de_lat"]),
    "gemarkeerd_voor_slotkoers": 0,
    "prijsjachtsignalen": len(sigs["best"]),
    "reden": ("Drie bets uit twee sporen, op drie verschillende duels. Het analysespoor geeft er "
              "één: van 109 selecties in de koersband haalt er precies één de meetlat van 12,0 pp "
              "(Burton Albion +1,5 op +15,91 pp), en die wordt de bet. Het prijsjachtspoor geeft er "
              "twee: Granada – Almería gelijkspel (+6,57%) en Sabadell uit bij Girona (+5,35%), "
              "allebei boven de lat van 2,0%. De drempels van par. 0 (8,0 / 16,0 pp) binden vandaag "
              "nergens, want ze horen bij het oude modelspoor dat onder de meetstand niets "
              "publiceert."),
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("weggeschreven:", STATE)
for naam, c in comps.items():
    print(f"  {c['status']:22s} {naam:30s} {len(c['matches'])} duel(s)")
