"""Stage 6 — het voortgangsbestand van Run A, 23 dec 2026 (MEETSTAND dag 17; prijsjacht dag 8).

NUL duels in het inzetvenster: de kerststop. Dit bestand legt daarom een lege rundag vast, en de
belangrijkste keuze erin is dat een lege dag expliciet als zodanig wordt gemarkeerd
(`geen_kalender: True`) in plaats van als een nulronde van de poorten. Dat onderscheid verdwijnt
anders bij een latere lezing van de reeks.
"""
import json
from datetime import date, datetime, timezone
from scripts import cups, meetstand, prijsjacht, ranking

DAY = date(2026, 12, 23)
STATE = f"data/run-state/{DAY}-run-a.json"

rl = json.load(open("tmp-run/ra_dec23_runlist.json"))
bx = json.load(open("tmp-run/ra_dec23_bx.json"))
nxt = json.load(open("tmp-run/ra_dec23_next.json"))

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
    "prijsjacht_MAX_UUR": prijsjacht.MAX_UUR,
    "opmerking": "GEEN ENKELE parameter bindt vandaag, en dat is iets anders dan 'niet bereikt': "
                 "er waren nul duels in het inzetvenster, dus nul selecties om een drempel, een "
                 "lat of een lijstlengte op toe te passen. MAX_DEEP_ANALYSES (40 op woensdag), "
                 "MAX_SHORTLIST (2), beide edge-drempels, de koersband, meetstand_LAT_PP en "
                 "prijsjacht_MIN_EV hebben alle zes geen invoer gehad.",
}

in_venster = sum(len(v) for v in rl["per_comp"].values())

state["meetstand"] = {
    "actief": True, "sinds": "2026-12-07", "dag_nummer": 17,
    "besluit": "gebruiker, 6 dec 2026 (par. 3 'Meetstand')",
    "methode_selecteert": "schoten-xG op football-data.co.uk (meetstand.xg_proxy_probs, uitweg c)",
    "methode_gelogd": "splitsmethode (meetstand.split_probs, uitweg b) — telt niet mee voor de selectie",
    "lat_pp": meetstand.LAT_PP,
    "geen_kalender": True,
    "in_picks_jsonl": 0,
    "duels_doorgerekend": 0,
    "duels_in_het_venster": in_venster,
    "schaduwrijen_geschreven": 0,
    "hoogste_edge_pp": None,
    "hoogste_edge_selectie": None,
    "gemarkeerd_voor_slotkoers": 0,
    "rijen": [],
    "waarom": ("Nul meetrijen, en de reden is de kalender en niet de lat. Er stond geen enkel duel "
               "van de runlijst in het inzetvenster [08:00 NL 23 dec, 08:00 NL 24 dec), dus er is "
               "niets doorgerekend, geen selectie gescoord en geen rij tegen de lat van "
               f"{meetstand.LAT_PP} pp gelegd. Dit is dag 17 van de meetstand en de eerste zonder "
               "invoer. LEES DEZE DAG NIET ALS WAARNEMING over de methode: er is er geen bij "
               "gekomen."),
    "poort_5": "geen invoer — nul duels",
    "poort_7": "geen invoer — nul duels (en Fotmob geeft sowieso 403)",
    "poorten_6_8_9": "geen invoer — nul duels",
    "meetreeks_stand": {
        "opmerking": "De reeks is deze run wel gegroeid, maar door de afwikkeling van 22 dec en "
                     "niet door een nieuwe selectie. Punt 13 eist dat de twee sporen apart worden "
                     "gelezen.",
        "schoten_xg_rijen_met_slotkoers": 28,
        "schoten_xg_gem_clv_pinnacle": -0.020,
        "schoten_xg_t": -1.65,
        "prijsjacht_schaduw_rijen_met_slotkoers": 6,
        "prijsjacht_schaduw_gem_clv_pinnacle": -0.060,
        "samen_rijen": 34,
        "samen_gem_clv_pinnacle": -0.027,
        "meetlat_punt_8": "~30 gemarkeerde rijen per spoor; schoten_xg staat op 28. De vraag 'wat "
                          "nu' is daarmee NOG NIET aan de orde en is niet voorgelegd. Uit Run A "
                          "komen er deze week geen rijen meer bij: de eerstvolgende duels van "
                          "deze runlijst zijn op 26 december.",
        "backtest_verwachting": -0.014,
        "lezing": "De live reeks (-2,0%) ligt niet boven de backtest (-1,4%) maar erop of "
                  "eronder. Dat is de uitkomst die punt 8 'bevestigt de backtest' noemt. Niet "
                  "gelezen als besluit: 28 < 30, en par. 6d eist de dertig.",
    },
}

