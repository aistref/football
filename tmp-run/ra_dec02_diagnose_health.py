"""De gemeten oorzaken per bron in source-health.json, op verzoek van de gebruiker (2 dec 2026).

Vervangt statussen die conform Stage 3 maanden zijn overgenomen zonder opnieuw te kijken.
Drie ervan bleken onjuist. Alles gemeten met tmp-run/ra_dec02_bronnen_diagnose.py: alleen
statuscode, headers en de eerste bytes van het antwoord. Geen omzeiling.
"""
import json
from datetime import datetime, timezone

P = "data/source-health.json"
d = json.load(open(P))
d["updated"] = datetime.now(timezone.utc).isoformat()
S = d["sources"]
def zet(k, **kw): S.setdefault(k, {}).update(kw)

zet("fotmob", status="http_401_x_mas_vereist_extern_bevestigd", last_checked="2026-12-02",
    oorzaak_gemeten="2026-12-02",
    detail=(
      "2 dec (run A, diagnose op verzoek van de gebruiker): OORZAAK VASTGESTELD EN EXTERN "
      "BEVESTIGD. Fotmob heeft de verplichte `x-mas`-controle aangezet op de publieke "
      "/api/data/-endpoints, volgens een extern bugrapport per 2026-12-02 00:00 UTC. Dat sluit "
      "exact aan op onze eigen meting: de run van 1 dec haalde alles binnen, de run van 2 dec om "
      "02:06 UTC niets. "
      "FOUTBEELD: HTTP 401, content-type application/json, content-length 0, header "
      "`x-mas-rejected: missing`, via CloudFront, x-client-version "
      "production:209cc7cf6914ff1861d761c688b4e41373288c51. GEEN Cloudflare-challenge, GEEN "
      "bot-muur, GEEN rate limit: een lege 401 omdat een headertoken ontbreekt. "
      "De homepage geeft 200 met 315.784 bytes, dus de site leeft; alleen de API-route is dicht. "
      "HET TOKEN IS CLIENT-SIDE GEGENEREERD door hun eigen versluierde JS en per verzoek anders. "
      "Het namaken is dus (a) omzeiling van een toegangscontrole, wat §3 Stage 3 verbiedt, en (b) "
      "fragiel: het is geen sleutel en kan elke dag veranderen. NIET DOEN. "
      "Of het tijdelijk is, is van buiten niet te zien; het externe rapport laat dat open."))

zet("understat", status="site_offline_onderhoudspagina", last_checked="2026-12-02",
    oorzaak_gemeten="2026-12-02",
    detail=(
      "2 dec (run A, diagnose): DE OORZAAK IS IETS ANDERS DAN 'GEEN JSON' EN DAT IS NU ECHT "
      "GEMETEN. understat.com serveert op ELKE url exact hetzelfde antwoord: HTTP 200, 26.719 "
      "bytes, md5 7942487b2c - voor /getLeagueData/EPL/2026, voor /league/EPL, voor de homepage "
      "EN voor een verzonnen pad dat niet bestaat. De zichtbare tekst van die pagina is in zijn "
      "geheel: 'Understat.com We will come back soon'. Geen JSON.parse, geen teamsData, geen "
      "datesData. "
      "Dit is dus GEEN blokkade van ons en geen gewijzigd responsformaat, maar een "
      "ONDERHOUDS-/OFFLINEPAGINA die de eigenaar voor de hele site heeft gezet. Daar is van onze "
      "kant niets aan te doen en niets aan te repareren; hij komt terug of hij komt niet terug. "
      "De 14 eerdere metingen 'geen JSON' waren het symptoom; dit is de oorzaak."))

