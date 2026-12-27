"""Stage 6 — `data/source-health.json` bijwerken met wat deze run gemeten heeft (par. 6b-3)."""
import json

DAY = "2026-12-27"
p = "data/source-health.json"
h = json.load(open(p))
src = h.setdefault("sources", {})


def zet(key, status, detail, role=None, bewaar=True):
    oud = src.get(key)
    nieuw = {"status": status, "last_checked": DAY, "detail": detail}
    if role:
        nieuw["role"] = role
    if bewaar and isinstance(oud, dict):
        eerder = list(oud.get("_eerder") or [])
        kopie = {k: v for k, v in oud.items() if k != "_eerder"}
        if kopie:
            eerder.insert(0, kopie)
        nieuw["_eerder"] = eerder[:6]
    src[key] = nieuw


zet("fotmob", "http_403_zesentwintigste_dag",
    "27 dec (Run B): onveranderd HTTP 403 op de daglijst en op alle 33 competitie-id's van "
    "`idcheck.py`. Geen xG, geen context (poort 7 niet meetbaar), geen marktvorm en geen "
    "voorbeschouwingsblok (par. 6b-5i).")

zet("the_odds_api", "ok_drie_credits",
    "27 dec (Run B): 6060 -> 6057. Eén bulk-aanroep (h2h+spreads+totals, regio eu) a 3 credits "
    "voor de enige competitie met duels: soccer_italy_serie_b (9 events). Alle 9 duels van het "
    "inzetvenster gekoppeld, nul GEEN EVENT. Daarnaast 12 gratis /events-verzoeken voor de tweede "
    "daglijst. Greek Super League, Eliteserien, Allsvenskan, MLS en Serie A (BRA) staan op active "
    "maar geven 0 komende events: winterstop of seizoenseinde, geen storing.")

zet("espn", "ok_negen_duels_run_b",
    "27 dec (Run B): daglijst 27 en 28 dec over 17 Run B-codes. 9 duels in het inzetvenster (alle "
    "negen ita.2), veertien codes met een geldige lege lijst. cro.1 en hun.1 geven onveranderd "
    "HTTP 400 — cro.1 sinds 22 dec, hun.1 bestaat niet bij ESPN; geen code geraden (`espn.py`, "
    "rem 1). Voor die twee is BetExplorer de enige bron en beide liggen in winterstop.",
    role="uitslagen + fixtures, PRIMAIRE bron zolang Fotmob 403 geeft")

zet("betexplorer", "ok_alle_zeventien_pagina_s",
    "27 dec (Run B): alle 17 fixturepagina's opgehaald via `betexplorer.HEADERS`, waarvan 9 rijen "
    "met `is_today` — exact dezelfde negen Serie B-duels als ESPN en The Odds API /events. Alle 16 "
    "stille competities kregen de competitiepagina eronder gelezen en alle 16 gaven een "
    "hervattingsdatum mét ploegnamen. De Tsjechische fixturetabel staat voor de tweede dag op "
    "0 rijen (op 24 dec nog 8) terwijl de pagina eronder onveranderd 30.01.2027 noemt: een lege "
    "tabel, geen verloren competitie.")

zet("hervattingsdatums_run_b", "ZESTIEN_STILLE_COMPETITIES_ALLE_ZESTIEN_MET_EEN_DATUM",
    "27 dec (Run B): ESP2 02.01.2027, ENG3 en ENG4 01.01.2027, NED2 08.01.2027, GRE 09.01.2027, "
    "ROU 15.01.2027, GER2 15.01.2027, SUI 16.01.2027, CRO 19.01.2027, AUT 22.01.2027, "
    "BRA 27.01.2027, CZE 30.01.2027, HUN 30.01.2027, USA 20.02.2027, NOR 13.03.2027, "
    "SWE 04.04.2027. Alle veertien die gisteren ook stil waren geven exact dezelfde datum als op "
    "26 dec, dus de bron antwoordt consistent en telt werkelijk nul. Nieuw stil vandaag: de twee "
    "Engelse divisies, die gisteren hun Boxing Day-ronde speelden en op 1 januari verder gaan.",
    role="runlijst — hervattingsdatum in plaats van een lege lijst (par. 3 Stage 1)")