state["prijsjacht"] = {
    "actief": True, "sinds": "2026-12-16", "dag_nummer": 8,
    "besluit": "gebruiker, 16 dec 2026 (par. 3 Meetstand, regel 10-18)",
    "echte_bets_sinds": "2026-12-17 (regel 14)",
    "boek": "unibet_nl (de enige Nederlandse bookmaker van de gebruiker in The Odds API)",
    "min_ev": prijsjacht.MIN_EV,
    "geen_kalender": True,
    "odds_captured_at": None,
    "duels_met_prijzen": 0,
    "duels_met_pinnacle": 0,
    "duels_met_unibet_nl": 0,
    "signalen": 0,
    "bets": 0,
    "schaduwrijen": 0,
    "vertaler_gebruikt": 0,
    "beste_ev": None,
    "beste_ev_selectie": None,
    "ev_per_duel": [],
    "waarom": ("NUL signalen, en de derde nulronde op rij (1, 1, 4, 6, 0, 0, 0) — maar van een "
               "ANDERE SOORT dan de twee ervoor, en dat verschil staat hier omdat het bij een "
               "latere lezing van de reeks verdwijnt. Op 21 en 22 dec waren er duels, noteerden "
               "Pinnacle en Unibet NL ze allebei, en haalde geen enkele selectie de lat van "
               "2,0%: dat is een waarneming over de prijzen. Vandaag waren er nul duels, dus nul "
               "prijzen en nul vergelijkingen: dat is GEEN waarneming over de prijzen. Drie "
               "nullen op rij lezen als 'Unibet is strakker gaan prijzen' zou hier precies de "
               "fout van par. 6d zijn."),
    "per_competitie": {},
    "stop_en_doorgaregel": {
        "afgewikkelde_prijsjachtpicks_met_slotkoers": 11,
        "van_de_30_die_de_regel_vraagt": 30,
        "gem_clv_pinnacle": 0.079,
        "t_waarde": 2.87,
        "slotkoers_verslagen": "8 van 11",
        "lopende_stand_eenheden": 2.30,
        "lopende_stand_euro": 11.50,
        "resultaat": "4 gewonnen, 7 verloren, 0 void",
        "verliesgrens_eenheden": -50,
        "verliesgrens_euro": -250,
        "verliesgrens_bereikt": False,
        "opmerking": "Onveranderd sinds 20 dec: er zijn geen prijsjachtbets meer bij gekomen, "
                     "want 21, 22 en 23 dec gaven geen signalen. 11 van de 30 afgewikkelde picks "
                     "met slotkoers, dus niets te lezen en niets voor te leggen (par. 9, rem 3). "
                     "De CLV staat positief (+7,9%, t=+2,87) maar par. 6d en regel 18 eisen "
                     "allebei ~30 gevallen.",
    },
}

state["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 403 (Cloudflare-botcontrole) — vandaag opnieuw rechtstreeks "
            "gemeten: 'FotmobError: HTTP 403 op https://www.fotmob.com/api/data/matches"
            "?date=20261223'",
    "sinds": "2026-12-02",
    "dagen_op_rij": 22,
    "gevolg_deze_run": "NIHIL. Er stond geen duel in het inzetvenster, dus er was niets door te "
                       "rekenen waarvoor xG, context of marktvorm nodig was. Alleen de "
                       "afwikkeling leunde op de terugval (scripts/espn.py).",
    "understat": "UnderstatError: geen JSON terug van getLeagueData/EPL/2026 (26.719 bytes "
                 "foutpagina) — onveranderd sinds 9 dec. Raakte deze run niets.",
    "fixtures_deze_run": "DRIE bronnen, niet twee, en dat was hier nodig: bij nul duels zijn twee "
                         "bronnen die allebei niets teruggeven ook eens als ze allebei stuk zijn. "
                         "(1) The Odds API /events over 21 sportkeys: 0 duels in het venster, "
                         "terwijl dezelfde aanroep wel 21 komende Premier League-events, 20 "
                         "Serie A-events enzovoort teruggaf - de bron antwoordt dus. (2) "
                         "BetExplorer over alle 22 competities: 212 komende duels, NUL met een "
                         "tijdlabel van vandaag, en geen duel dat /events niet ook had. (3) De "
                         "ESPN-daglijst van 23 dec: drie duels in de hele lijst (sco.2 twee, "
                         "gre.1 een) en geen daarvan op de runlijst van Run A; 24 dec is leeg. "
                         "Die derde is de beslissende: er WORDT vandaag gevoetbald en de bron "
                         "ziet dat, alleen niet in deze competities.",
    "uitslagen_deze_run": "ESPN site-API via settling.DayIndex (Fotmob 403). De ene openstaande "
                          "schaduwrij van 22 dec gekoppeld en afgewikkeld (Sporting CP - Estoril "
                          "3-1, FT); nul openstaande picks.",
    "tweede_uitslagbron": "football-data.co.uk LOOPT EEN DAG ACHTER en kon 22 dec niet "
                          "bevestigen - per hoofddivisie staat hij op 13 t/m 21 dec. Dat is geen "
                          "incident maar structureel: een afwikkeling gaat per definitie over "
                          "gisteren. In plaats daarvan is The Odds API /scores gebruikt "
                          "(2 credits, soccer_portugal_primeira_liga, daysFrom=1), die 3-1 exact "
                          "bevestigt. De afwikkeling van deze run staat daarmee op twee "
                          "onafhankelijke bronnen. NIEUWE ROUTE: deze repo gebruikte /scores nog "
                          "niet; of hij vast in settling.DayIndex hoort is een besluit van de "
                          "gebruiker en staat als openstaand punt 4 in het runrapport.",
}

