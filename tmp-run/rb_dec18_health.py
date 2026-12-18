"""Stage 3 slot — data/source-health.json bijwerken met wat deze run gemeten heeft.
`detail` is één doorlopende tekst per bron (zie `_doc`): aanvullen met ' || 18 dec (run B): ...',
niet een runverslag erachteraan plakken.
"""
import json
from datetime import datetime, timezone

P = "data/source-health.json"
d = json.load(open(P))
NU = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
d["updated"] = NU
d["last_run"] = NU

S = d["sources"]


def zet(naam, status, zin):
    b = S[naam]
    b["status"] = status
    b["last_checked"] = NU[:10]
    b["detail"] = (b.get("detail", "") + " || 18 dec (run B): " + zin).strip()


zet("the_odds_api", "ok",
    "api_check.py: 30 actieve voetbalcompetities, 25 van de 36 sportkeys van de repo actief, quota "
    "6.774 over / 13.226 gebruikt deze maand. /events over twaalf sportkeys kostte 0 en gaf vijf "
    "duels in het inzetvenster; vier bulk-aanroepen (h2h+spreads+totals, regio eu) à 3 credits = 12, "
    "6762 erna. Stage 0 had niets op te halen, dus geen slotkoerscredits. Vijf competities van deze "
    "runlijst hebben geen sportkey (CZE, CRO, HUN, ROU, KKD) — onveranderd sinds augustus, en "
    "vandaag kostbaar: elf van de zestien duels staan daar. Geen sleutel afgewezen.")
zet("betexplorer", "ok",
    "alle zeventien competitieslugs gaven 200 en nul onparsebare `when`-labels. De vijf duels van "
    "The Odds API exact bevestigd op aftraptijd, en elf duels erbij die /events niet kán hebben: "
    "Croatian HNL 1, Romanian SuperLiga 2, Keuken Kampioen Divisie 8. Dat bracht de dagomvang van "
    "vijf naar zestien — de grootste bijdrage van deze tweede bron sinds de meetstand begon. "
    "Levert daar ook het 1X2-marktgemiddelde voor het kalibratieblok van par. 6e.")
zet("fotmob", "http_403_achttiende_dag",
    "opnieuw gemeten via idcheck.py: HTTP 403 op alle 33 competitie-id's, beide seizoensnotaties. "
    "Achttiende dag op rij. Afsluitcode 0, dus geen blokkade in de zin van run-b.md — dit is de "
    "storing en geen fout id. Gevolg voor deze run: geen xG, geen context (poort 7 niet meetbaar), "
    "geen marktvorm en geen voorbeschouwingsblok.")
zet("footballdata_couk", "ok_maar_dekt_deze_runlijst_voor_een_kwart",
    "vier van de zestien duels in het venster doorgerekend. De schoten zitten alleen in de "
    "mmz4281-divisies; van de competities die vandaag spelen zijn dat er drie (Serie B I2, "
    "2. Bundesliga D2, English League One E2) met samen vier duels. Romanian SuperLiga en MLS "
    "staan in een extra bestand zonder schotenkolommen (3 duels); Keuken Kampioen Divisie en "
    "Croatian HNL kent de bron helemaal niet (9 duels, par. 3 Meetstand punt 2 noemt ze met naam). "
    "Geen naamkoppeling ontbrak.")
zet("understat", "niet_opgevraagd",
    "niet bevraagd. Understat dekt alleen PL, La Liga, Bundesliga, Serie A en Ligue 1 en heeft op "
    "deze runlijst dus geen enkele competitie. De stand van 18 dec (run A) staat hierboven.")
zet("espn_site_api", "niet_opgevraagd",
    "niet bevraagd: er was niets af te wikkelen. De enige openstaande pick en de twee openstaande "
    "schaduwrijen komen van Run A van vanochtend en hadden nog niet afgetrapt. De terugval in "
    "settling.DayIndex die Run A vanochtend heeft gebouwd is deze run dus niet getoetst.")

d["last_run_run_b"] = {
    "datum": "2026-12-18",
    "regime": "meetstand (par. 3), twaalfde dag · prijsjacht met echte bets, tweede dag",
    "duels_in_het_venster": 16,
    "doorgerekend": 4,
    "niet_doorgerekend": 12,
    "niet_doorgerekend_reden": "competities zonder schotenkolommen bij football-data.co.uk "
                              "(Keuken Kampioen Divisie 8, Romanian SuperLiga 2, Croatian HNL 1, "
                              "MLS 1)",
    "selecties": 56,
    "bets": 1,
    "schaduwrijen": 1,
    "gemarkeerd_voor_slotkoers": 1,
    "prijsjachtsignalen": 1,
    "hoogste_edge_pp": 16.57,
    "credits": {"uitgegeven": 12, "over": 6762, "plafond": 241},
    "bevinding": (
        "Zestien duels in het venster, de ruimste Run B-dag sinds de meetstand begon, en elf ervan "
        "komen uitsluitend van BetExplorer: The Odds API heeft voor Kroatië, Roemenië en de Keuken "
        "Kampioen Divisie geen sportkey. Diezelfde elf vallen buiten beide sporen — zonder "
        "Pinnacle- en Unibet-notering kan prijsjacht niets vergelijken, en zonder schotenkolommen "
        "kan de meetstand niets doorrekenen. De acht duels van de Keuken Kampioen Divisie zijn "
        "daarmee het grootste blinde blok van de meetstand tot nu toe. Van de vier duels die wél "
        "doorrekenden haalt er één de lat: Cottbus – Holstein Kiel, Double Chance Cottbus of "
        "gelijkspel @1,9604 op +16,57 pp. Anders dan bij de twee meetrijen van Run A wijst de "
        "splitsmethode daar dezelfde kant op en nog sterker (+29,01 pp), dus poort 5 zou hier open "
        "hebben gestaan. Prijsjacht gaf één signaal van de vijf duels met prijzen: Osnabrück bij "
        "Nürnberg @4,25 bij Unibet NL, +2,27% boven de margevrije Pinnacle-prijs en daarmee net "
        "boven de lat van 2,0%."
    ),
}
json.dump(d, open(P, "w"), indent=1, ensure_ascii=False)
print("bijgewerkt:", P)
for n in ("the_odds_api", "betexplorer", "fotmob", "footballdata_couk", "understat", "espn_site_api"):
    print(f"  {n:22s} {S[n]['status']}")
