#!/usr/bin/env python3
"""Run B 28 dec 2026 — data/run-state/2026-12-28-run-b.json.

Nul duels in het inzetvenster: alle zeventien competities van de runlijst liggen stil.
Drie onafhankelijke daglijsten (ESPN site-API, The Odds API /events, BetExplorer) geven
alle drie nul. Er is dus niets doorgerekend, niets gekocht en niets gepubliceerd.
"""
import json, sys
from datetime import date, timezone, datetime

sys.path.insert(0, "/home/user/football")
from scripts.progress import load_or_start, mark, save
from scripts.ranking import max_deep_analyses, max_shortlist

DAY = date(2026, 12, 28)
SCRATCH = "/tmp/claude-0/-home-user-football/8200d66e-ec45-5dd5-9cce-d2ec214283c3/scratchpad"

bx = json.load(open(f"{SCRATCH}/rb_bx.json"))
ev = json.load(open(f"{SCRATCH}/rb_events.json"))
fx = json.load(open(f"{SCRATCH}/rb_fixtures.json"))
hv = json.load(open(f"{SCRATCH}/rb_hervat.json"))

# hervattingsdatum per competitie, met de bron erbij
HERVAT = {
 "English League One (ENG)":      ("29 december 2026", "BetExplorer-fixturepagina (24 rijen, eerste 'Tomorrow 20:45'); ESPN-daglijst 29 dec geeft 12 duels, alle om 20:45/21:00 NL"),
 "English League Two (ENG)":      ("29 december 2026", "BetExplorer-fixturepagina (24 rijen, eerste 'Tomorrow 20:45'); ESPN-daglijst 29 dec geeft 12 duels, alle om 20:45 NL"),
 "Segunda División (ESP)":        ("2 januari 2027",  "BetExplorer-fixturepagina, eerste rij 02.01.2027 14:00"),
 "Keuken Kampioen Divisie (NED)": ("8 januari 2027",  "BetExplorer-fixturepagina, eerste rij 08.01.2027 20:00"),
 "Greek Super League (GRE)":      ("9 januari 2027",  "BetExplorer-fixturepagina, eerste rij 09.01.2027 16:00"),
 "Serie B (ITA)":                 ("9 januari 2027",  "BetExplorer-competitiepagina onder de lege fixturetabel, 09.01.2027"),
 "Romanian SuperLiga (ROU)":      ("15 januari 2027", "BetExplorer-competitiepagina, 15.01.2027"),
 "2. Bundesliga (GER)":           ("15 januari 2027", "BetExplorer-fixturepagina, eerste rij 15.01.2027 18:30"),
 "Swiss Super League (SUI)":      ("16 januari 2027", "BetExplorer-fixturepagina, eerste rij 16.01.2027 18:00"),
 "Croatian HNL (CRO)":            ("19 januari 2027", "BetExplorer-competitiepagina, 19.01.2027"),
 "Austrian Bundesliga (AUT)":     ("22 januari 2027", "BetExplorer-fixturepagina, eerste rij 22.01.2027 19:30"),
 "Série A (BRA)":                 ("27 januari 2027", "BetExplorer-competitiepagina, 27.01.2027"),
 "Czech First League (CZE)":      ("30 januari 2027", "BetExplorer-competitiepagina onder de lege fixturetabel, 30.01.2027"),
 "Hungarian NB I (HUN)":          ("30 januari 2027", "BetExplorer-competitiepagina, 30.01.2027"),
 "MLS (USA)":                     ("20 februari 2027", "BetExplorer-competitiepagina, 20.02.2027"),
 "Eliteserien (NOR)":             ("13 maart 2027",   "BetExplorer-competitiepagina, 13.03.2027"),
 "Allsvenskan (SWE)":             ("4 april 2027",    "BetExplorer-competitiepagina, 04.04.2027"),
}

RUNB = list(HERVAT.keys())

state = load_or_start("b", DAY)

comps = {}
for comp in RUNB:
    hervat, bron = HERVAT[comp]
    e = ev.get(comp) or {}
    sportkey = e.get("sportkey")
    b = bx.get(comp) or {}
    espn_fout = fx["fouten"].get(comp)
    espn_tot = next((t for n, t in fx["leeg"] if n == comp), None)
    delen = []
    delen.append(f"hervat {hervat} ({bron})")
    if espn_fout:
        delen.append(f"ESPN-code {(fx.get('totals') or {}).get(comp, {}).get('code', '?')}: {espn_fout} — onveranderd sinds 26 dec, geen daglijst via ESPN")
    else:
        delen.append(f"ESPN-daglijst 28 én 29 dec: {espn_tot} duels, nul in het inzetvenster")
    if sportkey:
        delen.append(f"The Odds API /events: {e.get('komend')} komend, 0 in het venster")
    else:
        delen.append("geen sportkey bij The Odds API")
    delen.append(f"BetExplorer-fixturepagina {b.get('rijen', 0)} rijen, nul met is_today")
    comps[comp] = {
        "status": "GEEN WEDSTRIJD",
        "matches": [],
        "hervat": hervat,
        "sportkey": sportkey,
        "note": "; ".join(delen),
    }
    mark(state, comp, comps[comp])

