"""§6b-3 — data/source-health.json bijwerken met wat deze run werkelijk heeft gemeten."""
import json
from datetime import datetime, timezone

P = "data/source-health.json"
d = json.load(open(P))
nu = datetime.now(timezone.utc).isoformat()
d["updated"] = nu
d["last_run"] = nu
S = d["sources"]

def zet(key, **kw):
    S.setdefault(key, {}).update(kw)

zet("fotmob",
    status="http_401_token_vereist",
    last_checked="2026-12-02",
    role="xG, splits, fixtures, context, uitslagen",
    detail=(
        "2 dec (run A): OMGEVALLEN, EN DIT IS DE BRON WAARVAN §3 PUNT 3 ZEGT DAT HET OMVALLEN "
        "VOORAAN IN DE NOTIFICATIE MOET. Elk /api/data/-pad geeft HTTP 401 met de responsheader "
        "`x-mas-rejected: missing`: de API eist sinds vandaag een tokenheader die deze repo niet "
        "meestuurt. Nagetrokken op /api/data/matches?date=20261202, /api/data/leagues?id=<33 id's "
        "via idcheck.py> en /api/data/matchDetails. De homepage geeft HTTP 200, dus het is de API "
        "die dichtgaat en niet de site; de 401 komt van CloudFront met content-length 0 en "
        "x-client-version production:209cc7cf6914ff1861d761c688b4e41373288c51. "
        "GEEN CLOUDFLARE-CHALLENGE en geen js-only-pagina. "
        "Van 1 dec is nog niets te zien: de run van die dag haalde twee daglijsten, twee seizoenen "
        "Premier League-stand, de Championship-stand en de volledige wedstrijdcontext zonder fout. "
        "DE TOKENCONTROLE IS NIET OMZEILD (§3 Stage 3, 'Niet doen'): geen headless browser, geen "
        "challenge-solver, geen proxy; een poging om een alternatieve host na te trekken is door "
        "de omgeving geweigerd en niet herhaald. "
        "GEVOLG: geen xG -> model.analyze_match kan niet draaien -> poort 5 (beide methodes "
        "dezelfde kant op) structureel niet te halen -> elke wedstrijd data_tier NONE -> nul bets. "
        "Elf van de 37 scripts roepen www.fotmob.com/api/data/ aan."))

zet("understat",
    status="geen_json",
    last_checked="2026-12-02",
    detail=("2 dec (run A): VIJFTIENDE AANEENGESLOTEN METING MET HETZELFDE FOUTBEELD. "
            "/getLeagueData/EPL/2026 geeft 26.719 bytes zonder JSON. Dat dit al weken zo is was "
            "tot vandaag een ongemak; sinds Fotmob om is, is het de helft van de oorzaak dat er "
            "geen enkele xG-bron meer staat. De redundantie die §4 op 31 aug 2026 heeft ingebouwd "
            "is daarmee feitelijk weg."))

zet("xgscore", status="nul_regels", last_checked="2026-12-02",
    detail="2 dec (run A): fetch_today() geeft 0 regels, onveranderd sinds 20 sep 2026.")

zet("footballdata_couk",
    status="ok_en_de_enige_overgebleven_kansbron",
    last_checked="2026-12-02", role="prob (uitslagen + schoten + schoten op doel)",
    detail=("2 dec (run A): DE ENIGE ONAFHANKELIJKE KANSBRON DIE NOG STAAT. Lopend seizoen "
            "opgehaald voor 13 van de 16 competities van de Run A-runlijst, met schoten bij elk "
            "duel: Premier League 120 duels (t/m 29/11), La Liga 139 (30/11), Scottish "
            "Premiership 89 (29/11) - de drie die vandaag spelen - plus Serie A 130, Bundesliga "
            "99, Ligue 1 108, Championship 216, Eredivisie 126, Primeira Liga 107, Belgian Pro "
            "League 117, Super Lig 117. Denemarken en Polen komen uit de new/-bestanden en hebben "
            "GEEN schoten. De drie Europese toernooien dekt deze bron niet. "
            "WAT HIJ NIET HEEFT IS xG, en daarom levert hij geen bet: model.TeamStats vraagt "
            "xg/xga, en doelpunten daarvoor invullen maakt analyze_match en "
            "analyze_match_from_splits twee doorsnedes van DEZELFDE meting - precies wat §4 bij "
            "Fotmob-xG tegenover Fotmob-splits als niet-onafhankelijk aanmerkt. Poort 5 zou dan "
            "een echo van zichzelf zijn, en de lambdas in calibration.jsonl zouden op een andere "
            "grootheid komen te staan dan alle 3.335 eerdere wedstrijden."))