comps = {}
for naam in list(rl["mee"]) + list(rl["buiten"]):
    if naam in rl["buiten"]:
        comps[naam] = {"status": "BUITEN DE RUNLIJST", "matches": [], "note": cups.reason(naam, DAY)}
        continue
    bxblok = bx.get(naam, {})
    bxn = len(bxblok.get("rows", []))
    eerst = nxt.get(naam)
    if eerst in (None, "geen events"):
        wanneer = ("geen sportkey; BetExplorer gaf 0 rijen" if eerst is None
                   else "geen komende events bij The Odds API")
    else:
        wanneer = f"eerstvolgende duel {eerst}"
    comps[naam] = {
        "status": "GEEN WEDSTRIJD", "matches": [],
        "note": (f"niets in het inzetvenster [08:00 NL 23 dec, 08:00 NL 24 dec) — {wanneer}. "
                 f"Bevestigd door The Odds API /events, BetExplorer ({bxn} komende duels, 0 met "
                 f"een label van vandaag) en de ESPN-daglijst."),
    }
state["competitions"] = comps

state["credits"] = {
    "markten_gekocht": {"h2h": 0, "spreads": 0, "totals": 0, "btts": 0},
    "uitgegeven": 23,
    "waaraan": "GEEN bulk-aanroep voor odds: nul duels, dus nul prijzen te kopen. Wel 2 credits "
               "voor /scores op de Primeira Liga (tweede uitslagbron bij de afwikkeling) en 21 "
               "credits voor de slotkoers van de ene gemarkeerde schaduwrij van 22 dec (Stage 0). "
               "/events over 21 sportkeys kostte 0; BetExplorer, football-data.co.uk en de ESPN "
               "site-API kosten niets. Nul openstaande picks, dus `closing.py capture` zonder "
               "--shadow kostte 0.",
    "over": 6235, "plafond": 400, "plafond_bereikt": False,
    "marktbalans": "GEEN INVOER. De controle kijkt of een competitie niet alleen een "
                   "doelpuntenmarkt of alleen een uitkomstmarkt krijgt; er is deze run geen "
                   "enkele markt gekocht, dus er is niets dat uit balans kan zijn. Dat is geen "
                   "geslaagde balans en geen gefaalde.",
    "niet_gekocht": {"alles": "nul duels in het inzetvenster"},
}

state["selectie_5b"] = {
    "kandidaten": 0, "boven_drempel": 0, "gepubliceerd": 0,
    "boven_de_meetlat": 0, "duels_boven_de_meetlat": 0,
    "gemarkeerd_voor_slotkoers": 0, "prijsjachtsignalen": 0,
    "reden": "Nul bets, en voor het eerst sinds de meetstand begon niet omdat een lat of een "
             "poort het antwoord gaf maar omdat er niets was om af te wegen. Par. 5b snijdt aan "
             "het eind van de dag in de rangorde over alle wedstrijden; die rangorde is leeg. "
             "Nul bets is hier een uitkomst van de kalender.",
}

state["afwikkeling"] = {
    "picks_afgewikkeld": 0,
    "picks_open_voor_deze_run": 0,
    "schaduwrijen_afgewikkeld": 1,
    "rijen": [{
        "id": "shadow-2026-12-22-a-meet-sporting-lisbon-estoril-estoril-2",
        "match": "Sporting Lisbon – Estoril",
        "market": "Asian Handicap — Estoril +2",
        "odds": 2.0192,
        "eindstand": "3-1",
        "result": "void",
        "settled_units": 0.0,
        "waarom_void": "Estoril verloor met precies twee doelpunten verschil, dus de hele "
                       "handicap landt op nul: inzet terug. Afgerekend op de stand na 90 minuten "
                       "inclusief blessuretijd (par. 6d); geen verlenging, geen strafschoppen.",
        "bronnen": ["ESPN site-API (por.1, FT 3-1)",
                    "The Odds API /scores (completed, 3 - 1) — onafhankelijke bevestiging"],
        "clv": 0.002,
    }],
    "slotkoersen": {
        "picks_vastgelegd": 0, "picks_credits": 0,
        "schaduwrijen_vastgelegd": 1, "schaduwrijen_credits": 21,
        "status": "ok",
    },
    "reflectie": "De meting viel exact op de grens die de methode zelf had gekozen: niet mis en "
                 "niet raak. De splitsmethode zat er in dit duel ver naast (+13,80 tegen -24,50 "
                 "pp edge) en de schotenmethode dichter bij de 3-1. Eén push is geen reeks; de "
                 "maat waarop deze opzet gelezen wordt is de CLV en die staat op -2,0% over 28. "
                 "Geen parameter aangeraakt, niets voorgelegd.",
}

json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)
print("bijgewerkt:", STATE, "· competities:", len(comps), "· duels in het venster:", in_venster)
