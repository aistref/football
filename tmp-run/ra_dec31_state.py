"""Stage 6 — het voortgangsbestand van Run A, 31 dec 2026.
NUL duels in het inzetvenster: oudejaarsdag. Meetstand dag 25 (laatste dag van de meting
volgens het besluit van 27 dec); prijsjacht dag 16."""
import sys; sys.path.insert(0, "/home/user/football")
import json
from datetime import date
from scripts import cups, meetstand, prijsjacht, ranking

DAY = date(2026, 12, 31)
STATE = f"data/run-state/{DAY}-run-a.json"

rl = json.load(open("tmp-run/ra_dec31_runlist.json"))
ev = json.load(open("tmp-run/ra_dec31_events.json"))["per_comp"]
bx = json.load(open("tmp-run/ra_dec31_betexplorer.json"))["per_comp"]
nabij = json.load(open("tmp-run/ra_dec31_nabij_venster.json"))

RUNLIST = [
    "Premier League (ENG)", "Serie A (ITA)", "La Liga (ESP)", "Bundesliga (GER)", "Ligue 1 (FRA)",
    "Championship (ENG)", "Eredivisie (NED)", "Primeira Liga (POR)", "Belgian Pro League (BEL)",
    "Süper Lig (TUR)", "Scottish Premiership (SCO)", "Danish Superliga (DEN)", "Ekstraklasa (POL)",
    "UEFA Champions League", "UEFA Europa League", "UEFA Conference League",
    "FA Cup (ENG)", "Coppa Italia (ITA)", "KNVB Beker (NED)", "DFB Pokal (GER)",
    "Copa del Rey (ESP)", "League Cup (ENG)",
]
mee, buiten = cups.filter_runlist({k: 0 for k in RUNLIST}, DAY)

state = json.load(open(STATE))
state["parameters"] = {
    "MAX_DEEP_ANALYSES": ranking.max_deep_analyses(DAY),
    "MAX_SHORTLIST": ranking.max_shortlist(DAY),
    "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
    "MIN_ODDS": 1.30, "MAX_ODDS": 6.00, "dagsoort": "donderdag",
    "meetstand_LAT_PP": meetstand.LAT_PP,
    "meetstand_MAX_METEN_PER_RUN": meetstand.MAX_METEN_PER_RUN,
    "prijsjacht_MIN_EV": prijsjacht.MIN_EV,
    "prijsjacht_MAX_METEN_PER_RUN": prijsjacht.MAX_METEN_PER_RUN,
    "prijsjacht_BETS_PER_RUN": prijsjacht.BETS_PER_RUN,
    "prijsjacht_MAX_UUR": prijsjacht.MAX_UUR,
    "opmerking": "GEEN ENKELE parameter bindt vandaag, en dat is deze keer niet een kwestie van "
                 "ruimte maar van een lege invoer: er staat nul duel in het inzetvenster. "
                 "MAX_DEEP_ANALYSES (40 op donderdag) kapt niets af omdat er niets te "
                 "rangschikken valt; meetstand_LAT_PP en prijsjacht_MIN_EV hebben geen selectie "
                 "om tegen te leggen. Nul bets is hier dus geen uitkomst van een poort maar van "
                 "de kalender.",
}

state["dekking"] = {
    "duels_in_het_venster": 0,
    "inzetvenster": "[08:00 NL 31 dec 2026, 08:00 NL 1 jan 2027)",
    "oorzaak": "oudejaarsdag — geen van de 22 competities van de Run A-runlijst speelt binnen het "
               "inzetvenster. De Engelse en Schotse ronden liggen op 1 januari, en de grote "
               "continentale competities hervatten in de eerste week van januari.",
    "poort_5": "niet meetbaar (meetstand) — en vandaag sowieso niet van toepassing: geen duel",
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 403, dus geen contextblok",
}