zet("footballdata_naamvarianten",
    status="gerepareerd",
    last_checked="2026-12-02",
    detail=("2 dec (run A) - NIEUWE BEVINDING EN GEREPAREERD, op precies de dag dat het uitmaakte. "
            "footballdata.KNOWN_COMPETITIONS werd opgezocht met .get(naam), zonder enige omzetting "
            "van naamvarianten. Twee namen van de Run A-runlijst vielen daardoor STIL buiten de "
            "dekking: 'Super Lig (TUR)' (de tabel schrijft 'Süper Lig (TUR)' met trema) en "
            "'Primeira Liga (POR)' (de tabel schrijft 'Liga Portugal (POR)'). De data lag er wel - "
            "T1 117 duels met schoten t/m 30/11, P1 107 duels met schoten t/m 30/11 - maar de "
            "dekkingstabel meldde 'niet gedekt door deze bron'. "
            "EXACT dezelfde stille faalvorm als oddsapi.NAME_ALIASES (21 nov 2026 gerepareerd, "
            "voor DEZELFDE Turkse competitie, aan de prijskant) en als het Serie B-id: de sleutel "
            "bestond al, de naam waarmee ernaar werd gezocht niet. "
            "Gerepareerd met footballdata.NAME_ALIASES + competition_spec(), zelfde opbouw als "
            "oddsapi.sport_key(): naam, dan aliastabel, dan een vergelijking zonder accenten en "
            "zonder hoofdletterverschil. Dekking ging van 11 naar 13 van de 16."))

zet("margelogboeken_live_afhankelijk",
    status="gat_blootgelegd_door_de_storing",
    last_checked="2026-12-02",
    detail=("2 dec (run A) - STRUCTURELE BEVINDING. margins.py stats, margins.py goalbias en "
            "gridfit.py measure gaven alle drie NUL duels ('2834 wedstrijd(en) zonder bruikbare "
            "eindstand overgeslagen'), waar dezelfde commando's op 1 dec nog over 2712 duels "
            "rekenden. Oorzaak is geen verloren data maar de plek waar de uitslag wordt bewaard: "
            "deze drie halen de eindstand ELKE RUN OPNIEUW op via settling.DayIndex() -> Fotmob, "
            "in plaats van hem een keer weg te schrijven. calibration.py settle doet het "
            "andersom (won komt in data/calibration.jsonl) en daarom bleef die reeks vandaag wel "
            "leesbaar: 10.005 uitkomsten. "
            "KOSTEN OP DEZE DAG: §6b-5f noemt margins.py stats 'de enige controle die ziet of het "
            "scoregrid de vorm van een uitslag goed heeft', §6b-5g noemt goalbias 'de enige "
            "controle die de doelpuntenkant per gespeelde kant uitsplitst', en §6g eist "
            "gridfit.py measure om LEVEL_SCALE te beoordelen. Alle drie vandaag niet te lezen. "
            "Reparatie vraagt geen besluit van de gebruiker: eindstand bij de lambdas "
            "wegschrijven. Staat als punt 2 in 'Wat ik nog moet doen'."))

zet("kalibratie_afwikkeling_zonder_fotmob",
    status="omgeleid_en_fitted_through_gehaald",
    last_checked="2026-12-02",
    detail=("2 dec (run A): calibration.py settle wikkelde 0 van de 99 open waarnemingen af - het "
            "leest de uitslagen via settling.DayIndex -> Fotmob -> 401 - en de fit van §1g zou "
            "daardoor op fitted_through = 2026-11-30 zijn blijven staan, terwijl §6b-5c eist dat "
            "dat getal op de vorige rundag of daarna staat. De 57 waarnemingen van 1 dec zijn "
            "daarom gevuld met de uitslagen uit het /scores-endpoint van The Odds API, met "
            "dezelfde regel als cmd_settle (won = 1.0 als outcome de werkelijke uitkomst is, "
            "anders 0.0; niets geraden). Resultaat: a=1.029, b=0.019 over 9564 gevallen t/m "
            "2026-12-01, en meta.py integriteit bevestigt 'bij de laatste rundag'. "
            "42 oudere waarnemingen (5 sep t/m 27 nov) blijven open: die staan in competities "
            "waarvoor vandaag geen /scores is opgevraagd."))

