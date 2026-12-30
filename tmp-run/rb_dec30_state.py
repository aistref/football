#!/usr/bin/env python3
"""Run B 30 dec 2026 — het voortgangs-/run-state-bestand.

Nul duels in het inzetvenster over de hele runlijst van zeventien competities.
Elke competitie krijgt GEEN WEDSTRIJD met de bron die de nul bevestigt en de
eerstvolgende speeldag erbij, zodat de nul een meting is en geen leegte.
"""
import json, sys
from datetime import date, datetime, timezone
sys.path.insert(0, "/home/user/football")
from scripts.progress import load_or_start, mark, save

DAY = date(2026, 12, 30)
ROOT = "/home/user/football"

events = json.load(open(f"{ROOT}/tmp-run/rb_dec30_events.json"))["events"]
pos = json.load(open(f"{ROOT}/tmp-run/rb_dec30_poscheck.json"))
bx2 = json.load(open(f"{ROOT}/tmp-run/rb_dec30_bx2.json"))
hervat_pg = json.load(open(f"{ROOT}/tmp-run/rb_dec30_hervat.json"))

# hervattingsdatum per competitie, elk vandaag zelf gemeten
HERVAT = {
    "Czech First League (CZE)": ("2027-01-30", "BetExplorer chance-liga: 0 fixturerijen, eerstvolgende datum 30.01.2027"),
    "Greek Super League (GRE)": ("2027-01-09", "BetExplorer super-league: eerstvolgende datum 09.01.2027; sportkey vandaag niet actief"),
    "Eliteserien (NOR)": ("2027-03-13", "BetExplorer eliteserien: eerstvolgende datum 13.03.2027 — seizoen op kalenderjaar, winterstop"),
    "Allsvenskan (SWE)": ("2027-04-04", "BetExplorer allsvenskan: eerstvolgende datum 04.04.2027 — seizoen op kalenderjaar, winterstop"),
    "Croatian HNL (CRO)": ("2027-01-19", "BetExplorer hnl: 0 fixturerijen, eerstvolgende datum 19.01.2027"),
    "Hungarian NB I (HUN)": ("2027-01-30", "BetExplorer nb-i: 0 fixturerijen, eerstvolgende datum 30.01.2027"),
    "Romanian SuperLiga (ROU)": ("2027-01-15", "BetExplorer superliga: 7 fixturerijen, geen vandaag, eerste 15.01.2027"),
    "Segunda División (ESP)": ("2027-01-02", "The Odds API /events: 11 komende events, eerste 2027-01-02T13:00Z; ESPN esp.2 geeft 4 duels op 2 jan"),
    "Serie B (ITA)": ("2027-01-09", "The Odds API /events: 10 komende events, eerste 2027-01-09T14:00Z"),
    "2. Bundesliga (GER)": ("2027-01-15", "The Odds API /events: 8 komende events, eerste 2027-01-15T17:30Z"),
    "Swiss Super League (SUI)": ("2027-01-16", "The Odds API /events: 6 komende events, eerste 2027-01-16T17:00Z"),
    "Austrian Bundesliga (AUT)": ("2027-01-22", "The Odds API /events: 6 komende events, eerste 2027-01-22T18:30Z"),
    "Keuken Kampioen Divisie (NED)": ("2027-01-08", "BetExplorer eerste-divisie: 10 fixturerijen, geen vandaag, eerste 08.01.2027"),
    "English League One (ENG)": ("2027-01-01", "The Odds API /events: 12 komende events, eerste 2027-01-01T15:00Z; ESPN eng.3 geeft 9 duels op 1 jan en 3 op 2 jan"),
    "English League Two (ENG)": ("2027-01-01", "The Odds API /events: 12 komende events, eerste 2027-01-01T15:00Z; ESPN eng.4 geeft 10 duels op 1 jan en 2 op 2 jan"),
    "MLS (USA)": ("2027-02-20", "BetExplorer mls: eerstvolgende datum 20.02.2027 — seizoen op kalenderjaar, winterstop; sportkey vandaag niet actief"),
    "Série A (BRA)": ("2027-01-27", "BetExplorer serie-a: eerstvolgende datum 27.01.2027 — seizoen op kalenderjaar, winterstop; sportkey vandaag niet actief"),
}
ESPN_CODE = {
    "Czech First League (CZE)": "cze.1", "Greek Super League (GRE)": "gre.1",
    "Eliteserien (NOR)": "nor.1", "Allsvenskan (SWE)": "swe.1",
    "Croatian HNL (CRO)": "cro.1 (HTTP 400 — ESPN kent deze code niet)",
    "Hungarian NB I (HUN)": "hun.1 (HTTP 400 — ESPN kent deze code niet)",
    "Romanian SuperLiga (ROU)": "rou.1", "Segunda División (ESP)": "esp.2",
    "Serie B (ITA)": "ita.2", "2. Bundesliga (GER)": "ger.2",
    "Swiss Super League (SUI)": "sui.1", "Austrian Bundesliga (AUT)": "aut.1",
    "Keuken Kampioen Divisie (NED)": "ned.2", "English League One (ENG)": "eng.3",
    "English League Two (ENG)": "eng.4", "MLS (USA)": "usa.1", "Série A (BRA)": "bra.1",
}