state["nul_is_gemeten"] = {
    "regel": "een nul moet gemeten zijn en geen vacuüm; drie bronnen, alle drie met een positieve "
             "controle op dezelfde dag en dezelfde route",
    "espn_site_api": {
        "codes_geprobeerd": 22, "http_400": ["Ekstraklasa (POL) — pol.1, onveranderd"],
        "duels_in_het_venster": 0,
        "positieve_controle": "eng.1 gaf 1 duel en eng.2 twaalf op de daglijst van 1 januari; "
                              "beide buiten het venster. De route antwoordt dus met inhoud.",
    },
    "the_odds_api_events": {
        "kosten_credits": 0, "competities_geprobeerd": 22,
        "zonder_sportkey": ["KNVB Beker (NED)"],
        "events_totaal": sum(v.get("events_totaal", 0) for v in ev.values()),
        "duels_in_het_venster": 0,
        "positieve_controle": "21 van de 22 competities gaven een niet-lege lijst komende events "
                              "(209 in totaal), geen enkele met een aftrap binnen het venster. "
                              "Vier competities gaven nul komende events: Danish Superliga, "
                              "Ekstraklasa, UEFA Conference League en Coppa Italia.",
    },
    "betexplorer": {
        "pagina_s_geprobeerd": 7, "zonder_slug": ["Primeira Liga (POR)"],
        "fixturerijen": sum(v.get("rijen", 0) for v in bx.values() if isinstance(v, dict)),
        "duels_in_het_venster": 0,
        "positieve_controle": "zes fixturepagina's gaven samen 86 rijen (PL 19, Championship 12, "
                              "Scottish Premiership 6, Serie A 20, La Liga 20, Eredivisie 9); "
                              "geen enkele rij valt binnen het venster.",
        "rem_13_dec_2026": "op het aftrapmoment gefilterd en niet op het label 'Today', want dat "
                           "is de kalenderdag en niet het inzetvenster.",
    },
    "conclusie": "drie onafhankelijke bronnen, drie keer nul, en alle drie met inhoud in dezelfde "
                 "aanroep. De nul is gemeten.",
}

state["buiten_het_venster"] = {
    "aantal": len(nabij),
    "waar": "alle dertien op de daglijst van 1 januari 2027, na het sluiten van het venster om "
            "08:00 NL. Ze horen bij de run van 1 januari — geen gat en geen afkapping.",
    "duels": [{"competition": r["comp"], "match": f"{r['home']} – {r['away']}",
               "kickoff_nl": r["kickoff_nl"]} for r in nabij],
}

state["meetstand"] = {
    "actief": True, "sinds": "2026-12-07", "dag_nummer": 25,
    "besluit": "gebruiker, 6 dec 2026 (par. 3 'Meetstand'); loopt t/m 31 dec 2026 (besluit 27 dec)",
    "laatste_dag_van_de_meting": True,
    "methode_selecteert": "schoten-xG op football-data.co.uk (meetstand.xg_proxy_probs, uitweg c)",
    "lat_pp": meetstand.LAT_PP,
    "in_picks_jsonl": 0,
    "duels_doorgerekend": 0, "duels_in_het_venster": 0,
    "schaduwrijen_geschreven": 0, "gemarkeerd_voor_slotkoers": 0,
    "waarom": "nul duels in het inzetvenster, dus niets om door te rekenen en geen meetrij. Dit is "
              "de laatste dag van de meting volgens het besluit van 27 december; dat die dag leeg "
              "is, verandert niets aan de reeks die er ligt.",
    "reeks_bij_het_sluiten": {
        "gemarkeerde_rijen_met_slotkoers": 42,
        "clv_pinnacle_pct": -1.2, "t": -1.26,
        "backtest_6_dec_voorspelde": "CLV rond -1,4% voor deze methode",
        "lezing": "de live reeks ligt binnen een half procentpunt van wat de backtest voorspelde "
                  "en de t-waarde laat geen andere lezing toe. Dat is het bevestigingsgeval, niet "
                  "het nieuwsgeval.",
        "vervolg": "de eerstvolgende run op of na 1 januari 2027 legt de vraag van punt 8 opnieuw "
                   "voor, met de stand van dat moment (besluit 27 dec, punt 2). Een run heft de "
                   "meetstand niet zelf op (punt 9 en punt 3). Vanaf 1 januari gaan de "
                   "gemarkeerde rijen bovendien met EUR 1 inzet als analysebet mee (besluit 30 "
                   "dec, par. 6h) — die vraag is al beantwoord en komt niet terug.",
    },
}

state["prijsjacht"] = {
    "actief": True, "sinds": "2026-12-16", "dag_nummer": 16,
    "besluit": "gebruiker, 16 dec 2026 (par. 3 Meetstand, regel 10-18)",
    "echte_bets_sinds": "2026-12-17 (regel 14)",
    "boek": "unibet_nl", "min_ev": prijsjacht.MIN_EV,
    "duels_met_prijzen": 0, "signalen": 0, "bets": 0, "schaduwrijen": 0,
    "inzet_per_bet_eur": 5, "inzet_per_bet_eenheden": 1,
    "waarom": "nul duels in het inzetvenster, dus geen koers om tegen de eerlijke Pinnacle-prijs "
              "te leggen. Er is vandaag geen bulk-aanroep gedaan: dat zou 3 credits per competitie "
              "kosten voor een lege eventlijst.",
    "stand": {
        "afgewikkeld": 19, "won": 6, "lost": 13, "void": 0,
        "eenheden": 2.40, "euro": 12.00,
        "verliesgrens": "-50 eenheden (= -EUR 250 bij EUR 5); de stand staat daar 52,4 eenheden "
                        "vandaan, dus de grens van regel 18 is niet in zicht",
        "clv_pinnacle_pct": 2.5, "clv_t": 1.05, "met_slotkoers": 19,
        "stopregel": "regel 18 vraagt 30 afgewikkelde prijsjachtpicks MET een slotkoers voordat de "
                     "vraag wordt voorgelegd; er zijn er 19. Nog niet voorleggen.",
        "vandaag": "drie verliezers van 30 dec afgewikkeld (-3,00 eenheden, van +5,40 naar +2,40).",
    },
    "clusterzin": "Betcity, Hommerson en Oranje Casino lopen meestal gelijk met Unibet; bij "
                  "Holland Casino, bet365, Circus en Toto zelf kijken (waarneming van de "
                  "gebruiker, regel 11).",
}