zet("the_odds_api", status="ok", last_checked="2026-12-02", role="odds",
    detail=("2 dec (run A): ok, 44 actieve competities, 34 van 34 sportkeys van de repo actief. "
            "19.977 over bij de start, 10 uitgegeven aan /scores voor Stage 0 (5 competities x 2), "
            "19.967 over aan het eind. DEZE RUN OOK ALS FIXTUREBRON GEBRUIKT: /events kost 0 "
            "credits (x-requests-last: 0 bij alle 16 aanroepen) en gaf de 16 duels in het "
            "inzetvenster die Fotmob niet meer kon geven. Dat is wat deze storing van een stille "
            "storing onderscheidde - zonder die tweede weg had de dekkingstabel 16x GEEN WEDSTRIJD "
            "gezegd en was een volledige Premier League-ronde als lege avond geboekt. "
            "Onbekende actieve sportkeys onveranderd: soccer_germany_liga3, "
            "soccer_spain_copa_del_rey, soccer_uefa_nations_league."))

zet("betexplorer", status="ok", last_checked="2026-12-02", role="odds",
    detail=("2 dec (run A): ok. fetch_league_fixtures gaf 29 rijen voor de Premier League en 16 "
            "voor de Scottish Premiership, met de duels van vandaag erin en met "
            "1X2-marktgemiddelden. De prijskant is dus volledig intact; alleen de kanskant is weg."))

zet("api_football", status="niet_gezet", last_checked="2026-12-02",
    detail=("2 dec (run A): API_FOOTBALL_KEY ontbreekt. Dat is een BESLUIT van de gebruiker van "
            "27 sep 2026 en geen storing - maar vandaag is voor het eerst de UITZONDERING van §3 "
            "punt 3 ingetreden: Fotmob levert niet meer, dus de gratis kansbronnen waarop dat "
            "besluit rustte staan er niet meer. De vraag is daarom eenmalig voorgelegd in het "
            "dagrapport onder 'Wat er nog moet gebeuren', met owner = besluit, met de "
            "uitdrukkelijke vermelding dat het besluit van 27 sep onder andere omstandigheden is "
            "genomen. Niet elke dag opnieuw stellen."))

zet("idcheck_tijdens_de_storing", status="33_van_33_maar_een_oorzaak",
    last_checked="2026-12-02",
    detail=("2 dec (run A): idcheck.py meldt '33 van de 33 id's levert geen bruikbare stand'. LEES "
            "DIT NIET ALS 33 FOUTE ID'S: elke regel is dezelfde FotmobError HTTP 401. De id's zijn "
            "niet gewijzigd, de bron antwoordt niet. De waarschuwing van het script ('een fout id "
            "levert GEEN foutmelding in Stage 1 maar een stille GEEN WEDSTRIJD') is vandaag "
            "omgekeerd nuttig: de storing bleef niet stil, omdat /events bij The Odds API de 16 "
            "duels wel zag."))

zet("stage_min_2_branchaudit",
    status="honderdvier_takken_main_is_superset_nul_te_mergen",
    last_checked="2026-12-02",
    detail=("2 dec (run A): de container kreeg de repo opnieuw als ONDIEPE kloon "
            "(--is-shallow-repository -> true); na git fetch --unshallow 823 commits en de audit "
            "met 'ondiepe kloon: false'. HEAD stond bij de start exact op origin/main (0 commits "
            "in beide richtingen). 104 takken per record op de inhoud vergeleken: picks.jsonl "
            "(631), context-log.jsonl (2876), calibration.jsonl (9988) en coverage.json VOLLEDIG. "
            "19 afwijkingen, geen ervan werk dat main mist: de 4 kale schaduwrijen van 3 okt zijn "
            "de BENOEMDE uitzondering van §3 Stage -2 (dubbeltelling, 7 nov verwijderd, niet "
            "aanvullen), de 15 bladpaden staan onder last_run_run_a/b/c en dat zijn momentopnamen "
            "die elke run worden overschreven, en sources.oddspapi is het bekende besluit van "
            "30 aug 2026. Geen enkele tak heeft een nieuwere _shared-rules.md of run-a.md dan "
            "main (per bestand op commitdatum nagegaan)."))

json.dump(d, open(P, "w"), indent=1, ensure_ascii=False)
print("source-health bijgewerkt;", len(S), "bronnen")