state["parameters"] = {
    "MAX_DEEP_ANALYSES": max_deep_analyses(DAY),
    "MAX_SHORTLIST": max_shortlist(DAY),
    "EDGE_THRESHOLD_FULL": 8.0,
    "EDGE_THRESHOLD_LIGHT": 16.0,
    "MIN_ODDS": 1.30,
    "MAX_ODDS": 6.00,
    "dagsoort": "maandag",
    "meetstand_LAT_PP": 12.0,
    "meetstand_MAX_METEN_PER_RUN": 3,
    "prijsjacht_MIN_EV": 0.02,
    "prijsjacht_MAX_METEN_PER_RUN": 8,
    "prijsjacht_BETS_PER_RUN": 3,
    "prijsjacht_MAX_UUR": 36,
    "opmerking": (
        "Geen enkele parameter bindt vandaag, en dat is iets anders dan dat ze gehaald zijn: er "
        "is niets om ze op toe te passen. Nul duels in het inzetvenster betekent nul selecties, "
        "dus de meetlat van 12,0 pp, de drempels van het modelspoor, MAX_SHORTLIST (2 op maandag) "
        "en MAX_DEEP_ANALYSES (40 op maandag) komen geen van alle aan de beurt. Het dagplafond "
        "van 6 prijsjachtbets over Run A en B (regel 15) staat na deze run op 0 van de 6."
    ),
}
state["meetstand"] = {
    "actief": True,
    "sinds": "2026-12-07",
    "dag_nummer": 22,
    "besluit": "gebruiker, 6 dec 2026 (par. 3 'Meetstand')",
    "methode_selecteert": "schoten-xG op football-data.co.uk (meetstand.xg_proxy_probs, uitweg c)",
    "methode_gelogd": "splitsmethode (meetstand.split_probs, uitweg b) — telt niet mee voor de selectie",
    "lat_pp": 12.0,
    "in_picks_jsonl": 0,
    "duels_in_het_venster": 0,
    "duels_doorgerekend": 0,
    "schaduwrijen_geschreven": 0,
    "hoogste_edge_pp": None,
    "gemarkeerd_voor_slotkoers": 0,
    "rijen": [],
    "waarom": (
        "Nul duels in het inzetvenster, dus nul selecties en nul meetrijen. Dat is geen lege bron "
        "en geen gemiste lat: de zeventien competities van deze runlijst liggen alle zeventien "
        "stil, en dat is door drie onafhankelijke daglijsten bevestigd. De meting staat vandaag "
        "stil omdat er niet gevoetbald wordt."
    ),
    "poort_5": "niet van toepassing — geen selecties om een tweede methode naast te leggen",
    "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 403, en er is bovendien geen duel",
    "einddatum": (
        "31 december 2026 (besluit van de gebruiker, 27 dec: 'Laat de meting nog maar lopen tot "
        "einde jaar'). De eerstvolgende run op of na 1 januari 2027 legt de vraag van punt 8 "
        "opnieuw voor. Tot die datum is dit geen openstaande vraag en hoort hij niet in todo."
    ),
}
state["prijsjacht"] = {
    "actief": True,
    "sinds": "2026-12-16",
    "dag_nummer": 13,
    "besluit": "gebruiker, 16 dec 2026 (par. 3 Meetstand, regel 10-18)",
    "echte_bets_sinds": "2026-12-17 (regel 14)",
    "boek": "unibet_nl (de enige Nederlandse bookmaker van de gebruiker in The Odds API)",
    "min_ev": 0.02,
    "duels_met_prijzen": 0,
    "duels_met_pinnacle": 0,
    "duels_met_unibet_nl": 0,
    "signalen": 0,
    "bets": 0,
    "schaduwrijen": 0,
    "bets_vandaag": [],
    "waarom": (
        "Prijsjacht vergelijkt de prijs van Unibet NL met de eerlijke prijs van Pinnacle op de "
        "duels die de run toch al inkoopt. Zonder duels in het venster is er niets in te kopen en "
        "dus niets te vergelijken: nul signalen, nul bets. De twee Engelse divisies spelen morgen "
        "om 20:45 NL en vallen daarmee zowel buiten het inzetvenster van vandaag als buiten de "
        "36-uursgrens van regel 14; ze horen bij de run van 29 december."
    ),
    "stand": {
        "afgewikkelde_picks": 16,
        "gewonnen": 6,
        "verloren": 10,
        "void": 0,
        "eenheden": 5.40,
        "euro": 27.00,
        "clv_pinnacle_pct": 4.38,
        "clv_t": 1.81,
        "meetlat_regel_18": "30 afgewikkelde picks met een slotkoers; het zijn er 16",
        "verliesgrens": "-50 eenheden; de stand is +5,40 en dus niet in zicht",
    },
}
state["bronstoring"] = {
    "kern": "Fotmob geeft HTTP 403 (Cloudflare-botcontrole), vandaag opnieuw gemeten",
    "sinds": "2026-12-02",
    "dagen_op_rij": 27,
    "gevolg": (
        "geen xG, geen context (poort 7 niet meetbaar), geen uitslagen via Fotmob, geen fixtures, "
        "geen marktvorm en geen voorbeschouwingsblok; par. 3 Meetstand is daarop het antwoord"
    ),
    "idcheck": (
        "33 van de 33 id's met HTTP 403 — dezelfde lezing als elke run sinds 13 december: die regel "
        "is geschreven voor een FOUT id bij een werkende bron, en een fout id geeft 32 keer OK en "
        "één keer een lege stand, niet 33 keer dezelfde HTTP-fout. Niet vooraan in de notificatie."
    ),
    "understat": "onveranderd buiten gebruik sinds 9 dec; dekt bovendien geen enkele competitie van deze runlijst",
    "fixtures_deze_run": (
        "Drie onafhankelijke daglijsten, alle drie nul: ESPN site-API (15 van de 17 codes HTTP 200, "
        "0 duels in het venster), The Odds API /events (0 in het venster bij 12 sportkeys) en "
        "BetExplorer (0 rijen met is_today bij alle 17)."
    ),
    "espn_400": (
        "cro.1 en hun.1 geven onveranderd HTTP 400, net als op 26 en 27 december. Conform espn.py "
        "('raad geen codes') blijft dat zo; voor beide competities bevestigen BetExplorer en het "
        "ontbreken van een sportkey dat er niets te missen valt (hervat 19 resp. 30 januari 2027)."
    ),
    "uitslagen_deze_run": (
        "niets af te wikkelen: Run A heeft vanochtend alle drie de picks van 27 december afgewikkeld, "
        "picks.jsonl staat op 0 open. De enige openstaande schaduwrij is de meetrij van Run A van "
        "vanochtend (Porto - Nacional), en die trapt vanavond pas af."
    ),
}
state["credits"] = {
    "markten_gekocht": {"h2h": 0, "spreads": 0, "totals": 0, "btts": 0},
    "uitgegeven": 0,
    "waaraan": (
        "niets. Geen duel in het venster, dus geen bulk-aanroep en geen slotkoers om vast te leggen "
        "(closing.py capture vond 0 picks en 0 gemarkeerde schaduwrijen zonder slotkoers). ESPN, "
        "BetExplorer en The Odds API /events kosten geen credits."
    ),
    "verspild": 0,
    "over": 6021,
    "plafond": 400,
    "plafond_bereikt": False,
    "marktbalans": (
        "niet van toepassing: de controle van par. 1a eist dat er minstens één competitie met een "
        "doelpuntenmarkt en één met een uitkomstmarkt in de run zit. Er is vandaag geen enkele "
        "competitie met duels, dus er valt niets te verdelen en niets scheef te kopen. Dat is iets "
        "anders dan een geslaagde controle en het wordt hier met opzet niet als geslaagd geboekt."
    ),
    "niet_gekocht": {
        "1X2/AH/DNB/DC/OU": "niet opgevraagd — geen enkel duel in het inzetvenster",
        "BTTS": "niet opgevraagd — geen enkel duel in het inzetvenster",
    },
}
state["selectie_5b"] = {
    "kandidaten": 0,
    "boven_drempel": 0,
    "gepubliceerd": 0,
    "boven_de_meetlat": 0,
    "duels_boven_de_meetlat": 0,
    "gemarkeerd_voor_slotkoers": 0,
    "prijsjachtsignalen": 0,
    "reden": (
        "Nul duels in het inzetvenster. Er is geen selectie doorgerekend, dus er is ook niets dat "
        "op de drempel, op de meetlat of op de lijstlengte is afgevallen. De rangschikking van "
        "par. 5 is leeg en dat staat uitgeschreven in de dekkingsrapportage."
    ),
}
save(state)
print(json.dumps({k: v for k, v in state.items() if k != "competitions"}, ensure_ascii=False, indent=1)[:600])
print(f"\n{len(comps)} competities, alle op GEEN WEDSTRIJD")
