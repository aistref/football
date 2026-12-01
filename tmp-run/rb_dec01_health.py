"""§6b-3 — data/source-health.json bijwerken met wat DEZE run gemeten heeft.

Alles wat hier wordt gezet is een eigen waarneming van Run B van 1 dec 2026, geen overname. Het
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
    "date": "2026-12-01",
    "matches_in_window": 23,
    "analysed": 18,
    "truncated": 0,
    "bets": 2,
    "qualified_not_published": 0,
    "credits": ("19 van een plafond van 322 (2 bulkaanroepen h2h+spreads+totals voor de 2 "
                "inkoopbare competities = 6 credits, plus 13 event-BTTS voor de 13 duels met een "
                "kandidaat-edge = 13 credits); 19977 over, 23 gebruikt deze maand na deze run. "
                "HET MAANDBUDGET IS OP 1 DECEMBER TERUGGEZET: bij de start 19996 over en 4 "
                "gebruikt, tegen 18528/1472 gisteren, en het plafond ging daarmee van 9254 naar "
                "322 omdat suggest_cap over 31 resterende dagen verdeelt in plaats van over 1."),
    "note": (
        "TWEE van de zeventien competities spelen, met samen DRIEËNTWINTIG duels in het "
        "inzetvenster [08:00 NL 1 dec, 08:00 NL 2 dec): English League One (12) en English "
        "League Two (11). Dat is het omgekeerde beeld van gisteren (vier duels over vier "
        "competities) en het is een volle Engelse midweekronde: 21 van de 23 duels trappen om "
        "20:45 NL af, met Leyton Orient - Peterborough United om 20:00 en Reading - Doncaster "
        "Rovers om 21:00. De vijftien stille competities zijn `GEEN WEDSTRIJD` (§3 Stage 2) en "
        "geen gat, langs DRIE onafhankelijke wegen nagetrokken: idcheck.py 33/33 met afsluitcode "
        "0, de twee daglijsten van runwindow.py, en BetExplorer per competitie (12 en 11 rijen "
        "voor vandaag, exact de aantallen van Fotmob). DE DINSDAGCAP VAN 40 BINDT NIET: 0 duels "
        "afgekapt, laagste datarijkdom in de run 5,0 (Oxford United - Sheffield Wednesday) en "
        "hoogste 8,0 (Accrington Stanley - Crewe Alexandra en York City - Shrewsbury Town). Alle "
        "23 duels zijn `playable = True` en er is géén duel in een Amerikaanse tijdzone: MLS en "
        "Série A (BRA) spelen niet, dus de band van 00:00 tot 08:00 NL waar runwindow.py voor is "
        "gemaakt is vandaag leeg. "
        "BEIDE SPELENDE COMPETITIES HEBBEN xG BIJ FOTMOB (24 ploegen in 2025/2026 en in "
        "2026/2027), dus geen van de vijf LIGHT-competities van prompts/run-b.md komt vandaag aan "
        "de orde. Beide staan op 17 van de 46 speeldagen, ruim onder de helft, dus "
        "`model.league_level` koos voor beide de route `vorig+uplift`; de gepoolde "
        "vroeg-seizoensfactor is 1.0925 (gepoold 1.1142 over 34 speeldagen, 2 competities) en er "
        "is geen competitie overgeslagen in de pool. "
        "DE GROOTSTE OMREKENINGSGROEP VAN DE REEKS: ELF van de 23 duels hebben minstens één "
        "ploeg die niet in de stand van 2025/2026 van zijn eigen divisie staat. Zes daarvan "
        "rekenen door en komen op LIGHT uit; VIJF komen op `tier = NONE` en die vijf vallen om "
        "TWEE VERSCHILLENDE REDENEN weg, en dat onderscheid hoort erbij. DRIE op "
        "`conversion_in_range` (de Coventry-val): Cambridge United - Leicester City, "
        "Chesterfield - Exeter City en Crawley Town - Port Vale — de omrekening lukt wel maar "
        "valt buiten het bereik waarover de factor is gemeten. TWEE op een ontbrekende divisie "
        "ONDER de League Two: Cheltenham Town - Rochdale en York City - Shrewsbury Town, want "
        "Rochdale en York City zijn uit de National League ingestroomd en `promotion.TIER2` heeft "
        "geen paar voor `League Two (ENG)`. DAT TWEEDE IS EEN BRONGRENS EN GEEN OPENSTAAND WERK, "
        "dezelfde soort als bij de Kroatische tweede divisie (§4): zonder stand van de National "
        "League is er niets om van om te rekenen, en een gepoolde factor erop zetten is wat §2 "
        "en §4 verbieden. "
        "TIERVERDELING: 12 FULL, 6 LIGHT, 5 NONE. 274 selecties doorgerekend over ALLE ZES de "
        "markten (1X2 54, Asian Handicap 82, Over/Under 86, BTTS 26, Draw No Bet 20, Double "
        "Chance 6) en `progress.py verify` is groen: alle 18 geanalyseerde duels hebben alle zes "
        "de markten gehad. "
        "TWEE GEPUBLICEERDE REGELS, BEIDE OP RANGORDE (§5b) EN BEIDE ONDER HUN EIGEN LAT. "
        "1. Gillingham - Swindon Town, Over 2.5 @1,7742 (Matchbook, beurs: 1,79 bruto na 2% "
        "commissie), FULL, my_prob 63,6%, edge +7,24 pp tegen een lat van 8,0, selection_score "
        "4,605. 2. Oxford United - Sheffield Wednesday, Asian Handicap Oxford United -0.25 "
        "@1,93 (Pinnacle), LIGHT, my_prob 63,7%, edge +11,91 pp tegen een lat van 16,0, "
        "selection_score 3,795. `MAX_SHORTLIST` is 2 op dinsdag en er waren precies twee regels, "
        "dus DE LIJSTLENGTE BOND NIET en er komt geen `lijstlengte`-rij bij (die reeks blijft op "
        "36, waarvan 35 afgewikkeld, +15,6%). "
        "POORT 5 IS VANDAAG DE HELE RUN: van de 274 selecties vielen er 209 (76%) af op "
        "`tweede_methode`, tegen 31 op `edge`, 25 op `underdog`, 8 op `odds` en 1 op "
        "`robuustheid`. Dat aandeel is hoog — in de grote competities ligt het op de helft tot "
        "tweederde — en het is te begrijpen uit deze twee divisies: ploegen liggen qua sterkte "
        "dicht bij elkaar en de thuis/uit-reeksen zijn kort, dus de xG-methode en de "
        "splitsmethode lopen vaker uiteen. Bij Gillingham - Swindon Town is dat zichtbaar: op het "
        "TOTAAL zijn de twee methodes het eens (3,21 tegen 3,37 verwachte doelpunten) en over de "
        "UITSLAG spreken ze elkaar vierkant tegen (xG maakt Gillingham de sterkste met 1,809 "
        "tegen 1,397, de splits maken Swindon de sterkste met 1,396 tegen 1,975) — en daarom "
        "staat de bet uit dat duel op het doelpuntentotaal en niet op een kant. "
        "POORT 8 hield 9 selecties tegen en POORT 9 NUL: er stond geen enkele FULL-Under in de "
        "band 8-10 pp waar die poort bindt. DE TWEE STERKSTE SELECTIES VAN DE RUWE LIJST (§5a) "
        "zijn allebei door poort 8 gestopt: Walsall +0.25 bij Newport County (+12,24 pp, score "
        "8,261) en Mansfield Town +0.75 tegen Stockport County (+9,83 pp, score 6,222), beide op "
        "de underdog-kant onder UNDERDOG_FLOOR. Zonder poort 8 waren dát de twee regels van "
        "vandaag geweest. "
        "VIER NIEUWE SCHADUWRIJEN. "
        "STAGE 0 WIKKELDE NIETS AF en dat is de juiste uitkomst: `ledger.py open` en `shadow.py "
        "open` gaven beide nul, `picks.jsonl` had GEEN ENKELE openstaande pick (631 regels, 2 "
        "open na deze run en dat zijn de twee van vandaag), en de ene openstaande schaduwrij is "
        "van Run A van vandaag (Coventry City - Ipswich Town, -20,9u na aftrap). Er is dus niets "
        "blijven liggen op een andere tak. `calibration.py settle` en `ctxlog.py settle` zijn "
        "tóch gedraaid zoals §6b-5c/d van élke run eisen, beide met nul afwikkelingen, en de "
        "controle aan het ene getal dat §6b-5c voorschrijft staat goed: "
        "`recalibrate.load_fit().fitted_through` = 2026-11-30, de vorige rundag."
    ),
    "bevinding": (
        "DE PINNACLE-TOETS OP DE UNDER-KANT WIJST IN DEZE TWEE DIVISIES DUIDELIJK DE ANDERE KANT "
        "OP DAN DE UNDER-REEKS VAN §6g. Over 18 (duel, lijn)-paren staat de eigen P(Under) "
        "gemiddeld -2,55 pp ÓNDER Pinnacle, met maar 5 van de 18 erboven; uitgesplitst -3,53 pp "
        "over de 4 zuivere halve lijnen en -2,27 pp over de 14 lijnen met push. De scherpste "
        "gevallen zijn Grimsby Town - Colchester United (-14,89 pp op de 3,0-lijn) en Oldham "
        "Athletic - Bristol Rovers (-9,17 pp op 2,5). Het model verwacht hier dus MEER doelpunten "
        "dan de scherpste bookmaker, terwijl §6g zegt dat P(Under) structureel te HOOG staat. "
        "LEES DIT NIET ALS 'DE SCHEEFSTAND IS WEG': het is één dag en 18 paren, §6d eist ~30 "
        "afgewikkelde gevallen, en de meting die telt staat onveranderd — `margins.py goalbias` "
        "geeft Under gespeeld +0,661 doelpunt over 161 gevallen bij z = +5,04, en in picks.jsonl "
        "staat de FULL-Under op 161 afgewikkelde picks met -17,5%. WAT HET WEL IS: een waarneming "
        "die uit dezelfde richting komt als de niveaucorrectie LEVEL_SCALE = 1.032 van 2 nov, en "
        "die het vermelden waard is. EEN RUN VERZET HIER NIETS OP EIGEN INITIATIEF (§1h, §6g). "
        "Op 1X2 is de afstand tot Pinnacle met 3,25 pp over 18 duels gewoon en de Pinnacle-marge "
        "4,76%; het grootste verschil staat op de twee gepubliceerde duels én op Newport County - "
        "Walsall (-10,56 pp op de thuiszege) en Oxford United (+11,75 pp), dus juist waar de "
        "edges zitten — de bekende vorm van §1g."
    ),
    "sources_deze_run": {
        "fotmob": ("ok; 2 daglijsten (1 en 2 dec), standen van 2 competities over 2 seizoenen "
                   "plus de Championship (48) en League One (108) voor de omrekening van §4, "
                   "context van 23 van 23 duels zonder fout (22 ervan volledig genoeg voor "
                   "ctxlog), marktvorm van 18 duels en voorbeschouwing van 2 van 2 bets zonder "
                   "fout. Dit is de bron waarvan §3 punt 3 zegt dat zijn uitval vooraan in de "
                   "notificatie hoort; hij staat volledig overeind."),
        "betexplorer": ("ok; fixturepagina voor beide spelende competities (13 rijen per "
                        "competitie, waarvan 12 en 11 vandaag) en als tweede bron voor de vraag "
                        "wélke duels er zijn 2 van 2 competities eens met Fotmob op 23 tegen 23 "
                        "duels in het venster. Leverde ook het gratis 1X2-marktgemiddelde (8 tot "
                        "16 boeken per duel) voor §6e en poort 8."),
        "the_odds_api": ("ok; 43 actieve voetbalcompetities, 19996 over bij de start en 4 gebruikt "
                         "deze maand — HET BUDGET IS OP 1 DECEMBER TERUGGEZET. 2 bulkaanroepen "
                         "h2h+spreads+totals (6 credits) en 13 event-BTTS (13 credits) voor de 13 "
                         "duels met een kandidaat-edge; 19977 over na deze run, 19 van een "
                         "plafond van 322. 33 van de 34 sportkeys van de repo vandaag actief — de "
                         "Belgian Pro League staat als niet-actief en staat niet op de Run B-lijst, "
                         "dus het kost deze run niets. Drie actieve sportkeys die de repo niet "
                         "kent (3. Liga GER, Copa del Rey ESP, UEFA Nations League) — geen daarvan "
                         "staat op de Run B-runlijst, dus informatie en geen gat. MARKTBALANS "
                         "GEHAALD: 2 van 2 inkoopbare competities kregen de volledige bulk, dus "
                         "beide hebben zowel een uitkomst- als een doelpuntenmarkt. De beste prijs "
                         "lag gemiddeld +6,28% boven het BetExplorer-marktgemiddelde over 18 "
                         "duels (4,54% tot 9,31%)."),
        "pinnacle": ("ok; 1X2 voor 13 van de 23 duels (gemiddelde marge 4,76%, gemiddelde absolute "
                     "afstand tot het Pinnacle-1X2-oordeel 3,25 pp) en totalen voor 18 (duel, "
                     "lijn)-paren. OP DE TOTALEN STAAT DE EIGEN P(Under) GEMIDDELD -2,55 pp ÓNDER "
                     "PINNACLE (5 van 18 erboven) — zie `bevinding`. Scherpste afwijkingen: "
                     "Grimsby Town - Colchester United -14,89 pp, Oldham Athletic - Bristol Rovers "
                     "-9,17 pp, Gillingham - Swindon Town -8,44 pp; grootste plus Huddersfield "
                     "Town - Stevenage +6,75 pp. De vijf duels op tier NONE hebben geen eigen "
                     "kans en staan dus niet in de vergelijking. HARDE GRENS (§2): deze prijs zit "
                     "niet in `my_prob` en niet in `prob_sources`."),
        "understat": ("niet nodig voor deze runlijst, maar tóch zelf gemeten: alle vijf "
                      "competities (EPL, La_liga, Bundesliga, Serie_A, Ligue_1, seizoen 2026) "
                      "geven HTTP 200 met 26.719 bytes en geen JSON, 'UnderstatError: geen JSON "
                      "terug'. EXACT dezelfde bytelengte als op 26 nov t/m 30 nov — VEERTIENDE "
                      "aaneengesloten meting met hetzelfde foutbeeld, wat op een blokkadepagina "
                      "lijkt en niet op een server die eruit ligt. KOSTTE DEZE RUN NIETS: Understat "
                      "dekt alleen PL, La Liga, Bundesliga, Serie A en Ligue 1, en geen van de "
                      "twee Engelse divisies van vandaag staat erbij — dat is per ontwerp zo (§4) "
                      "en geen uitval die het tier heeft geraakt."),
        "api_football": ("sleutel ontbreekt — besluit van de gebruiker van 27 sep 2026, geen "
                         "storing en geen actiepunt (§3). De kanskant komt van Fotmob en "
                         "Understat; Fotmob leverde vandaag volledig, dus de uitzondering van §3 "
                         "punt 3 is niet aan de orde."),
    },
    "artifact": "https://claude.ai/artifact/2dJZtV7Fg5AKwz7sNCx2AW",
    "dagrapport_markdown": ("https://github.com/aistref/football/blob/main/runs/"
                            "2026-12-01-run-b.dagrapport.md"),
}

# Vorige snapshot gedateerd bewaren (§3 Stage -2: verenigen, niet overschrijven).
oud = {k: v for k, v in d.get("last_run_run_b", {}).items() if k != "history"}
hist = list(d.get("last_run_run_b", {}).get("history") or [])
if oud:
    hist.append(oud)
d["last_run_run_b"] = {"history": hist, **blok}
d["last_run"] = NU
d["updated"] = NU
d["last_run_bevinding"] = blok["bevinding"]

# Scrape- en sleutelbronnen op het niveau van `sources` bijwerken met de eigen meting.
d["sources"].setdefault("fotmob", {})
d["sources"]["fotmob"].update({
    "status": "ok", "last_checked": blok["date"],
    "detail": ("1 dec (run B): ok. Twee daglijsten, standen van 2 competities over twee seizoenen "
               "plus de Championship en League One voor de omrekening van §4, context van 23 van "
               "23 duels zonder fout, marktvorm van 18 en voorbeschouwing van 2 van 2 bets."),
})
d["sources"].setdefault("betexplorer", {})
d["sources"]["betexplorer"].update({
    "status": "ok", "last_checked": blok["date"],
    "detail": ("1 dec (run B): ok voor beide spelende competities van de Run B-lijst, en als "
               "tweede bron voor de vraag wélke duels er zijn 2 van 2 competities eens met "
               "Fotmob (23 tegen 23 duels; 12 en 11 per competitie)."),
})
d["sources"].setdefault("the_odds_api", {})
d["sources"]["the_odds_api"].update({
    "status": "ok", "last_checked": blok["date"],
    "detail": ("1 dec (run B): ok, 43 actieve competities. HET MAANDBUDGET IS TERUGGEZET: 19996 "
               "over bij de start en 19977 na deze run (19 credits: 2 bulkaanroepen en 13 "
               "event-BTTS). 33 van de 34 sportkeys van de repo vandaag actief; de Belgian Pro "
               "League staat als niet-actief en staat niet op de Run B-lijst."),
})
d["sources"].setdefault("understat", {})
d["sources"]["understat"].update({
    "status": "geen_json", "last_checked": blok["date"],
    "detail": ("1 dec (run B): VEERTIENDE AANEENGESLOTEN METING MET HETZELFDE FOUTBEELD. Alle vijf "
               "competities (EPL, La_liga, Bundesliga, Serie_A, Ligue_1, seizoen 2026) geven HTTP "
               "200 met 26.719 bytes en geen JSON — 'UnderstatError: geen JSON terug'. Exact "
               "dezelfde bytelengte als op 26 t/m 30 nov, wat op een blokkadepagina lijkt en niet "
               "op een server die eruit ligt. Voor Run B kostte het niets: geen van de twee "
               "spelende competities van deze lijst staat bij Understat."),
})

json.dump(d, open(PAD, "w"), ensure_ascii=False, indent=1)
print("source-health bijgewerkt; history van last_run_run_b heeft nu",
      len(d["last_run_run_b"]["history"]), "blokken")
