"""§6b-3 — data/source-health.json bijwerken met wat Run B van 2 dec werkelijk heeft gemeten."""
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
        "2 dec (run B, tweede meting van de dag): ONVERANDERD OM. /api/data/matches?date=20261202 "
        "en /api/data/leagues?id=108 geven beide HTTP 401 met `x-mas-rejected: missing` en "
        "content-length 0; de homepage geeft HTTP 200 met 315.787 bytes. Ook de oude padvorm "
        "/api/matches?date=... is nagetrokken en geeft HTTP 404, dus er is geen tweede pad dat "
        "zonder token werkt. idcheck.py: 33 van de 33 id's zonder bruikbare stand, elke regel "
        "dezelfde 401. "
        "DIT IS DE BRON WAARVAN §3 PUNT 3 ZEGT DAT HET OMVALLEN VOORAAN IN DE NOTIFICATIE MOET, "
        "en dat is voor beide runs van vandaag gedaan. "
        "DE TOKENCONTROLE IS NIET OMZEILD (§3 Stage 3, 'Niet doen'): geen headless browser, geen "
        "challenge-solver, geen proxy. "
        "GEVOLG voor Run B: alle veertien duels in het inzetvenster op data_tier NONE, nul bets. "
        "Voor de vijf competities van deze runlijst zonder Fotmob-xG (CZE, CRO, HUN, ROU, KKD) is "
        "het verlies dubbel: daar kwam ook de DOELPUNTENstand met thuis/uit-splits van Fotmob, dus "
        "ook de LIGHT-route is weg."))

zet("understat",
    status="geen_json",
    last_checked="2026-12-02",
    detail=("2 dec (run B): /getLeagueData/EPL/2026 geeft HTTP 200 met 26.719 bytes en geen JSON — "
            "exact hetzelfde foutbeeld en dezelfde omvang als Run A vanmorgen meette, en de "
            "zestiende aaneengesloten meting. De redundantie die §4 op 31 aug 2026 inbouwde staat "
            "er dus feitelijk niet meer. (Understat dekt hoe dan ook geen enkele competitie van de "
            "Run B-runlijst: hij heeft alleen PL, La Liga, Bundesliga, Serie A en Ligue 1.)"))

zet("xgscore", status="nul_regels", last_checked="2026-12-02",
    detail="2 dec (run B): fetch_today() geeft 0 regels, onveranderd sinds 20 sep 2026.")

zet("footballdata_couk",
    status="ok_en_de_enige_overgebleven_kansbron",
    last_checked="2026-12-02", role="prob (uitslagen; schoten alleen in de mmz4281-divisies)",
    detail=("2 dec (run B): gemeten over de RUN B-runlijst, lopend seizoen. 13 van de 17 "
            "competities gedekt — en dat is 13 pas NA de reparatie van vandaag (zie "
            "footballdata_mls_bra), ervoor waren het 11. Met schoten: Greek Super League 83 duels "
            "(t/m 29/11), Segunda División 173 (30/11), Serie B 140 (30/11), 2. Bundesliga 117 "
            "(29/11), English League One 191 (28/11), English League Two 200 (28/11). Zonder "
            "schoten, uit de new/-bestanden: Eliteserien 224, Allsvenskan 240, Romanian SuperLiga "
            "136, Swiss Super League 90, Austrian Bundesliga 84, MLS 528, Série A (BRA) 370. "
            "NIET GEDEKT: Czech First League, Croatian HNL, Hungarian NB I en Keuken Kampioen "
            "Divisie — football-data.co.uk heeft die vier niet, in geen van beide vormen. "
            "WAT DIT VOOR VANDAAG BETEKENT: van de veertien duels in het inzetvenster liggen er "
            "13 in een gedekte competitie (3 MLS + 10 Série A) en 1 niet (Liberec – Ostrava, CZE). "
            "Maar juist MLS en Brazilië komen uit de new/-bestanden en hebben GEEN schoten, dus "
            "daar is de invoer uitsluitend de uitslag. Dat is de dunste van de drie soorten invoer "
            "die deze bron levert, en het is relevant voor het besluitpunt dat Run A vanmorgen "
            "heeft voorgelegd: uitweg (b) zou voor Run B vandaag een model op kále doelpunten "
            "betekenen, zonder schoten erbij."))