state["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 403 (Cloudflare-botcontrole), vandaag niet opnieuw gemeten",
    "sinds": "2026-12-02", "dagen_op_rij": 30,
    "gevolg": "geen xG, geen context (poort 7 niet meetbaar), geen marktvorm en geen "
              "voorbeschouwingsblok; par. 3 Meetstand is daarop het antwoord. Vandaag zonder "
              "praktisch gevolg: er is geen duel om door te rekenen.",
    "niet_opnieuw_gemeten": "er was geen wedstrijd die een xG-dossier nodig had, dus een nieuwe "
                            "probe zou alleen de teller ophogen.",
    "ctxlog_settle": "zes wedstrijden staan nog open in het contextlogboek; die zijn zonder Fotmob "
                     "niet af te wikkelen. Onveranderd sinds 2 december.",
}

comps = {}
for naam in RUNLIST:
    if naam in buiten:
        comps[naam] = {"status": "BUITEN DE RUNLIJST", "matches": [], "note": cups.reason(naam, DAY)}
        continue
    note = ("niets in het inzetvenster [08:00 NL 31 dec, 08:00 NL 1 jan); bevestigd door de ESPN "
            "site-API, The Odds API /events en - waar er een slug is - BetExplorer")
    eigen = [r for r in nabij if r["comp"] == naam]
    if eigen:
        note = (f"GEEN WEDSTRIJD in het inzetvenster, maar wel op de kalender: "
                f"{len(eigen)} duel(s) op 1 januari 2027 "
                f"({eigen[0]['kickoff_nl']}{' e.v.' if len(eigen) > 1 else ''}). Die ronde valt na "
                f"08:00 NL op 1 januari en hoort bij de run van die dag - geen gat en geen "
                f"afkapping.")
    if naam == "Ekstraklasa (POL)":
        note = ("winterstop tot 29/30 januari 2027. De ESPN site-API kent geen Ekstraklasa-code "
                "(HTTP 400; par. 'raad geen codes') en The Odds API /events gaf nul komende "
                "events. Vastgesteld op 26 dec, vandaag langs de eventlijst bevestigd.")
    comps[naam] = {"status": "GEEN WEDSTRIJD", "matches": [], "note": note}
state["competitions"] = comps

state["credits"] = {
    "markten_gekocht": {"h2h": 0, "spreads": 0, "totals": 0, "btts": 0},
    "uitgegeven": 98,
    "waaraan": "94 voor Stage 0 (de slotkoersen van de drie prijsjachtbets en de drie gemarkeerde "
               "meetrijen van 30 dec: 32 + 62) en 4 voor de tweede uitslagbron (/scores op "
               "soccer_epl en soccer_spl, 2 credits elk). Nul voor prijzen: er was geen duel om "
               "koersen voor in te kopen. De ESPN site-API, The Odds API /events en BetExplorer "
               "kosten niets.",
    "verspild": 0, "over": 5794, "plafond": 400, "plafond_bereikt": False,
    "marktbalans": "niet van toepassing - geen competitie met duels, dus geen markt om in te "
                   "kopen. Dat is geen gat in de dekking maar een lege kalender.",
}

state["selectie_5b"] = {
    "kandidaten": 0, "boven_drempel": 0, "gepubliceerd": 0,
    "boven_de_meetlat": 0, "duels_boven_de_meetlat": 0,
    "gemarkeerd_voor_slotkoers": 0, "prijsjachtsignalen": 0,
    "reden": "nul duels in het inzetvenster. Er is geen selectie afgevallen op een drempel, een "
             "poort of een cap - er was niets om te selecteren. Nul bets is hier de uitkomst van "
             "de kalender en niet van de regels (par. 1, 'GEEN BET is een volwaardige uitkomst').",
}
json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("weggeschreven:", STATE)
for naam, c in comps.items():
    print(f"  {c['status']:22s} {naam:30s} {len(c['matches'])} duel(s)")
