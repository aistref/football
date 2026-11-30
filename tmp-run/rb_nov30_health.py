"""§6b-3 — data/source-health.json bijwerken met wat DEZE run gemeten heeft.

Alles wat hier wordt gezet is een eigen waarneming van Run B van 30 nov 2026, geen overname. Het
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
    "date": "2026-11-30",
    "matches_in_window": 4,
    "analysed": 3,
    "truncated": 0,
    "bets": 0,
    "qualified_not_published": 0,
    "credits": ("9 van een plafond van 9254 (3 bulkaanroepen h2h+spreads+totals voor de 3 "
                "inkoopbare competities, 0 event-BTTS want geen duel had een kandidaat-edge); "
                "18519 over, 1481 gebruikt deze maand na deze run"),
    "note": (
        "VIER van de zeventien competities spelen, met elk één duel in het inzetvenster "
        "[08:00 NL 30 nov, 08:00 NL 1 dec): Eliteserien (Lillestrøm - Hamarkameratene, 19:00 NL), "
        "Romanian SuperLiga (Universitatea Craiova - Dinamo București, 19:00 NL), Segunda División "
        "(Real Oviedo - Celta Fortuna, 20:30 NL) en Serie B (Catanzaro - Avellino, 20:30 NL). Dat "
        "is de KRAPSTE RUNLIJSTDAG VAN DE MAAND — maandag na een volle speelronde — en het is geen "
        "gat: de dertien stille competities zijn `GEEN WEDSTRIJD` (§3 Stage 2), langs drie "
        "onafhankelijke wegen nagetrokken (idcheck.py 33/33 met afsluitcode 0; de twee daglijsten "
        "van runwindow.py, 46 competities/89 duels op 30 nov en 42/139 op 1 dec; BetExplorer 17 "
        "van 17 competities eens met Fotmob, 4 tegen 4 duels). DE MAANDAGCAP VAN 40 BINDT NIET: "
        "0 duels afgekapt, laagste datarijkdom in de run 4,75 (Real Oviedo - Celta Fortuna) en "
        "hoogste 7,5 (Universitatea Craiova - Dinamo București). Alle vier de duels zijn "
        "`playable = True` en er is géén duel in een Amerikaanse tijdzone: MLS en Série A (BRA) "
        "spelen niet, dus de band van 00:00 tot 08:00 NL waar runwindow.py voor is gemaakt is "
        "vandaag leeg. "
        "ELITESERIEN ZIT AAN HET EIND VAN ZIJN KALENDERJAARSEIZOEN (28 van 30 speeldagen), dus "
        "`model.league_level` kiest daar route `lopend` en haalt het niveau rechtstreeks uit het "
        "lopende seizoen (thuis 1,933 / uit 1,444 / basis 1,720) in plaats van uit vorig seizoen × "
        "de gepoolde uplift. Romanian SuperLiga krijgt óók `lopend` omdat het doelpuntgemiddelde "
        "daar de noemer is. `uplift_observations` laat daarmee twee van de vier competities uit de "
        "pool (Eliteserien rijp seizoen, Romanian SuperLiga geen xG) en komt op factor 1,0323 over "
        "30 speeldagen in twee competities. "
        "DRIE COMPETITIES HEBBEN xG BIJ FOTMOB (Eliteserien 59, Segunda División 140, Serie B 86) "
        "en één niet (Romanian SuperLiga 189 — exact de enige zonder sportkey bij The Odds API, "
        "dus dat duel draait op doelpunten als sterktemaat én op het gratis "
        "BetExplorer-marktgemiddelde over 16 boeken met één markt en drie selecties). "
        "Tierverdeling over de vier duels: 1 FULL, 2 LIGHT, 1 NONE. "
        "DRIE VAN DE VIER DUELS GAAN LANGS DE OMREKENING VAN §4. Lillestrøm staat niet in de "
        "Eliteserien-stand van 2025 en is omgerekend uit de 1. Divisjon (aanval 1,815, verdediging "
        "0,375 over 30 duels; factor van de eigen meting van 9 okt 2026, n=22) naar 1,089/0,598 — "
        "BEIDE binnen het gemeten bereik, dus LIGHT en niet NONE. Bij Real Oviedo - Celta Fortuna "
        "moeten BEIDE ploegen worden omgerekend: Oviedo als degradant uit La Liga (0,508/1,172 "
        "over 38 duels) valt binnen het bereik van SP1/SP2 down, maar Celta Fortuna's verdediging "
        "van 1,042 valt BUITEN 0,498-0,925 van het paar LaLiga2/Primera Federación. Dat geeft "
        "data_tier NONE, en dat is een GEMETEN weigering en geen gat: §4 eist dat een omrekening "
        "buiten haar bereik luidruchtig faalt in plaats van stil te gokken. "
        "28 selecties doorgerekend over alle zes de markten op 3 duels; 21 (75%) sneuvelden op "
        "poort 5 (tweede_methode), 5 op poort 7 (context), 1 op de koersband, 1 op de "
        "edge-afkapping en 0 op poort 6, 8 of 9. "
        "NUL GEPUBLICEERDE REGELS, en per duel een andere reden. (1) Lillestrøm - Hamarkameratene "
        "levert de hoogste edge van de dag (+3,98 pp op '1' @1,6762 — Matchbook, beurs, 1,69 "
        "bruto) maar POORT 7 STAAT DICHT op de thuiskant: 3,9 dagen rust tegen 9,1 bij HamKam, dus "
        "≤ 4 dagen én ≥ 2 dagen minder dan de tegenstander, exact het ruststcriterium van §1c. "
        "(2) Bij Universitatea Craiova - Dinamo București zijn alle drie de 1X2-selecties NEGATIEF "
        "(-2,23, -3,12, -3,33 pp) en vallen ze bovendien op poort 5. (3) Real Oviedo - Celta "
        "Fortuna is NONE en wordt niet doorgerekend. (4) Catanzaro - Avellino is het enige "
        "FULL-duel en zijn sterkste selectie (Over 2.5 @1,882, +1,80 pp) heeft ALLE NEGEN POORTEN "
        "OPEN — `failed_gate` is `edge`, en dat is onder §5b geen poort meer — maar haalt de "
        "ONDERGRENS van de rangorde niet: `toplist.NEAR` eist 3,0 pp op FULL. "
        "DE LIJSTLENGTE BINDT DUS NIET: nul gekwalificeerde selecties buiten de lijst, nul "
        "`lijstlengte`-rijen erbij, en nul nieuwe schaduwrijen (de NEAR-drempel van §6d is "
        "dezelfde grens, dus wat te zwak is om te spelen is ook te zwak om te loggen). "
        "Stage 0 had niets af te wikkelen: Run A had om 02:33 al afgewikkeld, en de twee "
        "openstaande picks zijn van Run A van vandaag met een aftrap die nog 17 uur weg is. "
        "calibration.py settle en ctxlog.py settle zijn tóch gedraaid zoals §6b-5c/d van ÉLKE run "
        "eisen; recalibrate.fitted_through staat op 2026-11-29, de vorige rundag. progress.py "
        "verify groen: 3 van 3 geanalyseerde duels hebben alle zes markten gehad, 1 overgeslagen "
        "zonder kansbron (tier NONE), 0 afgekapt. "
        "ÉÉN CONTEXTBLOK WAS ONVOLLEDIG VOOR HET BLESSURELOGBOEK: bij Real Oviedo - Celta Fortuna "
        "geeft Fotmob voor Celta Fortuna `squad_value = 0.0` (een beloftenelftal zonder "
        "marktwaarde), waardoor `ctxlog.out_share` None geeft en de wedstrijd niet in "
        "context-log.jsonl komt (3 van 4 wél). Dat is de juiste richting: een meting die er niet "
        "is, is geen bewijs van een probleem (§1c)."
    ),
    "bevinding": (
        "30 nov 2026, Run B — EEN RUN MET VIER DUELS EN NUL BETS, EN DE INTERESSANTE WAARNEMING "
        "IS DAT DE PINNACLE-TOETS OP DE UNDER-KANT VANDAAG DE ANDERE KANT OP WIJST DAN DE REEKS. "
        "De reeks zelf staat onverminderd scheef en is vandaag opnieuw gemeten: de FULL-Under-"
        "reeks in picks.jsonl staat op 161 afgewikkelde picks, 71 winnaars, -28,20u = -17,5%, "
        "t = -2,35 — nog steeds de enige reeks in dit logboek die |t| = 2 haalt; over alle tiers "
        "samen 201 gevallen op -16,3% bij t = -2,46, tegen de Over-kant op 120 gevallen, +7,0%, "
        "t = +0,80. `margins.py goalbias` meet op de 161 duels waarin werkelijk een Under is "
        "gespeeld +0,661 doelpunt per duel méér dan de eigen lambda zei, z = +5,04, tegen +0,012 "
        "(z = +0,35) over alle 2700 doorgerekende duels — selectie en geen rekenfout. "
        "MAAR DE ONAFHANKELIJKE TOETS VAN VANDAAG WIJST ANDERSOM. Over de twee (duel, lijn)-paren "
        "waarvoor Pinnacle totalen gaf staat de eigen P(Under) gemiddeld -2,59 pp ÓNDER Pinnacle's "
        "de-vigde P(Under), 0 van 2 erboven: op de 3,25-lijn van Lillestrøm - Hamarkameratene "
        "eigen 49,3% tegen 53,2% (-3,86 pp, kwartlijn met pushmassa) en op de 2,5-lijn van "
        "Catanzaro - Avellino eigen 46,5% tegen 47,8% (-1,33 pp, zuivere halve lijn), bij "
        "Pinnacle-marges van 3,3% en 3,6%. Gisteren stond diezelfde meting op +1,90 pp over 36 "
        "paren, met +2,54 pp op de lijnen MET pushmassa en -0,33 pp op de zuivere halve. Vandaag "
        "staat de kwartlijn juist het laagst. TWEE PAREN IS NIETS — §6d eist er ~30 — dus dit is "
        "een waarneming en geen kering, en het is precies de reden om haar op te schrijven in "
        "plaats van haar op te tellen bij gisteren. "
        "TWEEDE WAARNEMING, EN DIE IS MINDER GUNSTIG DAN GISTEREN: de niveaucorrectie van 2 nov "
        "beweegt vandaag VAN nul af in plaats van ernaartoe. Op de nu 724 duels met lambdas van ná "
        "3 nov (gisteren 638) staat het gemiddelde totaal op -0,097 per duel (z = -1,40) en de "
        "fout op P(Under 2.5) op +1,39 pp (z = +0,76); gisteren was dat -0,086 en +0,95 pp, en "
        "voor de correctie +0,100 (z = +1,93) en -2,35 pp. De fout op P(Under 2.5) is in één dag "
        "met 86 duels erbij dus weer opgelopen van +0,95 naar +1,39 pp. Beide z-waarden liggen "
        "onder 1,5 en de gepaarde toets wijst nog steeds geen variant aan die de lat haalt "
        "(`scale = 1.032` bovenop het huidige grid: -0,00460 bij t = -2,16; de drie "
        "`narrow`-varianten alle drie negatief). §6g schrijft hier niets anders voor dan meten, en "
        "er is dus niets gedaan. "
        "DERDE WAARNEMING: op een dag met vier duels sneuvelt 75% van de selecties op poort 5, en "
        "dat is het normale beeld van deze runlijst — niet een eigenschap van vandaag. "
        "WAT NIET IS GEDAAN: geen poort, lat, gewicht of drempel aangeraakt, geen enkele parameter "
        "verzet, en geen bet geforceerd om het format te vullen. Nul bets is een geldige uitkomst "
        "(§1). De vraag over een bredere poort 9 is van 22 t/m 26 november voorgelegd en door Run "
        "B van 27 nov teruggetrokken naar owner=ik; §1h/§6c/§9 verbieden herhaling en ze is niet "
        "herhaald. NIETS VERZET."
    ),
    "sources_deze_run": {
        "fotmob": ("ok; 2 daglijsten (30 nov en 1 dec), standen van 4 competities over 2 "
                   "seizoenen plus 2 lagere divisies voor de omrekening (1. Divisjon NOR, Primera "
                   "Federación ESP groep 1) en La Liga voor de degradant, context van 4 van 4 "
                   "duels zonder fout (3 ervan volledig genoeg voor ctxlog — Celta Fortuna heeft "
                   "squad_value 0.0), marktvorm van 3, geen voorbeschouwing want geen bets"),
        "betexplorer": ("ok; fixturepagina voor alle 4 de spelende competities (9 tot 17 rijen per "
                        "competitie) en als tweede bron 17 van 17 competities eens met Fotmob op "
                        "4 tegen 4 duels in het venster"),
        "the_odds_api": ("ok; 43 actieve voetbalcompetities, 18528 over bij de start en 1472 "
                         "gebruikt deze maand. 3 bulkaanroepen h2h+spreads+totals (9 credits) en "
                         "0 event-BTTS, want geen enkel duel had een kandidaat-edge; 18519 over "
                         "na deze run. 33 van de 34 sportkeys van de repo vandaag actief — de "
                         "Belgian Pro League staat als niet-actief, en die staat niet op de "
                         "Run B-lijst. Drie actieve sportkeys die de repo niet kent (3. Liga, "
                         "Copa del Rey, UEFA Nations League) — geen daarvan staat op de "
                         "Run B-runlijst, dus informatie en geen gat. Marktbalans gehaald: 3 van "
                         "3 inkoopbare competities kregen de volledige bulk, dus alle drie hebben "
                         "zowel een uitkomst- als een doelpuntenmarkt"),
        "pinnacle": ("ok; 1X2 voor 2 van de 4 duels (gemiddelde marge 3,70%, gemiddelde absolute "
                     "afstand tot het Pinnacle-1X2-oordeel 2,88 pp — de kleinste van de maand) en "
                     "totalen voor 2 (duel, lijn)-paren. Op de totalen staat de eigen P(Under) "
                     "gemiddeld -2,59 pp ÓNDER Pinnacle (0 van 2 erboven): -3,86 pp op de "
                     "3,25-lijn van Lillestrøm - Hamarkameratene en -1,33 pp op de 2,5-lijn van "
                     "Catanzaro - Avellino. Op 1X2 staan de afwijkingen op de thuiszege van "
                     "Lillestrøm (+4,18 pp) en Catanzaro (+4,44 pp). Universitatea Craiova en "
                     "Real Oviedo hebben geen Pinnacle-prijzen in de responsen (geen sportkey "
                     "respectievelijk tier NONE)"),
        "understat": ("niet nodig voor deze runlijst, maar tóch zelf gemeten: alle vijf "
                      "competities (EPL, La_liga, Bundesliga, Serie_A, Ligue_1, seizoen 2026) "
                      "geven HTTP 200 met 26.719 bytes en geen JSON, 'UnderstatError: geen JSON "
                      "terug'. EXACT dezelfde bytelengte als op 26 t/m 29 nov en als Run A van "
                      "vandaag — DERTIENDE aaneengesloten meting met hetzelfde foutbeeld, wat op "
                      "een blokkadepagina lijkt en niet op een server die eruit ligt. KOSTTE DEZE "
                      "RUN NIETS: geen van de vier spelende competities van de Run B-lijst staat "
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
    "detail": ("30 nov (run B): ok. Twee daglijsten, standen van 4 competities over twee "
               "seizoenen plus drie divisies voor de omrekening van §4, context van 4 van 4 duels "
               "zonder fout en marktvorm van 3. Eén contextblok was onvolledig voor het "
               "blessurelogboek: Celta Fortuna (beloftenelftal) heeft squad_value 0.0."),
})
d["sources"].setdefault("betexplorer", {})
d["sources"]["betexplorer"].update({
    "status": "ok", "last_checked": blok["date"],
    "detail": ("30 nov (run B): ok voor alle 4 de spelende competities van de Run B-lijst, en als "
               "tweede bron voor de vraag wélke duels er zijn 17 van 17 competities eens met "
               "Fotmob (4 tegen 4 duels)."),
})
d["sources"].setdefault("the_odds_api", {})
d["sources"]["the_odds_api"].update({
    "status": "ok", "last_checked": blok["date"],
    "detail": ("30 nov (run B): ok, 43 actieve competities, 18528 over bij de start en 18519 na "
               "deze run (9 credits: 3 bulkaanroepen, 0 event-BTTS want geen kandidaat-edge). 33 "
               "van de 34 sportkeys van de repo vandaag actief; de Belgian Pro League staat als "
               "niet-actief en staat niet op de Run B-lijst."),
})
d["sources"].setdefault("understat", {})
d["sources"]["understat"].update({
    "status": "geen_json", "last_checked": blok["date"],
    "detail": ("30 nov (run B): DERTIENDE AANEENGESLOTEN METING MET HETZELFDE FOUTBEELD. Alle vijf "
               "competities (EPL, La_liga, Bundesliga, Serie_A, Ligue_1, seizoen 2026) geven HTTP "
               "200 met 26.719 bytes en geen JSON — 'UnderstatError: geen JSON terug'. Exact "
               "dezelfde bytelengte als op 26 t/m 29 nov en als Run A van vanmorgen, wat op een "
               "blokkadepagina lijkt en niet op een server die eruit ligt. Voor Run B kostte het "
               "niets: geen van de vier spelende competities van deze lijst staat bij Understat."),
})

json.dump(d, open(PAD, "w"), ensure_ascii=False, indent=1)
print("source-health bijgewerkt; history van last_run_run_b heeft nu",
      len(d["last_run_run_b"]["history"]), "blokken")