zet("footballdata_mls_bra",
    status="gerepareerd",
    last_checked="2026-12-02",
    detail=("2 dec (run B) — NIEUWE BEVINDING EN GEREPAREERD, en het is dezelfde stille faalvorm "
            "die Run A diezelfde ochtend voor TUR en POR repareerde. "
            "footballdata.KNOWN_COMPETITIONS had GEEN INGANG voor 'MLS (USA)' en 'Série A (BRA)', "
            "terwijl new/USA.csv en new/BRA.csv al jaren in EXTRA_FILES staan. competition_spec() "
            "gaf daar dus stil None en de dekkingstabel meldde 'niet gedekt door deze bron'. "
            "Gemeten bij het toevoegen: USA MLS 528 duels in seizoen 2026 t/m 29/11 (30 ploegen), "
            "Brazil Serie A 370 duels t/m 29/11 (20 ploegen). "
            "WAAROM HET VANDAAG UITMAAKTE: dit zijn exact de twee competities die vandaag op de "
            "Run B-runlijst spelen, met 13 van de 14 duels, op de dag dat deze bron de enige "
            "overgebleven onafhankelijke kansbron is. Zonder de reparatie zou het runrapport "
            "hebben gemeld dat er voor 13 van de 14 duels geen enkele bron meer was, terwijl de "
            "uitslagen er wel lagen. Dekking van de Run B-lijst: 11 -> 13 van de 17. "
            "LET OP: het verandert geen enkele bet en geen enkele kans. Het maakt de "
            "dekkingsmeting eerlijk; de poort blijft dicht omdat deze bron geen xG heeft."))

zet("the_odds_api", status="ok", last_checked="2026-12-02", role="odds",
    detail=("2 dec (run B): ok. 44 actieve competities, 34 van 34 sportkeys actief, 19.967 credits "
            "over en 33 gebruikt deze maand. ALS FIXTUREBRON GEBRUIKT voor de twaalf competities "
            "van de Run B-runlijst met een sportkey: /events kost 0 credits (x-requests-last: 0 bij "
            "elke aanroep) en gaf de 13 duels van MLS en Série A. DEZE RUN NUL CREDITS "
            "UITGEGEVEN: er stond niets open om af te wikkelen en er is geen oddsmarkt ingekocht. "
            "Onbekende actieve sportkeys onveranderd: soccer_germany_liga3, "
            "soccer_spain_copa_del_rey, soccer_uefa_nations_league."))

zet("betexplorer", status="ok", last_checked="2026-12-02", role="odds + fixtures",
    detail=("2 dec (run B): ok, en vandaag de ENIGE fixturebron voor de vijf competities van deze "
            "runlijst zonder sportkey. fetch_league_fixtures gaf 9 rijen Chance Liga (CZE), 6 "
            "Croatian HNL, 7 Hungarian NB I, 8 Romanian SuperLiga en 14 Keuken Kampioen Divisie. "
            "Daarvan stond er precies één op 'Today': Liberec – Ostrava, 18:00, met "
            "1X2-marktgemiddelde 1.46 / 4.30 / 5.84. Zonder deze bron was dat duel vandaag "
            "onzichtbaar geweest, want Fotmob gaf de daglijst niet."))

zet("api_football", status="niet_gezet", last_checked="2026-12-02",
    detail=("2 dec (run B): API_FOOTBALL_KEY ontbreekt, besluit van de gebruiker van 27 sep 2026. "
            "De uitzondering van §3 punt 3 is vanmorgen door Run A ingetreden en als eenmalig "
            "besluitpunt voorgelegd (owner = besluit). Run B STELT DIE VRAAG NIET OPNIEUW — §9 "
            "rem 3 en §1e: een besluitpunt gaat één keer naar de gebruiker. Hij staat vandaag "
            "alleen als openstaand gemeld, met de datum waarop hij is gesteld."))

zet("stage_min_2_branchaudit",
    status="honderdvijf_takken_main_is_superset_nul_te_mergen",
    last_checked="2026-12-02",
    detail=("2 dec (run B): de container kreeg de repo opnieuw als ONDIEPE kloon; na "
            "git fetch --unshallow 823 commits en de audit met 'ondiepe kloon: false'. "
            "105 takken per record op de inhoud vergeleken: picks.jsonl (631), "
            "context-log.jsonl (2876), calibration.jsonl (9988) en coverage.json VOLLEDIG. "
            "28 afwijkingen, geen ervan werk dat main mist: de 4 kale schaduwrijen van 3 okt "
            "(benoemde uitzondering van §3 Stage -2, niet aanvullen), 24 bladpaden onder "
            "last_run_run_a/b/c (momentopnamen die elke run worden overschreven) en "
            "sources.oddspapi (besluit 30 aug 2026). Daarnaast is onafhankelijk nagegaan dat "
            "main's picks.jsonl een SUPERSET is van alle 106 takken (0 ontbrekende picks) en dat "
            "de _shared-rules.md van main gelijk is aan die van de nieuwste afwijkende takken. "
            "LET OP VOOR EEN VOLGENDE RUN: main is op 21 nov 2026 met een AFGEKAPTE "
            "geschiedenis opnieuw begonnen (50 commits, oudste 21 nov). Alle takken van vóór die "
            "datum hebben daardoor een ONVERWANTE geschiedenis — git merge-base geeft niets en "
            "rev-list --count telt hun hele historie als 'eigen commits'. Dat is geen werk dat "
            "ontbreekt; vergelijk per record op de inhoud, zoals branchaudit.py doet."))

json.dump(d, open(P, "w"), indent=1, ensure_ascii=False)
print("source-health bijgewerkt;", len(S), "bronnen")