zet("xgscore", status="LEEFT_parser_was_stuk_en_is_gerepareerd", last_checked="2026-12-02",
    oorzaak_gemeten="2026-12-02",
    detail=(
      "2 dec (run A, diagnose): DE BRON WAS NOOIT DICHT - ONS PARSEN WAS STUK, en dat staat sinds "
      "20 sep 2026 ten onrechte als 'levert nul regels' geboekt. GEMETEN: "
      "https://xgscore.io/predictions/today geeft HTTP 200 met 188.930 bytes en eerst 11 "
      "fixtureblokken. Van de zes patronen in scripts/xgscore.py matchten er vier nog (tijd 11x, "
      "kans 11x, markering 33x, vertrouwen 11x); `_LINK_RE` en `_ODDS_RE` gaven 0. "
      "OORZAAK: xGscore heeft op beide elementen een `jsaction`-attribuut bijgeschreven, en beide "
      "patronen ankerden op een aanhalingsteken met direct daarachter de >. "
      "was: href=\"/.../preview\"><span>  -  is: href=\"/.../preview\" jsaction=\"click:;\"><span> "
      "was: xgs-odds-format-decimal\"><strong  -  is: xgs-odds-format-decimal\" "
      "jsaction=\"mouseover:;click:;\"><strong "
      "EEN wijziging bij de bron, TWEE gebroken selectors, en omdat `_parse` alle velden eist "
      "voordat het een rij accepteert viel elke rij stil weg. Niets klaagt bij een lege lijst: "
      "dezelfde stille faalstand als het Serie B-id en calibration.py settle (§6b-5c). "
      "GEREPAREERD: beide patronen laten nu [^>]* toe tussen het aanhalingsteken en de >. "
      "fetch_today() geeft weer 11 voorspellingen, inclusief de duels van vandaag "
      "(R. Sociedad - Real Madrid, Barcelona - Atletico, Chelsea - Crystal Palace, ...). "
      "ANTI-CIRCULARITEIT (§2) NAGETROKKEN OP DE METHODETEKST, zoals §2 eist: /how-it-works "
      "beschrijft xG van alle gespeelde duels -> categorieen (thuis/uit/onderling/vergelijkbare "
      "tegenstanders) -> neuraal netwerk -> verwachte doelpunten -> correctie voor blessures, "
      "schorsingen, vorm en motivatie -> Poisson -> uitkomstkansen. ODDS WORDEN NERGENS ALS "
      "INVOER GENOEMD; de koerslijn die ze tonen is hun eigen UITVOER ('As a result we get the "
      "odds line'). Dat is het verschil met prognosist, dat 'odds and market movement' zelf als "
      "invoer noemt en daarom in coverage.json op blends_market_data=true staat. "
      "WAT DIT WEL EN NIET IS: ze publiceren per duel een VERWACHTE SCORE server-side in de HTML "
      "('Match Score Prediction 1.1 3.0' voor R. Sociedad - Real Madrid), en dat is het soort "
      "invoer dat de xG-methode mist. Maar het is een lambdapaar van een DERDE PARTIJ en geen "
      "team-xG waaruit model.analyze_match zijn eigen lambdas berekent, en hun competitielijst "
      "bevat 8 competities (EPL, La Liga, Serie A, Liga Portugal, Brazil Serie A, Denmark "
      "Superliga, Norway Eliteserien, Ukraine Premier League) - GEEN Scottish Premiership, dus 6 "
      "van de 16 duels van vandaag blijven onbedekt. Het is 1 onafhankelijke input, dus hoogstens "
      "LIGHT (§4). Of de routine op de lambdas van een derde mag rekenen in plaats van op eigen "
      "team-xG is een BESLUIT van de gebruiker en geen reparatie; een run doet dat niet op eigen "
      "initiatief."))

for k, det in {
  "fbref": "403, 5.742 bytes, Cloudflare 'Just a moment...'-challenge met challenge-platform-script",
  "footystats": "403, 5.607 bytes, zelfde Cloudflare-challengepagina",
  "forebet": "403, 5.756 bytes, zelfde Cloudflare-challengepagina",
  "predictz": "403, 5.624 bytes, zelfde Cloudflare-challengepagina",
  "oddschecker": "403, 5.679 bytes, zelfde Cloudflare-challengepagina",
  "betfair_blog": "403, 5.682 bytes, zelfde Cloudflare-challengepagina",
}.items():
    zet(k, status="cloudflare_challenge", last_checked="2026-12-02", oorzaak_gemeten="2026-12-02",
        detail=(f"2 dec (run A, diagnose): opnieuw gemeten in plaats van overgenomen. {det}. "
                "Alle zes geven een challengepagina van 5,6-5,8 kB, dus het is dezelfde muur en "
                "niet zes verschillende storingen. Dit zijn de bronnen die §3 Stage 3 met zoveel "
                "woorden NIET omzeild wil hebben; de status is de uitkomst. "
                "Fotmob hoort NIET in deze groep: dat is een tokeneis op een API, geen "
                "browser-challenge."))

zet("bbc_sport", status="OK_de_oude_status_blocked_was_ONJUIST", last_checked="2026-12-02",
    oorzaak_gemeten="2026-12-02",
    detail=("2 dec (run A, diagnose): DE OPGESLAGEN STATUS WAS FOUT. bbc_sport stond sinds 8 aug "
            "2026 op `blocked` en is daarna vier maanden lang 'niet opnieuw geprobeerd (bekende "
            "status)'. Vandaag gemeten: HTTP 200, 422.633 bytes, en ALLE ZEVEN proefploegen van "
            "vandaag staan server-side in de HTML (Liverpool, Sunderland, Brentford, Arsenal, "
            "Kilmarnock, Hibernian, Barcelona) - inclusief de Schotse, die geen andere "
            "fixturebron van ons dekt. Er is geen blokkade. "
            "LET OP WAT DIT NIET ZEGT: ploegnamen in de HTML is geen bewijs dat de daglijst te "
            "ontleden is; er is geen parser voor deze bron en die is dus ook niet getest. Het "
            "zegt wel dat 'blocked' onwaar was, en dat is het punt."))

