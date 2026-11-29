"""§6b-3 — data/source-health.json bijwerken met wat DEZE run gemeten heeft.

Alles wat hier wordt gezet is een eigen waarneming van Run B van 29 nov 2026, geen overname. Het
blok `last_run_run_b` wordt vervangen en zijn vorige inhoud schuift gedateerd naar `history`, zoals
de merge-regel van §3 Stage -2 eist: bewaren naast elkaar, niets overschrijven.
"""
import json
from datetime import datetime, timezone

PAD = "data/source-health.json"
d = json.load(open(PAD))

NU = datetime.now(timezone.utc).isoformat()

blok = {
    "run": "B",
    "date": "2026-11-29",
    "matches_in_window": 51,
    "analysed": 46,
    "truncated": 0,
    "bets": 4,
    "qualified_not_published": 0,
    "credits": ("50 van een plafond van 4645 (27 bulk voor 9 competities + 23 event-BTTS); "
                "18553 over, 1447 gebruikt deze maand na deze run"),
    "note": (
        "VEERTIEN van de zeventien competities spelen, met 51 duels in het inzetvenster "
        "[08:00 NL 29 nov, 08:00 NL 30 nov): Allsvenskan 8, Série A (BRA) 6, Eliteserien 5, "
        "Czech First League 4, Greek Super League 4, Segunda División 4, Serie B 4, "
        "2. Bundesliga 3, Swiss Super League 3, Austrian Bundesliga 3, Croatian HNL 2, "
        "Hungarian NB I 2, Romanian SuperLiga 2, Keuken Kampioen Divisie 1. DE ZONDAGCAP VAN 55 "
        "BINDT NIET: 0 duels afgekapt, laagste datarijkdom in de run 4,75 en hoogste 8,0. "
        "ALLSVENSKAN SPEELT ZIJN LAATSTE SPEELRONDE: alle zestien ploegen staan op 29 van de 30 "
        "speeldagen en alle acht duels trappen om 15:00 NL gelijk af. Ook Série A (BRA) (37 van "
        "38) en Eliteserien (28 van 30) zitten aan het eind, dus `model.league_level` kiest voor "
        "die drie plus Austrian Bundesliga route `lopend`; `uplift_observations` laat negen van de "
        "veertien competities uit de gepoolde correctie (vijf zonder xG, vier met een rijp "
        "seizoen) en komt op factor 1,0395 over 70 speeldagen in vijf competities. "
        "Negen spelende competities hebben xG bij Fotmob (40 duels), vijf niet (11 duels: Czech "
        "First League, Croatian HNL, Hungarian NB I, Romanian SuperLiga, Keuken Kampioen Divisie "
        "— exact de vijf zonder sportkey bij The Odds API, dus die elf duels draaien op doelpunten "
        "als sterktemaat én op het gratis BetExplorer-marktgemiddelde met één markt en drie "
        "selecties). Tierverdeling over de 51 duels: 28 FULL, 18 LIGHT, 5 NONE. De vijf op NONE "
        "zijn alle vijf een GEMETEN weigering: Hajduk Split - Rudeš, Coritiba - Flamengo en "
        "Mirassol - Athletico Paranaense omdat Kroatië en Brazilië bij Fotmob geen gemeten "
        "divisiepaar hebben, Arezzo - Pisa en Magdeburg - Energie Cottbus omdat de degradant niet "
        "in de eindstand van de divisie erboven staat. 528 selecties doorgerekend over alle zes "
        "de markten op 46 duels; 403 (76%) sneuvelden op poort 5, 48 op de edge-afkapping, 24 op "
        "poort 8, 21 op de koersband, 21 op poort 7, 2 op poort 6, 0 op poort 9 en 9 bleven open. "
        "VIER GEPUBLICEERDE REGELS, DRIE BOVEN HUN EIGEN LAT: Malmö FF - Brommapojkarna Under 3.5 "
        "@1,6664 (+14,34 pp, haalt ook de verzwaarde Under-lat van 10,0), Sion - Young Boys Draw "
        "No Bet op FC Sion @1,8624 (+12,50 pp), Modena - Padova BTTS nee @2,00 (+9,92 pp), en "
        "Cádiz - Córdoba Under 3.5 @1,69 (+7,82 pp) volledig op rangorde (§5b) en dus ONDER de "
        "gewone drempel, waar poort 9 per ontwerp niet bijt. De lijstlengte bindt niet: drie "
        "duels hebben een selectie die alle negen poorten én de drempel haalt en er passen vier "
        "regels in, dus geen enkele gekwalificeerd_niet_gepubliceerd. MAX_LIGHT_IN_SHORTLIST "
        "bindt niet: alle vier FULL. De verdeling over de marktsoorten is 3 doelpunten tegen 1 "
        "uitkomst, scheef maar geen quotum (§1). "
        "De controle langs drie wegen op de drie stille competities (English League One, English "
        "League Two, MLS): idcheck.py 33/33 met afsluitcode 0, BetExplorer 17 van 17 eens met "
        "Fotmob (51 tegen 51 duels), runwindow.py voor het venster. Stage 0 had niets te doen "
        "(Run A had om 02:45 al afgewikkeld en de zes openstaande picks zijn vijf van Run A van "
        "vandaag plus Los Angeles FC - St. Louis City, dat 1,6 uur onderweg was); calibration.py "
        "settle en ctxlog.py settle zijn tóch gedraaid zoals §6b-5c/d van ELKE run eisen, en "
        "recalibrate.fitted_through staat op 2026-11-28, de vorige rundag. progress.py verify "
        "groen: 46 van 46 geanalyseerde duels hebben alle zes markten gehad. "
        "ÉÉN CONTEXTBLOK WAS ONVOLLEDIG: bij Cádiz - Córdoba geeft Fotmob voor de vermoedelijke "
        "opstelling van Cádiz `squad_value = 0.0` terug, waardoor `ctxlog.out_share` None geeft en "
        "de wedstrijd niet in het blessurelogboek komt (50 van 51 wél). Poort 7 staat daar open, "
        "zoals §1c voorschrijft bij een ontbrekende meting, en de gepubliceerde selectie is "
        "bovendien een Over/Under zonder kant, waar die poort altijd openstaat."
    ),
    "bevinding": (
        "29 nov 2026, Run B — DE UNDER-REEKS HAALT NU |t| = 2 OP FULL ÉN z = +5 OP DE "
        "SELECTIEMETING, EN PINNACLE IS HET VANDAAG HET HARDST ONEENS OP PRECIES DIE KANT. "
        "Drie cijfers, alle drie vandaag gemeten: (1) de FULL-Under-reeks in picks.jsonl staat op "
        "157 afgewikkelde picks, 70 winnaars, -25,87u = -16,5%, t = -2,18 — de ENIGE reeks in dit "
        "logboek die |t| = 2 haalt; over alle tiers samen 197 gevallen op -15,5% bij t = -2,30, "
        "tegen de Over-kant op 117 gevallen, +5,0%, t = +0,57. (2) `margins.py goalbias` meet op "
        "de 158 duels waarin werkelijk een Under is gespeeld +0,665 doelpunt per duel méér dan de "
        "eigen lambda zei, z = +5,02, terwijl de hele populatie van 2614 doorgerekende duels op "
        "+0,018 staat (z = +0,53) — selectie en geen rekenfout, en de z op de Under-kant is "
        "sinds gisteren van +4,92 naar +5,02 gelopen. (3) Per edge-band op FULL-Unders, niet "
        "cumulatief: 0-8 pp n=71 op -17,2%, 8-10 pp n=17 op -33,2%, 10-12 pp n=28 op -12,0%, "
        "12-14 pp n=20 op -14,5%, 14+ pp n=21 op -8,2%. De band 8-10 is nog steeds de slechtste, "
        "precies waar poort 9 hem heeft gekozen. "
        "WAT VANDAAG NIEUW IS, is de onafhankelijke toets. Over alle 36 (duel, lijn)-paren "
        "waarvoor Pinnacle totalen gaf staat de eigen P(Under) gemiddeld +1,90 pp boven "
        "Pinnacle's de-vigde P(Under) (21 van 36 erboven), bij een gemiddelde Pinnacle-marge van "
        "3,5%. De GROOTSTE afwijking van alle 36 staat op een gepubliceerde regel: Malmö FF - "
        "Brommapojkarna op de 3,25-lijn, eigen P(Under) 67,51% tegen Pinnacle 53,11%, dus "
        "+14,41 pp. Cádiz - Córdoba staat op +7,09 pp (hele lijn 3,0). Dat is §1g in zijn "
        "zuiverste vorm: het grootste geclaimde voordeel is de grootste afstand tot het scherpste "
        "publieke oordeel. "
        "EN ER ZIT EEN STRUCTUUR IN DIE AFWIJKING die niet eerder is opgeschreven: gesplitst naar "
        "lijnvorm staat de eigen P(Under) op de 8 ZUIVERE HALVE LIJNEN (geen pushmassa) op "
        "-0,33 pp tegenover Pinnacle (4 van 8 erboven), en op de 28 lijnen MET pushmassa (hele en "
        "kwartlijnen) op +2,54 pp (17 van 28 erboven). De afwijking zit dus in de verdeling van "
        "de kansmassa op een exact totaal en niet in het niveau van de lambdas. Dat is één dag en "
        "28 paren, dus het is een waarneming en geen conclusie, en §6g eist er maanden voor. "
        "TWEEDE WAARNEMING: de niveaucorrectie van 2 nov beweegt de goede kant op. Op de nu 638 "
        "duels met lambdas van ná 3 nov (gisteren 545) staat het gemiddelde totaal op -0,086 per "
        "duel (z = -1,16) en de fout op P(Under 2.5) op +0,95 pp (z = +0,48); gisteren was dat "
        "-0,097 en +1,94 pp. De fout op P(Under 2.5) is in één dag met 93 duels erbij gehalveerd. "
        "Beide z-waarden liggen onder 1,2 en de gepaarde toets wijst nog steeds geen variant aan "
        "die de lat haalt (`scale = 1.032` bovenop het huidige grid: -0,00054 bij t = -0,41). "
        "WAT NIET IS GEDAAN: geen poort, lat, gewicht of drempel aangeraakt, geen marktquotum, en "
        "geen van de twee Under-regels weggehaald — alle poorten stonden open en de rangorde wees "
        "ze aan. De vraag of poort 9 breder moet gelden is van 22 t/m 26 november voorgelegd en "
        "door Run B van 27 nov teruggetrokken naar owner=ik; §1h/§6c/§9 verbieden herhaling en ze "
        "is niet herhaald. NIETS VERZET."
    ),
    "sources_deze_run": {
        "fotmob": ("ok; 2 daglijsten (29 en 30 nov), standen van 14 competities over 2 seizoenen, "
                   "context van 51 van 51 duels zonder fout (50 ervan volledig genoeg voor "
                   "ctxlog — Cádiz - Córdoba geeft squad_value 0.0 voor de thuisploeg), "
                   "marktvorm van 46, voorbeschouwing van 4 van 4"),
        "betexplorer": ("ok; fixturepagina voor alle 14 de spelende competities, en als tweede "
                        "bron 17 van 17 competities eens met Fotmob op 51 tegen 51 duels"),
        "the_odds_api": ("ok; 44 actieve voetbalcompetities, 18603 over bij de start. 9 "
                         "bulkaanroepen h2h+spreads+totals (27 credits) + 23 event-BTTS (23 "
                         "credits) = 50; 18553 over na deze run. 34 van 34 sportkeys van de repo "
                         "actief vandaag. Drie actieve sportkeys die de repo niet kent (Coupe de "
                         "France, 3. Liga, UEFA Nations League) — geen daarvan staat op een "
                         "runlijst, dus informatie en geen gat. Marktbalans met de ruimste "
                         "mogelijke marge gehaald: 9 van 9 inkoopbare competities kregen de "
                         "volledige bulk, dus alle negen hebben zowel een uitkomst- als een "
                         "doelpuntenmarkt"),
        "pinnacle": ("ok; 1X2 voor 36 van de 51 duels (gemiddelde marge 3,92%, gemiddelde "
                     "absolute afstand tot het Pinnacle-1X2-oordeel 4,88 pp) en totalen voor 36 "
                     "(duel, lijn)-paren (gemiddelde marge 3,5%). Op de totalen staat de eigen "
                     "P(Under) gemiddeld +1,90 pp boven Pinnacle (21 van 36 erboven); gesplitst "
                     "naar lijnvorm -0,33 pp op de 8 zuivere halve lijnen en +2,54 pp op de 28 "
                     "met pushmassa. De twee gepubliceerde Unders staan op +14,41 pp (Malmö FF - "
                     "Brommapojkarna, de grootste van alle 36) en +7,09 pp (Cádiz - Córdoba). Op "
                     "1X2 staan de grootste afstanden bij Ried - Hartberg (+17,01 pp op de "
                     "thuiszege), Salzburg - LASK (+13,96) en Sion - Young Boys (+12,56); die "
                     "laatste is een gepubliceerde regel"),
        "understat": ("niet nodig voor deze runlijst, maar tóch gemeten: alle vijf competities "
                      "(EPL, La_liga, Bundesliga, Serie_A, Ligue_1, seizoen 2026) geven HTTP 200 "
                      "met 26.719 bytes en geen JSON, 'UnderstatError: geen JSON terug'. EXACT "
                      "dezelfde bytelengte als op 26, 27 en 28 nov en als Run A van vandaag — "
                      "twaalfde aaneengesloten meting met hetzelfde foutbeeld, wat op een "
                      "blokkadepagina lijkt en niet op een server die eruit ligt. KOSTTE DEZE RUN "
                      "NIETS: geen van de veertien spelende competities van de Run B-lijst staat "
                      "bij Understat"),
        "api_football": ("sleutel ontbreekt — besluit van de gebruiker van 27 sep 2026, geen "
                         "storing en geen actiepunt (§3). De kanskant komt van Fotmob en "
                         "Understat; Fotmob leverde vandaag volledig, dus de uitzondering van §3 "
                         "punt 3 is niet aan de orde"),
    },
}