zet("meetstand", "NUL_MEETRIJEN_tweede_dag_op_rij",
    "27 dec (Run B, dag 21): 9 duels in het inzetvenster, alle 9 doorgerekend op schoten-xG en "
    "alle 9 ook op splits (Serie B is de mmz4281-divisie I2 en heeft schoten). 108 selecties in de "
    "koersband, en NUL boven de lat van 12,0 pp — de hoogste blijft op +10,35 pp steken "
    "(Sampdoria wint @3.0090 bij Betfair, na commissie). Nul meetrijen is een geldige uitkomst en "
    "de tweede dag op rij: Run A kwam vanochtend op 123 selecties ook op nul uit, met +11,75 pp "
    "als hoogste. De reeks blijft daardoor op 34 gemarkeerde rijen met een slotkoers staan.")

zet("meetstand_lat_valt_samen_met_onenigheid_pinnacle",
    "NIET_TE_TOETSEN_deze_run_geen_duel_boven_de_lat",
    "27 dec (Run B): zonder duels boven de lat is er geen lat-groep om tegen de rest te leggen, "
    "dus de bevinding van 26 en 27 dec kon deze run niet worden getoetst. Wat er wél gemeten is: "
    "de gemiddelde maximale afwijking tussen de eigen schoten-xG-kans en de de-vigde "
    "Pinnacle-prijs is 7,67 pp over negen duels, tegen 6,33 pp over de 22 duels ONDER de lat van "
    "gisteren en 5,56 pp over de negen duels van Run A van vanochtend. Een gewone dag; de hoogste "
    "is Sampdoria - Hellas Verona op 11,83 pp, de laagste Catanzaro - Empoli op 0,59 pp.",
    role="meting onder par. 3 Meetstand punt 8 + Stage 5 stap 2")

zet("meetstand_poort_8_naast_de_lat", "GEEN_ROL_nul_meetrijen_en_twee_gelijkspelbets",
    "27 dec (Run B): er zijn geen meetrijen om de poort naast te leggen, en de twee gepubliceerde "
    "prijsjachtbets staan allebei op het GELIJKSPEL — side = None, dus poort 8 staat per definitie "
    "open (par. 1e). Derde dag op rij dat de poort geen rol speelt bij wat er gepubliceerd wordt.",
    role="meting par. 1e naast de meetstand")

zet("poort_5_tweede_methode", "NIET_MEETBAAR_geen_meetrijen",
    "27 dec (Run B): geen meetrijen, dus niets om een tweede methode naast te leggen. Ter "
    "informatie over de kop van de ranglijst: bij de hoogste selectie van de dag (Sampdoria wint, "
    "+10,35 pp) bevestigt de splitsmethode de richting ruim (+19,46 pp), bij Modena wint "
    "(+8,70 pp) nog ruimer (+21,72 pp), maar bij de twee Mantova-selecties spreekt ze hem tegen "
    "(-8,98 en -9,85 pp). Dezelfde spreiding als op 26 dec: hetzelfde teken is nog geen "
    "vergelijkbaar oordeel.")

zet("prijsjacht", "TWEE_SIGNALEN_TWEE_BETS_allebei_het_gelijkspel",
    "27 dec (Run B, dag 12): 9 duels met prijzen, Pinnacle op 9, Unibet NL op 9 (altijd h2h en "
    "totals), dus nergens een gat in de vergelijking. TWEE signalen boven +2,0% en allebei bet "
    "geworden (regel 14; BETS_PER_RUN = 3 bindt net niet): Modena - Palermo X @3.30 op +3,59% en "
    "Sampdoria - Hellas Verona X @3.15 op +2,37%. Südtirol - Carrarese X @2.95 bleef met +1,98% "
    "TWEE honderdsten onder de lat, de krapste misser sinds prijsjacht loopt. PATROON: bij zes van "
    "de negen duels is de beste EV het GELIJKSPEL, en alle drie de positieve EV's zijn een "
    "gelijkspel. Unibet NL prijst de X in de Serie B dus ruimer dan Pinnacle margevrij doet. Eén "
    "runlijst op één dag; genoteerd, geen conclusie.",
    role="meetstand, tweede spoor (par. 3) + echte bets sinds 17 dec")