st = load_or_start("b", DAY)
st["run"], st["date"] = "B", DAY.isoformat()

for comp, (hervat, bewijs) in HERVAT.items():
    code = ESPN_CODE[comp]
    espn = pos.get(code.split()[0])
    ev = events.get(comp)
    bronnen = {
        "espn_daglijst": {"code": code,
                          "30dec": (espn or {}).get("30dec") if isinstance(espn, dict) else None,
                          "31dec": (espn or {}).get("31dec") if isinstance(espn, dict) else None,
                          "eerstvolgende_in_de_proef": None if not isinstance(espn, dict) else
                              next((d for d in ("1jan", "2jan", "3jan") if (espn.get(d) or 0) > 0), None)},
        "the_odds_api_events": (ev if isinstance(ev, dict) else {"reden": ev}),
    }
    if comp in bx2:
        b = bx2[comp]
        bronnen["betexplorer"] = {"url": b["url"], "final_url": b["final_url"],
                                  "redirect_naar_homepage": b["redirect_naar_homepage"],
                                  "fixturerijen": b["fixturerijen"], "vandaag": b.get("vandaag"),
                                  "eerstvolgende_datum": b["eerstvolgende_datum_op_pagina"]}
    elif comp in hervat_pg:
        bronnen["betexplorer"] = hervat_pg[comp]
    st.setdefault("competitions", {})
    mark(st, comp, {
        "status": "GEEN WEDSTRIJD",
        "matches": [],
        "note": f"niets in het inzetvenster [08:00 NL 30 dec, 08:00 NL 31 dec) — hervat {hervat}, "
                f"vandaag zelf gemeten: {bewijs}",
        "hervat": hervat,
        "bronnen": bronnen,
        "markets_checked": {},
    })