zet("flashscore", status="deels_server_side_js_only_was_te_streng", last_checked="2026-12-02",
    oorzaak_gemeten="2026-12-02",
    detail=("2 dec (run A, diagnose): HTTP 200, 546.060 bytes, geen JS-huls gevonden, en vijf van "
            "de zeven proefploegen van vandaag staan server-side in de HTML (de twee Schotse "
            "niet - de homepage toont een selectie competities). De status `js_only` uit augustus "
            "is daarmee te streng; gedeeltelijk server-side is niet hetzelfde als leeg. Geen "
            "parser gebouwd of getest."))

zet("sportinglife", status="ok_data_in_next_data", last_checked="2026-12-02",
    oorzaak_gemeten="2026-12-02",
    detail=("2 dec (run A, diagnose): HTTP 200, 509.046 bytes, alle zeven proefploegen van vandaag "
            "aanwezig, en de pagina draagt een __NEXT_DATA__-blok - dus de daglijst zit als JSON "
            "in de HTML en hoeft niet uit opmaak te worden gevist. Geen parser gebouwd of getest."))

zet("oddsportal", status="deels_server_side", last_checked="2026-12-02",
    oorzaak_gemeten="2026-12-02",
    detail=("2 dec (run A, diagnose): de competitiepagina van de Premier League geeft HTTP 200 met "
            "885.492 bytes en de vier geteste ploegen van vandaag staan erin, naast een "
            "self.__next_f-huls. De meting van 8 aug ('200 maar de wedstrijden van vandaag staan "
            "er niet in') gold de Eredivisie-pagina. Niet langer een platte `js_only`. De "
            "prijskant is sowieso gedekt door The Odds API en BetExplorer, dus hier is geen "
            "behoefte aan."))

zet("matchbook_blog", status="http_530_server_down", last_checked="2026-12-02",
    oorzaak_gemeten="2026-12-02",
    detail=("2 dec (run A, diagnose): HTTP 530 met een antwoord van 17 bytes. Dat is een "
            "serverfout aan hun kant (origin niet bereikbaar) en geen blokkade van ons. Staat zo "
            "sinds 20 sep 2026."))

zet("pinnacle_articles", status="http_404_pagina_bestaat_niet_meer", last_checked="2026-12-02",
    oorzaak_gemeten="2026-12-02",
    detail=("2 dec (run A, diagnose): HTTP 404 met 44.737 bytes - een nette "
            "'niet gevonden'-pagina die zich in de browser vult. /betting-articles/soccer/ is "
            "opgeheven, geen blokkade. De KOERSEN van Pinnacle komen wel binnen via The Odds API "
            "en dat is waar §3 Stage 5 stap 2 ze voor gebruikt."))

zet("prognosist", status="werkt_maar_uitgesloten_door_regel", last_checked="2026-12-02",
    oorzaak_gemeten="2026-12-02",
    detail=("2 dec (run A, diagnose): HTTP 200, 142.599 bytes, geen blokkade - deze bron WERKT. "
            "Hij is uitgesloten door §2 en niet door een storing: prognosist noemt zelf 'team "
            "form, xG, odds and market movement' als invoer voor zijn modelkans, dus dat getal is "
            "een verkapte afgeleide van de markt en telt niet als schone onafhankelijke input "
            "(coverage.json: blends_market_data=true). Onbruikbaar om de juiste reden."))

zet("bronnendiagnose_2_dec_2026", status="uitgevoerd_op_verzoek",
    last_checked="2026-12-02",
    detail=("2 dec (run A): de gebruiker vroeg waarom Fotmob dicht zit en waarom de andere "
            "bronnen onbruikbaar zijn. Alle 20 bronnen opnieuw gemeten met "
            "tmp-run/ra_dec02_bronnen_diagnose.py (statuscode, headers, eerste bytes, "
            "foutbeeldherkenning). UITKOMST: 3 statussen waren ONJUIST of te streng (bbc_sport "
            "stond op `blocked` maar geeft 200 met alle proefploegen; flashscore en oddsportal "
            "stonden op `js_only` maar leveren deels server-side), 1 bron was helemaal niet dicht "
            "maar had een gebroken parser (xgscore, gerepareerd), en 1 oorzaak was fundamenteel "
            "anders dan geboekt (understat is niet 'geen JSON' maar een offlinepagina voor de hele "
            "site). "
            "DE LES: Stage 3 schrijft voor een bekende status over te nemen om tijd te sparen, en "
            "dat is verstandig op een dag dat de analyse doorloopt - maar vier maanden niet kijken "
            "levert boeken op die niet meer kloppen. Vijf van de twintig regels waren onjuist, "
            "allemaal in de richting 'dichter dan het is'."))

json.dump(d, open(P, "w"), indent=2, ensure_ascii=False)
print("source-health bijgewerkt met de gemeten oorzaken")