zet("prijsjacht_tegen_het_modelspoor", "DE_TWEE_SPOREN_WIJZEN_VANDAAG_TEGENGESTELD",
    "27 dec (Run B): bij allebei de gepubliceerde bets geeft het modelspoor het gelijkspel MINDER "
    "kans dan de de-vigde Pinnacle-prijs — Modena X 24,6% tegen 31,4%, Sampdoria X 27,3% tegen "
    "32,5%. Het modelspoor zou deze twee selecties dus niet alleen niet halen, het wijst de andere "
    "kant op. Dat is het spiegelbeeld van Run A van vanochtend, waar het prijsjachtsignaal "
    "(Coventry - Chelsea) juist samenviel met de grootste eigen afwijking van Pinnacle, op "
    "dezelfde uitkomst en dezelfde koers. De twee sporen weten per ontwerp niets van elkaar "
    "(par. 2, uitzondering prijsjacht), dus allebei de waarnemingen zijn toeval tot het tegendeel "
    "is gemeten. Twee dagen, drie bets; niets verzet.",
    role="meting: raken de twee sporen elkaar?")

zet("meetstand_naamkoppeling_run_b", "GEEN_ENKEL_DUEL_VERLOREN_op_een_schrijfwijze",
    "27 dec (Run B): 9 van de 9 duels gekoppeld van ESPN naar de football-data-stand EN van ESPN "
    "naar The Odds API, zonder een nieuwe alias. De drietrapsroute had trap 3 (aftrap + "
    "naamgelijkenis) nodig voor Südtirol/Sudtirol, Catanzaro/US Catanzaro 1929, Cesena/Cesena FC "
    "en Vicenza/L.R. Vicenza; dat is de route zoals bedoeld en geen verlies.",
    role="naamkoppeling daglijst -> football-data-stand en -> prijzen")

h["last_run"] = DAY + "T03:09:00+00:00"
h["last_run_run_b"] = {
    "datum": DAY, "run": "B", "bets": 2, "duels_in_het_venster": 9, "doorgerekend": 9,
    "meetrijen": 0, "gemarkeerd": 0, "prijsjachtsignalen": 2,
    "credits": {"uitgegeven": 3, "verspild": 0, "over": 6057},
    "bronnen_eens": "ESPN 9, The Odds API /events 9, BetExplorer 9 is_today-rijen",
    "afgewikkeld": "niets — de enige openstaande rij was de prijsjachtbet van Run A van "
                   "vanochtend (Coventry - Chelsea), en die trapt vanmiddag pas af",
    "bevinding": "Twee prijsjachtbets, allebei op het gelijkspel, en allebei wijzen ze tégen het "
                 "modelspoor in: dat geeft de X bij Modena 24,6% waar Pinnacle margevrij op 31,4% "
                 "staat, en bij Sampdoria 27,3% tegen 32,5%. Het spiegelbeeld van Run A van "
                 "vanochtend, waar de twee sporen op dezelfde selectie uitkwamen. Verder nul "
                 "meetrijen voor de tweede dag op rij — 108 selecties, hoogste +10,35 pp tegen een "
                 "lat van 12,0 — en een opvallend gelijkspelpatroon: in zes van de negen duels is "
                 "de beste EV bij Unibet NL de X, en alle drie de positieve EV's zijn een "
                 "gelijkspel.",
}

json.dump(h, open(p, "w"), indent=1, ensure_ascii=False)
print("source-health.json bijgewerkt;", len(src), "bronnen")