# Vorige snapshot gedateerd bewaren (§3 Stage -2: verenigen, niet overschrijven).
oud = {k: v for k, v in d.get("last_run_run_b", {}).items() if k != "history"}
hist = list(d.get("last_run_run_b", {}).get("history") or [])
if oud.get("date") and oud["date"] != blok["date"]:
    hist.insert(0, {"date": oud["date"],
                    "note": (f"Tekstblok van Run B van {oud['date']}, bewaard bij het bijwerken "
                             f"van {blok['date']}."),
                    "blok": oud})
d["last_run_run_b"] = {"history": hist, **blok}
d["last_run"] = NU
d["updated"] = NU
d["last_run_bevinding"] = blok["bevinding"]

# Scrape- en sleutelbronnen op het niveau van `sources` bijwerken met de eigen meting.
d["sources"].setdefault("fotmob", {})
d["sources"]["fotmob"].update({
    "status": "ok", "last_checked": blok["date"],
    "detail": ("29 nov (run B): ok. Twee daglijsten, standen van 14 competities over twee "
               "seizoenen, context van 51 van 51 duels zonder fout, marktvorm van 46 en "
               "voorbeschouwingsdata van 4 van 4. Eén contextblok was onvolledig voor het "
               "blessurelogboek: Cádiz - Córdoba geeft squad_value 0.0 voor de thuisploeg."),
})
d["sources"].setdefault("betexplorer", {})
d["sources"]["betexplorer"].update({
    "status": "ok", "last_checked": blok["date"],
    "detail": ("29 nov (run B): ok voor alle 14 de spelende competities van de Run B-lijst, en als "
               "tweede bron voor de vraag wélke duels er zijn 17 van 17 competities eens met "
               "Fotmob (51 tegen 51 duels)."),
})
d["sources"].setdefault("the_odds_api", {})
d["sources"]["the_odds_api"].update({
    "status": "ok", "last_checked": blok["date"],
    "detail": ("29 nov (run B): ok, 44 actieve competities, 18603 over bij de start en 18553 na "
               "deze run (50 credits: 9 bulk + 23 event-BTTS). 34 van de 34 sportkeys van de repo "
               "vandaag actief."),
})
d["sources"].setdefault("understat", {})
d["sources"]["understat"].update({
    "status": "geen_json", "last_checked": blok["date"],
    "detail": ("29 nov (run B): TWAALFDE AANEENGESLOTEN METING MET HETZELFDE FOUTBEELD. Alle vijf "
               "competities (EPL, La_liga, Bundesliga, Serie_A, Ligue_1, seizoen 2026) geven HTTP "
               "200 met 26.719 bytes en geen JSON — 'UnderstatError: geen JSON terug'. Exact "
               "dezelfde bytelengte als op 26, 27 en 28 nov en als Run A van vanmorgen, wat op "
               "een blokkadepagina lijkt en niet op een server die eruit ligt. Voor Run B kostte "
               "het niets: geen van de veertien spelende competities van deze lijst staat bij "
               "Understat."),
})

json.dump(d, open(PAD, "w"), ensure_ascii=False, indent=1)
print("source-health bijgewerkt; history van last_run_run_b heeft nu",
      len(d["last_run_run_b"]["history"]), "blokken")
