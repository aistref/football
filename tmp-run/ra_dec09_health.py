"""Stage 3 slot — `data/source-health.json` bijwerken met wat DEZE run gemeten heeft (§3).
Eén doorlopende tekst per bron, oudste feit eerst, niets dubbel (de schrijfwijze in `_doc`).
"""
import json
from datetime import datetime, timezone

P = "data/source-health.json"
sh = json.load(open(P))
S = sh["sources"]
NOW = datetime.now(timezone.utc).isoformat()


def bij(naam, status, detail, role=None, checked="2026-12-09"):
    src = S.setdefault(naam, {})
    src["status"] = status
    src["last_checked"] = checked
    if role:
        src["role"] = role
    # `detail` heeft drie vormen in dit bestand: een doorlopende string, een lijst met
    # blokken per run, en sinds Run B van 8 dec een dict met een sleutel per run. Alle drie
    # worden aangevuld en nooit overschreven — de vereniging van par. 3 Stage -2 geldt ook
    # binnen één bestand.
    KEY = "run_a_9_dec_2026"
    oud = src.get("detail")
    if isinstance(oud, dict):
        oud[KEY] = detail
    elif isinstance(oud, list):
        oud.append({"run": "A", "datum": "2026-12-09", "note": detail})
    elif isinstance(oud, str) and oud:
        src["detail"] = {"_eerder": oud, KEY: detail}
    else:
        src["detail"] = detail


bij("fotmob", "http_401_achtste_dag_vandaag_opnieuw_gemeten",
    "9 dec (run A): opnieuw gemeten en NIET uit dit bestand overgenomen — "
    "`api/data/matches?date=20261209` HTTP 401 en `api/data/leagues?id=47&season=2026/2027` "
    "HTTP 401. Achtste dag op rij.")

bij("understat", "http_200_maar_een_foutpagina_tweede_dag_identiek",
    "9 dec (run A): opnieuw gemeten, en exact dezelfde foutpagina als gisteren — 26.719 bytes "
    "op zowel `understat.com/league/EPL/2026` als `understat.com/`, met `/css/errors.css` en "
    "zonder `teamsData`. Twee dagen op rij dezelfde byteomvang, dus er is ook geen onderhoud "
    "dat vordert.")

bij("the_odds_api", "ok",
    "9 dec (run A): OK. 16 `/events`-aanroepen voor 0 credits, één bulk-aanroep "
    "(h2h+spreads+totals) voor de Championship à 3 credits, en 42 credits voor de twee "
    "slotkoersen van Stage 0. Quota 9.321 over bij de sleutelcontrole, 9.276 na de inkoop. "
    "EN EEN GAT, voor het eerst gemeten: het enige La Liga-duel van vandaag — Rayo Vallecano – "
    "Athletic Bilbao, de uitgestelde 8e speelronde, 20:00 NL — staat NIET in `/events`. Die "
    "lijst gaf 20 komende La Liga-events en begint op vrijdag 11 dec. Het duel is dus niet "
    "verkeerd gelabeld maar afwezig, en omdat `/odds` dezelfde eventlijst leest valt er ook "
    "niets in te kopen. Een uitgestelde speelronde kan bij deze bron dus volledig onzichtbaar "
    "zijn, en zonder de tweede fixturebron was dat niemand opgevallen.")

bij("betexplorer", "ok_en_vandaag_de_enige_bron_voor_een_duel_en_voor_twee_uitslagen",
    "9 dec (run A): OK — 16 slugs opgevraagd, alle 16 niet-leeg. Deze bron deed vandaag twee "
    "dingen die hij niet eerder deed. (1) Hij VOEGDE een duel toe in plaats van er een te "
    "bevestigen: Rayo Vallecano – Ath Bilbao, label 'Today 20:00' (CET, de meting van 8 dec op "
    "70 duels), 8e speelronde, 3 boeken — The Odds API heeft dat duel helemaal niet. Dat is "
    "precies waarvoor §3 Stage 1 een tweede bron voorschrijft, en het is het eerste geval. "
    "(2) Zijn resultatenpagina (`/results/`) leverde de twee eindstanden waarmee Stage 0 de "
    "meetstandrijen van 8 dec kon afwikkelen: QPR 0–1 Wolves en Ascoli 3–3 Juve Stabia. "
    "Vijf naamverschillen moesten met de hand worden gekoppeld, alle vijf hetzelfde patroon — "
    "BetExplorer laat het eerste woord weg waar The Odds API het voluit schrijft (Betis/Real "
    "Betis, Lens/RC Lens, Dortmund/Borussia Dortmund, Inter/Inter Milan, PSV/PSV Eindhoven) — "
    "plus Ath Bilbao/Athletic Bilbao. `meetstand.resolve` vangt alleen het omgekeerde (een "
    "plaatsnaam eráchter), dus deze vallen erbuiten en lezen zonder alias als een dekkingsgat.")

bij("footballdata_couk", "ok_maar_de_uitslagen_lopen_drie_dagen_achter",
    "9 dec (run A): OK als kansbron — La Liga (SP1) en Championship (E1) leverden beide schoten "
    "en alle vijf doorrekenbare duels zijn doorgerekend. Maar als UITSLAGBRON loopt hij achter: "
    "de laatste wedstrijd in E1 en I2 is van 6 december, dus de duels van 8 december stonden er "
    "nog niet in. Deze bron ververst een paar keer per week en niet dagelijks; voor het "
    "afwikkelen van de volgende ochtend is hij daarmee niet betrouwbaar. De negen Champions "
    "League-duels van vandaag zijn opnieuw niet door te rekenen — deze bron dekt uitsluitend "
    "nationale competities. Tweede Europese speelronde op rij die volledig buiten de meting valt.")