st["parameters"] = {
    "MAX_DEEP_ANALYSES": 40, "MAX_SHORTLIST": 2,
    "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
    "MIN_ODDS": 1.30, "MAX_ODDS": 6.00, "dagsoort": "woensdag",
    "meetstand_LAT_PP": 12.0, "meetstand_MAX_METEN_PER_RUN": 3,
    "prijsjacht_MIN_EV": 0.02, "prijsjacht_MAX_METEN_PER_RUN": 8,
    "prijsjacht_BETS_PER_RUN": 3, "prijsjacht_MAX_UUR": 36,
    "opmerking": "Geen enkele parameter bindt vandaag. Nul duels in het inzetvenster, dus "
                 "niets gerangschikt (MAX_DEEP_ANALYSES), niets afgewogen (de latten) en niets "
                 "gepubliceerd (MAX_SHORTLIST). Alle zeventien competities liggen stil.",
}
st["meetstand"] = {
    "actief": True, "sinds": "2026-12-07", "dag_nummer": 24,
    "besluit": "gebruiker, 6 dec 2026 (§3 'Meetstand'); loopt t/m 31 dec 2026 (besluit 27 dec)",
    "methode_selecteert": "schoten-xG op football-data.co.uk (meetstand.xg_proxy_probs, uitweg c)",
    "methode_gelogd": "splitsmethode (meetstand.split_probs, uitweg b) — telt niet mee voor de selectie",
    "lat_pp": 12.0, "geen_kalender": True,
    "in_picks_jsonl": 0, "duels_doorgerekend": 0, "rijen_boven_de_lat": 0,
    "gemarkeerd_voor_slotkoers": 0,
    "reeks_schoten_xg_met_slotkoers": 39, "reeks_schoten_xg_clv": -0.014,
    "einddatum": "2026-12-31",
    "vraag_terug_op": "2027-01-01 (besluit 27 dec 2026, §3 Meetstand punt 8) — niet eerder stellen",
}
st["prijsjacht"] = {
    "actief": True, "sinds": "2026-12-16", "dag_nummer": 15,
    "besluit": "gebruiker, 16 dec 2026 (§3 Meetstand, regel 10-18)",
    "echte_bets_sinds": "2026-12-17 (regel 14)",
    "boek": "unibet_nl (de enige Nederlandse bookmaker van de gebruiker in The Odds API)",
    "min_ev": 0.02, "geen_kalender": True, "odds_captured_at": None,
    "duels_met_prijzen": 0, "duels_met_pinnacle": 0, "duels_met_unibet_nl": 0,
    "signalen": 0, "bets": 0,
    "bets_run_a_vandaag": 3,
    "dagplafond": "6 bets per dag over Run A en B (regel 15); Run A gebruikte er 3, Run B 0 "
                  "omdat er geen duel was",
    "stand_echte_bets": {
        "bets": 19, "open": 3, "afgewikkeld": 16, "won": 6, "lost": 10, "void": 0,
        "eenheden": 5.40, "euro": 27.00, "roi_pct": 33.8,
        "clv_pinnacle": 0.044, "clv_t": 1.81, "clv_n": 16,
        "stopregel": "16 van de 30 afgewikkelde picks met slotkoers — nog niet voorleggen (regel 18)",
        "verliesgrens": "-50 eenheden (-EUR 250); stand +5,40, dus 55,40 eenheden te gaan",
    },
}
st["fixturecontrole"] = {
    "bronnen": 3,
    "positieve_controle": {
        "waarom": "Een nul over de hele runlijst moet onderscheidbaar zijn van een omgevallen bron.",
        "espn_eng1_30dec": pos.get("eng.1"), "espn_sco1_30dec": pos.get("sco.1"),
        "espn_por1_30dec": pos.get("por.1"),
        "conclusie": "Dezelfde ESPN site-API die voor de Run B-codes nul geeft, geeft op "
                     "dezelfde dag 7 + 6 + 1 duels voor de drie competities die Run B vanochtend "
                     "wél doorrekende. De bron antwoordt dus; de nul is gemeten.",
    },
    "the_odds_api_events": {"sportkeys": 12, "komende_events": 65, "in_venster": 0, "credits": 0,
                            "opmerking": "Vijf competities hebben geen sportkey (CZE, CRO, HUN, ROU, "
                                         "KKD); daar is BetExplorer de enige bron."},
    "betexplorer": {"competities": 5, "in_venster": 0,
                    "opmerking": "Alleen voor de vijf zonder sportkey, met de bevestigde slugs uit "
                                 "KNOWN_LEAGUE_URLS. Zie `eigen_fout_hersteld`."},
    "espn_daglijst": {"30dec": 0, "31dec": 0, "29dec": 24, "1jan": 19, "2jan": 9,
                      "opmerking": "Per code gemeten over zes dagen. Dezelfde 15 codes gaven op "
                                   "29 dec 24 duels (eng.3=12, eng.4=12) en geven op 1 jan er 19. "
                                   "De nul van 30 en 31 dec ligt daar precies tussenin."},
    "eigen_fout_hersteld":
        "De eerste BetExplorer-ronde gebruikte GERADEN slugs voor CZE (czech-republic/1-liga) en "
        "ROU (romania/liga-1). Allebei leiden ze naar de homepage: HTTP 200, 292.031 bytes, "
        "final_url https://www.betexplorer.com/, nul fixturerijen en nul datums. Dat leest als "
        "'geen wedstrijden' terwijl er niets is gemeten — de stille faalvorm die coverage.json bij "
        "deze bron met zoveel woorden beschrijft ('een verkeerde slug geeft HTTP 200 met 0 rijen en "
        "faalt dus STIL'). Opnieuw gemeten met de bevestigde slugs uit betexplorer.KNOWN_LEAGUE_URLS "
        "(czech-republic/chance-liga, romania/superliga): CZE 127.005 bytes met 30.01.2027, ROU "
        "130.939 bytes met 7 fixturerijen vanaf 15.01.2027. De uitkomst voor vandaag verandert niet "
        "(beide liggen stil), maar hij is nu gemeten in plaats van aangenomen.",
}
st["selectie_5b"] = {
    "kandidaten": 0, "boven_drempel": 0, "gepubliceerd": 0,
    "boven_de_meetlat": 0, "duels_boven_de_meetlat": 0,
    "gemarkeerd_voor_slotkoers": 0, "prijsjachtsignalen": 0,
    "reden": "Nul bets, en niet omdat een lat of een poort het antwoord gaf maar omdat er niets "
             "was om af te wegen. De rangorde van §5b heeft nul rijen.",
}
st["afwikkeling"] = {
    "picks_afgewikkeld": 0, "picks_open_voor_deze_run": 0, "schaduwrijen_afgewikkeld": 0,
    "rijen": [], "slotkoersen_vastgelegd": 0,
    "opmerking": "ledger.py open gaf drie prijsjachtpicks van Run A van vanochtend en shadow.py open "
                 "vijf meetrijen van diezelfde run, alle acht met een aftrap die nog 16 tot 17 uur in "
                 "de toekomst ligt — dus niets afwikkelbaar (§0). closing.py capture gaf voor beide "
                 "sporen 0 rijen zonder slotkoers. Run A heeft de picks van 29 dec vanochtend al "
                 "afgewikkeld.",
}
st["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 403 — vandaag opnieuw gemeten met idcheck.py",
    "sinds": "2026-12-02", "dagen_op_rij": 29,
    "gevolg_deze_run": "Nihil. Nul duels in het inzetvenster, dus niets door te rekenen waarvoor xG, "
                       "context of marktvorm nodig was, en niets af te wikkelen waarvoor een uitslag "
                       "nodig was.",
    "understat": "niet opnieuw gemeten — geen van de vijf competities die Understat dekt staat op de "
                 "Run B-runlijst, dus de bron had vandaag hoe dan ook niets kunnen bijdragen. Run A "
                 "mat hem vanochtend en vond hem onveranderd stuk.",
    "idcheck": "33 van de 33 id's geeft FotmobError: HTTP 403 op /api/data/leagues, voor beide "
               "seizoensnotaties. Dat is één bron die dicht staat en niet 33 kapotte id's: een fout "
               "id geeft 32 keer OK en één keer een lege stand. Afsluitcode 0, dus geen blokkade "
               "volgens run-b.md.",
}
st["logboeken"] = {
    "calibration": {"toegevoegd": 0, "afgewikkeld": 0, "totaal": 11367, "compleet": 11217, "open": 150},
    "ctxlog": {"toegevoegd": 0, "afgewikkeld": 0, "totaal": 2876, "open": 6},
    "shadow_collect": "geen nieuwe kandidaten",
    "toplist": "top 2, beide lijsten leeg (geen enkele doorgerekende selectie)",
    "fitted_through": "2026-12-01",
    "fitted_through_waarom":
        "Niet een overgeslagen `calibration.py settle` — die is vanochtend door Run A gedraaid (123 "
        "waarnemingen) en vandaag door deze run opnieuw (0 over). `recalibrate.observations` fit op "
        "`p_mean`, en dat veld is het gemiddelde van de twee §1-methodes; sinds 2 dec schrijft de "
        "meetstand `p_xg_schoten` en `p_split` weg en geen `p_mean`, omdat de xG-methode geen invoer "
        "heeft. Gemeten: van de 123 rijen van 29 dec heeft er 0 een `p_mean`, van de 57 rijen van "
        "1 dec alle 57. `fitted_through` kan dus niet vooruit zolang de meetstand loopt. Bekend sinds "
        "20 dec; geen actiepunt.",
}
st["credits"] = {
    "markten_gekocht": {"h2h": 0, "spreads": 0, "totals": 0, "btts": 0},
    "uitgegeven": 0,
    "waaraan": "Nul. Geen bulk-aanroep (nul duels), geen /scores (niets af te wikkelen) en geen "
               "slotkoers (geen pick en geen gemarkeerde schaduwrij zonder closing-blok). De "
               "/events-route over 12 sportkeys kost 0 credits; BetExplorer en ESPN kosten niets.",
    "stand_begin": 5892, "stand_eind": 5892,
}
save(st)
print("competities:", len(st["competitions"]))
print("GEEN WEDSTRIJD:", sum(1 for v in st["competitions"].values() if v["status"] == "GEEN WEDSTRIJD"))
print("geschreven naar data/run-state/2026-12-30-run-b.json")