bij("meetstand", "nul_meetrijen_op_de_derde_dag_en_de_eerste_twee_clv_metingen",
    "9 dec (run A): 56 selecties in de koersband over 5 duels en GEEN ENKELE boven de lat van "
    "12,0 pp — dus nul meetrijen. De sterkste is 1X2 Bristol City @2,7444 (Betfair, 2,80 bruto) "
    "op +9,15 pp, 2,85 pp te weinig; op score is het Draw No Bet Bristol City @1,96 (Pinnacle) "
    "op +7,90 pp. En de eerste twee rijen van de reeks zijn afgewikkeld mét slotkoers: "
    "CLV −8,9% (QPR, verloren) en −9,0% (Juve Stabia, gewonnen). Dat is ver onder de −1,4% die "
    "de backtest van 6 dec voor deze methode voorspelde; met n=2 is dat geen reeks (§6d), maar "
    "het is wel de richting om op te letten. LET OP bij het lezen: de reeks staat in "
    "`shadow.py stats` alleen onder `--include-single`, want de meetstandrijen hebben "
    "`methods = 1`. Zonder die vlag lijkt de reeks leeg.",
    role="meetreeks §3")

bij("pinnacle_vergelijking", "drie_van_vijf_binnen_zes_procentpunt",
    "9 dec (run A): Pinnacle noteerde alle vier de Championship-duels; voor het La Liga-duel "
    "bestaat er geen Pinnacle-prijs en is het BetExplorer-marktgemiddelde gebruikt. Drie van de "
    "vijf zitten binnen 6 pp op de thuiskans (−1,50, −0,42, +1,81); de twee uitzonderingen zijn "
    "Rayo Vallecano +9,77 pp en Derby – Bristol City −7,79 pp. EN EEN VAL DIE ZICH VANDAAG "
    "WERKELIJK VOORDEED: de eerste versie van deze vergelijking koppelde het Odds-API-event op "
    "alleen de THUISPLOEG en pakte voor Preston North End het duel van zaterdag tegen "
    "Middlesbrough in plaats van dat van vandaag tegen Portsmouth. Dat zette de marktkans er "
    "25 procentpunt naast (15,2% in plaats van 30,2% thuis) en leek een vondst. De selectie zelf "
    "was niet geraakt — die koppelt op beide ploegen en vond alle vier exact — maar de "
    "terugvalregel daar deed hetzelfde en is deze run aangescherpt.")

bij("herijking_fitted_through", "acht_dagen_achter_door_de_bronstoring",
    "9 dec (run A): `fitted_through` staat nog op 2026-12-01, acht dagen vóór vandaag. "
    "`calibration.py settle` is deze run gedraaid en wikkelde 0 van de 123 openstaande "
    "waarnemingen af: het script haalt de eindstand via `settling.DayIndex` bij Fotmob en die "
    "geeft 401. `meta.py integriteit` meldt dit als overgeslagen `settle`, en dat is hier een "
    "vals alarm — de stap is gedraaid en had niets om mee te werken.")
bij("margelogboek", "staat_stil_op_2834_en_dat_groeit_niet_mee",
    "9 dec (run A): `margins.py stats` en `goalbias` melden opnieuw 0 duels met zowel een "
    "lambdapaar als een uitslag, en 2.834 overgeslagen — exact hetzelfde aantal als op 8 dec. "
    "Dat is geen toeval en geen nieuwe schade: de meetstand schrijft zijn lambdas weg onder "
    "`lambdas.schoten_xg` en `margins.py` leest `lambdas.xg`, dus de meetstandduels komen dit "
    "logboek niet binnen. Dat is juist — het is een andere methode en dus een andere populatie — "
    "maar het betekent ook dat deze twee controles stilstaan zolang Fotmob dicht is.")

sh["last_run"] = NOW
sh["updated"] = NOW
sh["last_run_run_a_history"] = (sh.get("last_run_run_a_history") or []) + [sh.get("last_run_run_a")]
sh["last_run_run_a"] = {
    "datum": "2026-12-09",
    "regime": "meetstand (§3), derde dag",
    "duels_in_het_venster": 14,
    "doorgerekend": 5,
    "niet_doorgerekend": 9,
    "niet_doorgerekend_reden": "de hele Champions League-ronde: football-data.co.uk dekt geen "
                               "kruis-grenstoernooi en Fotmob geeft 401",
    "selecties": 56,
    "bets": 0,
    "schaduwrijen": 0,
    "gemarkeerd_voor_slotkoers": 0,
    "hoogste_edge_pp": 9.15,
    "credits": {"uitgegeven": 45, "over": 9276, "plafond": 192},
    "bevinding": "nul meetrijen (niets boven de lat van 12,0 pp), de eerste twee CLV-metingen "
                 "van de meetreeks staan op −8,9% en −9,0%, en BetExplorer voegde een duel toe "
                 "dat The Odds API helemaal niet heeft",
}
json.dump(sh, open(P, "w"), indent=1, ensure_ascii=False)
print("bijgewerkt:", P)
