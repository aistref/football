"""Clubnamen koppelen tussen de bronnen — de aliastabel en de normalisatie.

**Verhuisd uit `tmp-run/ra_names.py` op 5 oktober 2026 (Run B), en het is geen opruimklus.**
De tabel hieronder stond in een wegwerpbestand in `tmp-run/`, dus alleen de runscripts konden
hem gebruiken: een module in `scripts/` kan niet uit `tmp-run/` importeren. Gevolg was dat
`scripts/settling.py` — de module die beslist of een pick afwikkelbaar is en met welke uitslag
— zijn eigen, veel simpelere naamkoppeling had: exacte naam, en anders de eerste zes letters
van beide namen als voorvoegsel. Dat bridget "Swansea" naar "Swansea City" niet eens, laat
staan "PSG" naar "Paris Saint-Germain".

**Wat dat heeft gekost, in cijfers van vandaag.** 141 van de 3831 waarnemingen in
`data/calibration.jsonl` stonden onafgewikkeld — 47 wedstrijden over dertien rundagen van
22 augustus tot 3 oktober, allemaal competities uit Run A en Run C. Dat logboek is sinds
20 september de bron van de herijking van §1g (zie de docstring van `recalibrate.observations`),
dus die 47 wedstrijden ontbreken in de fit die élke gepubliceerde bet gebruikt. Het faalt
stil, en dat is de kern: `calibration.py settle` meldt netjes "0 waarnemingen afgewikkeld" en
`load_fit()` geeft gewoon een geldige fit op de rijen die hij wél heeft. Run B van 4 oktober
noteerde de staart (toen 129 rijen, 43 duels) als bevinding en wees `DayIndex.lookup` aan;
dit is die reparatie.

**31 van de 47 zijn hiermee op te lossen, en de overige 16 zijn nieuwe aliasregels** van
precies de soort die de geschiedenis in deze tabel laat zien ("Sheff Wed", "MK Dons",
"Tottenham", "Köln"). Daarvan zijn er vandaag een paar bijgeschreven; de FA Cup-duels van
3 oktober staan helemaal niet op de Fotmob-daglijst en zijn dus iets anders.

Alleen de standaardbibliotheek. `tmp-run/ra_names.py` importeert nu uit dit bestand, zodat er
één tabel is en niet twee die uiteenlopen — dezelfde reden waarom de afwikkelregel van §0 in
één module staat in plaats van twee keer los.

De oorspronkelijke kop van `ra_names.py`, omdat hij uitlegt waaróm de tabel bestaat:

    Naamkoppeling tussen de Fotmob-daglijst en de Fotmob-standtabel. Beide komen van Fotmob,
    maar de daglijst gebruikt de korte weergavenaam ("Wigan", "Cádiz") en de tabel de
    volledige ("Wigan Athletic", "Cadiz"). Zonder koppeling leest dat als "ploeg zonder
    historie in deze divisie" en dus als tier NONE — op 30 aug 2026 gebeurde dat bij 12 van de
    18 vermeende NONE-duels, allemaal ten onrechte.
"""
import re, unicodedata

# 22 nov 2026 (Run B): `fk` is hier bijgeschreven. Het stond er niet, terwijl `fc`, `afc`, `sc`,
# `ac` en `as` er vanaf het begin in staan — en `FK` is in Tsjechië, Slowakije, Scandinavië en de
# Balkan net zo'n ruiswoord als `FC` in West-Europa. Gevonden op Pardubice - FC Zbrojovka Brno:
# BetExplorer noteert de thuisploeg als "FK Pardubice" en Fotmob als "Pardubice", en zonder `fk`
# in deze verzameling is dat {pardubice} tegen {fk, pardubice} — geen gelijkheid, dus
# `is_abbreviation` wijst het af en de 1X2-koppeling faalt stil. In een competitie zonder
# sportkey bij The Odds API (Tsjechië) is het BetExplorer-gemiddelde de ENIGE 1X2-bron, dus het
# duel kwam met nul doorgerekende markten door de analyse.
_DROP = {"fc", "fk", "afc", "cf", "sc", "ac", "as", "sv", "vfl", "vfb", "tsv", "bsc", "se", "if", "ff",
         "town", "city", "united", "utd", "athletic", "wanderers", "rovers", "county", "argyle",
         "albion", "kf", "ks", "cd", "ad", "ca", "ud", "sd", "us", "club", "calcio", "1905"}

ALIASES = {  # daglijstnaam -> tabelnaam, alleen waar geen enkele token overlapt
    "hamkam": "hamarkameratene",
    # 2 jan 2027 (Run A): de ESPN-daglijst schrijft "Stade Rennais", football-data.co.uk schrijft
    # "Rennes". Na `_DROP` blijft {stade, rennais} tegen {rennes} over — geen enkel token overlapt,
    # dus `is_abbreviation` wijst het af en `meetstand.resolve` gaf None. Het faalde hier niet
    # stil (de regel stond als "ploeg niet gevonden" in de uitvoer), maar het kostte wél het enige
    # duel van 2 januari dat zonder kans door de analyse kwam: Troyes – Stade Rennais viel daardoor
    # buiten de meting. Sinds de meetstand draait de daglijst op ESPN in plaats van Fotmob, dus dit
    # is een tweede reeks weergavenamen die deze tabel moet dekken.
    "stade rennais": "rennes",
    # 30 sep 2026 (Run B): woordVOLGORDE, niet een afkorting of een andere taal. Fotmob schrijft
    # "Red Bull New York", The Odds API "New York Red Bulls" — na _DROP blijft {red, bull, new,
    # york} tegen {new, york, red, bulls} over, en dat is in geen van beide richtingen een
    # deelverzameling ("bull" is niet "bulls"). Zoals bij FC København raakt dit niet de tier maar
    # de PRIJZEN, en het faalt stil: `side_of` gaf None en de analyse deed `continue`, dus de
    # THUISKANT van de 1X2 werd niet doorgerekend terwijl LeoVegas en negen andere boeken er een
    # koers voor hadden. Het duel stond op FULL en kreeg toch maar twee 1X2-selecties in plaats
    # van drie; in het runrapport is dat niet te zien, want een overgeslagen selectie laat geen
    # spoor na. MLS speelt in deze runlijst elke paar dagen.
    "new york red bulls": "red bull new york",
    "red bull new york": "new york red bulls",
    # 17 okt 2026 (Run B): een AFKORTING van een plaatsnaam, en daarmee dezelfde stille
    # faalstand als "Red Bull New York" hierboven. Fotmob schrijft "LA Galaxy", BetExplorer
    # "Los Angeles Galaxy" — na _DROP blijft {la, galaxy} tegen {los, angeles, galaxy} over en
    # dat is in geen van beide richtingen een deelverzameling. Wat het kostte: LA Galaxy – San
    # Diego FC was de enige van de veertien MLS-duels zonder marktgemiddelde, dus zonder
    # kalibratieblok (§6e) EN met poort 8 op "geen 1X2-prijzen, geen marktoordeel over wie de
    # mindere is" — de poort stond open zonder te zijn getoetst, op een duel dat een
    # GEPUBLICEERDE regel opleverde. Met de prijzen erbij is de de-vigde marktkans van San Diego
    # 0,322, onder sides.UNDERDOG_FLOOR (0,35), dus de poort hoorde dicht te staan.
    "la galaxy": "los angeles galaxy",
    "los angeles galaxy": "la galaxy",
    # 20 nov 2026 (Run B): BetExplorer kort de Nederlandse tweede-divisienamen in tot alleen de
    # PLAATS, en dat laat van de clubnaam niets over dat met de Fotmob-naam overlapt. Fotmob
    # schrijft "TOP Oss" en "Roda JC Kerkrade", BetExplorer "Oss" en "Roda" — na _DROP blijft
    # {top, oss} tegen {oss} en {roda, jc, kerkrade} tegen {roda} over. Dat is in de ene richting
    # wél een deelverzameling, maar `is_abbreviation` eist sinds 27 okt een VOORVOEGSEL op
    # woordniveau ("oss" is de staart van "top oss", niet de kop), en `best_pair` haalt met 0,44
    # de vloer van 0,62 niet. Zelfde stille faalstand als "LA Galaxy" hierboven: de Keuken
    # Kampioen Divisie heeft geen sportkey bij The Odds API, dus het BetExplorer-marktgemiddelde
    # is daar de ENIGE prijsbron. TOP Oss – Roda JC Kerkrade kwam daardoor uit op "geen prijzen
    # gevonden voor deze wedstrijd": nul doorgerekende selecties van de zes markten, geen
    # kalibratieblok (§6e), en poort 8 ongetoetst op een duel dat gewoon in het inzetvenster
    # stond. Eén van de negen KKD-duels van vandaag.
    "top oss": "oss",
    "oss": "top oss",
    "roda jc kerkrade": "roda",
    "roda": "roda jc kerkrade",
    # 1 sep 2026: de Engelse daglijst kort af tot een deel dat na _DROP niets overhoudt dat
    # met de tabelnaam overlapt. Zonder deze drie leest een ploeg die gewoon in de stand
    # staat als "geen historie in deze divisie" en gaat hij ten onrechte de omrekening in.
    "sheff utd": "sheffield united",
    "wolves": "wolverhampton wanderers",
    "west ham": "west ham united",
    # 2 sep 2026: dezelfde val, twee nieuwe gevallen. "QPR" is een initiaalwoord en deelt geen
    # enkel token met "Queens Park Rangers"; bij "West Brom" valt "albion" weg in _DROP, zodat
    # "brom" en "bromwich" overblijven — verschillende tokens. Beide ploegen staan gewoon in de
    # Championship-stand van 2025/2026 en gingen zonder deze twee regels ten onrechte de
    # promovendi-omrekening in.
    "qpr": "queens park rangers",
    "west brom": "west bromwich albion",
    # 3 sep 2026: derde geval van dezelfde soort. De daglijst schrijft "Hearts", de
    # Premiership-stand "Heart of Midlothian" — enkelvoud tegen meervoud, dus geen enkel
    # gedeeld token. Hearts stond gewoon in de stand van 2025/2026 en ging zonder deze regel
    # ten onrechte de promovendi-omrekening in (en daarmee van FULL naar LIGHT).
    "hearts": "heart of midlothian",
    # 4 sep 2026: vierde geval van dezelfde soort, en het duurste tot nu toe. De daglijst
    # schrijft "PSG", de Ligue 1-stand "Paris Saint-Germain" — een initiaalwoord deelt geen
    # enkel token met de voluitnaam. PSG stond gewoon in de stand van 2025/2026 en ging zonder
    # deze regel ten onrechte de promovendi-omrekening in, die voor een ploeg uit de hoogste
    # divisie niets kán opleveren (er is geen divisie boven Ligue 1) en dus op NONE uitkomt.
    "psg": "paris saint germain",
    # 12 dec 2026 (Run A): de OMGEKEERDE richting van de regel hierboven, en onder de meetstand
    # kost die net zoveel. The Odds API schrijft de clubnaam voluit als "Paris Saint Germain",
    # football-data.co.uk kort hem af tot "Paris SG" — na _DROP blijft {paris, saint, germain}
    # tegen {paris, sg} over, en dat is in geen van beide richtingen een deelverzameling. De
    # regel "psg" -> "paris saint germain" helpt hier niet: die gaat van de afkorting naar de
    # voluitnaam en de daglijst draagt juist de voluitnaam. Zonder deze regel geeft
    # `meetstand.resolve` "ploeg niet gevonden (Paris Saint Germain)", en dat is onder de
    # meetstand niet te onderscheiden van een competitie die deze bron werkelijk niet dekt —
    # dezelfde stille faalvorm als bij de Griekse ploegen op 7 dec en Hellas Verona op 9 dec.
    # Het kostte PSG – Paris FC, het duel met de laagste thuiskoers van de hele Ligue 1-dag.
    "paris saint germain": "paris sg",
    # Zelfde dag, zelfde soort: The Odds API schrijft "Erzurum BB" (voor Büyüksehir
    # Belediyespor), football-data.co.uk "Erzurumspor". {erzurum, bb} tegen {erzurumspor} deelt
    # geen enkel token, en difflib blijft onder de grens omdat "bb" de verhouding omlaag haalt.
    "erzurum bb": "erzurumspor",
    # 12 dec 2026 (Run B), drie gevallen op één dag en alle drie dezelfde stille faalvorm als
    # hierboven: `meetstand.resolve` gaf "ploeg niet gevonden", en dat is onder de meetstand niet
    # te onderscheiden van een competitie die football-data.co.uk werkelijk niet dekt.
    #   - Las Palmas – "Celta Fortuna" (Segunda División): football-data.co.uk schrijft "Celta B".
    #     Geen enkel gemeenschappelijk token, en de woordverzamelingsstap van `resolve` komt er
    #     niet aan omdat {celta, b} tegen {celta, fortuna} in geen van beide richtingen een
    #     deelverzameling is. Let op: de rem in `resolve` ("minstens één gemeenschappelijk woord
    #     van vier tekens") is er juist om "Celta B" NIET aan "Celta Vigo" te laten hangen, dus
    #     dit hoort in een alias en niet in een versoepeling.
    "celta fortuna": "celta b",
    #   - "Peterborough United" (English League One): football-data.co.uk schrijft "Peterboro".
    #     {peterborough} tegen {peterboro} deelt geen token en difflib blijft op 0,94 maar valt af
    #     op de unieke-beste-eis tegenover "Peterborough" elders — een afkorting hoort in een alias.
    "peterborough united": "peterboro",
    #   - "Rapid Wien" (Austrian Bundesliga): football-data.co.uk schrijft "SK Rapid". Raakt hier
    #     alleen de splitsmethode, want Oostenrijk zit in een extra bestand zonder schoten; de
    #     alias staat er zodat de meting niet stil een duel mist zodra die bron er wél is.
    "rapid wien": "sk rapid",
    # 13 dec 2026 (Run B): "Sporting Gijón" (Segunda División) heet bij football-data.co.uk
    # "Sp Gijon". Dezelfde stille faalvorm, nu via de AFKORTING van het eerste woord:
    # {sporting, gijon} tegen {sp, gijon} is in geen van beide richtingen een deelverzameling,
    # `is_abbreviation` eist een voorvoegsel op woordniveau, en difflib blijft op 0,727 tegen de
    # grens van 0,75 in `meetstand.resolve`. Zonder deze regel viel SD Eibar – Sporting Gijón uit
    # de meting met de reden "ploeg niet gevonden" — niet te onderscheiden van een competitie die
    # de bron werkelijk niet dekt, terwijl Segunda División juist wél schoten heeft.
    "sporting gijon": "sp gijon",
    "sp gijon": "sporting gijon",
    # 2 jan 2027 (Run B): de RESERVETEAMS van de Segunda Division. ESPN schrijft
    # "Real Sociedad II" en "Celta Vigo II", football-data.co.uk schrijft "Sociedad B" en
    # "Celta B". Twee schrijfwijzen voor hetzelfde tweede elftal: het Romeinse cijfer tegen de
    # letter B, en bij Real Sociedad valt "real" er bovendien af. Na _DROP blijft
    # {real, sociedad, ii} tegen {sociedad, b} over — wel een gedeeld token, maar geen
    # deelverzameling in beide richtingen, en difflib komt op 0,692 tegen de grens van 0,75 in
    # `meetstand.resolve`. Bij Celta is het 0,600. Zonder deze regels viel Eibar - Real Sociedad II
    # uit de meting met de reden "ploeg niet gevonden" — niet te onderscheiden van een competitie
    # die de bron werkelijk niet dekt, terwijl Segunda Division juist wel schoten heeft.
    # Celta B staat erbij omdat dat dezelfde vorm is en dit seizoen in dezelfde competitie speelt;
    # hij is niet pas gerepareerd zodra hij een duel kost.
    "real sociedad ii": "sociedad b",
    "sociedad b": "real sociedad ii",
    "celta vigo ii": "celta b",
    "celta b": "celta vigo ii",
    # 19 dec 2026 (Run A): dezelfde stille faalvorm, nu via een VERBOGEN vorm van de stadsnaam.
    # The Odds API schrijft "Hamburger SV", football-data.co.uk "Hamburg"; na _DROP blijft
    # {hamburger} over tegen {hamburg}, en dat is in geen van beide richtingen een
    # deelverzameling — "hamburger" is geen afkorting van "hamburg" maar een langere vorm ervan,
    # dus `is_abbreviation` (voorvoegsel op woordniveau, kort -> lang) slaat niet aan in de
    # richting waarin hij wordt aangeroepen. difflib komt op 0,933 en zou het hier dus wél
    # redden; de regel staat er omdat de afhankelijkheid van één drempel precies is wat Sp Gijon
    # hierboven liet mislukken. Zonder hem viel Elversberg - Hamburger SV uit de meetstand met
    # "ploeg niet gevonden", terwijl de Bundesliga juist volledige schotendekking heeft.
    "hamburger sv": "hamburg",
    "hamburg": "hamburger sv",
    # 26 dec 2026 (Run A): dezelfde stille faalvorm, nu via een AFGEKORTE stadsnaam met
    # koppelteken. ESPN schrijft "OH Leuven", football-data.co.uk "Oud-Heverlee Leuven"; na _DROP
    # blijft {oh, leuven} over tegen {oud, heverlee, leuven}. Er is dus wél een gedeeld token
    # ({leuven}), maar geen deelverzameling in een van beide richtingen, en difflib komt op 0,710
    # tegen de grens van 0,75 in `meetstand.resolve`. "OH" is de initialenvorm van
    # "Oud-Heverlee", en initialen van een KOPPELTEKENNAAM raakt `is_abbreviation` niet: die eist
    # een voorvoegsel op woordniveau, en "oh" is geen voorvoegsel van "oud". Zonder deze regel
    # viel OH Leuven - KVC Westerlo als enige van de negenentwintig duels van Tweede Kerstdag uit
    # de meetstand met "ploeg niet gevonden", terwijl de Belgische competitie volledige
    # schotendekking heeft.
    "oh leuven": "oud heverlee leuven",
    "oud heverlee leuven": "oh leuven",
    # 29 dec 2026 (Run A): dezelfde stille faalvorm, nu via een AFGEKORTE clubnaam plus een
    # ANDERE stadsnaam. ESPN schrijft "Sporting CP", football-data.co.uk "Sp Lisbon"; na _DROP
    # blijft {sporting, cp} over tegen {sp, lisbon}. Geen gedeeld token, geen deelverzameling,
    # `is_abbreviation` slaat in geen van beide richtingen aan ("sp" is wel een voorvoegsel van
    # "sporting", maar "cp" is er geen van "lisbon"), en difflib komt op 0,400 tegen de grens
    # van 0,75 in `meetstand.resolve`. Zonder deze regel viel Benfica - Sporting CP als enige
    # van de zeventien duels van deze dag uit de meetstand met "ploeg niet gevonden" — en dat is
    # de Portugese klassieker, in een competitie die bij football-data.co.uk volledige
    # schotendekking heeft. Let op dat "Sp Braga" in diezelfde tabel wel gewoon oplost: daar is
    # {braga} een gedeeld token met de daglijstnaam en hier is er geen enkele.
    "sporting cp": "sp lisbon",
    "sp lisbon": "sporting cp",
    # 5 sep 2026: drie gevallen op één dag, alle drie dezelfde soort. De daglijst kort de
    # clubnaam zo af dat er na _DROP geen enkel token overblijft dat de tabelnaam ook heeft:
    # "Man City" houdt {man} over tegen {manchester}, "Nottm Forest" {nottm, forest} tegen
    # {nottingham, forest} (deelverzameling in geen van beide richtingen), en "M'gladbach"
    # {m, gladbach} tegen {borussia, monchengladbach}. Alle drie stonden gewoon in de stand
    # van 2025/2026 en gingen zonder deze regels ten onrechte de promovendi-omrekening in —
    # die voor een ploeg uit de hoogste divisie niets kán opleveren en dus op NONE uitkomt.
    "man city": "manchester city",
    "nottm forest": "nottingham forest",
    "m gladbach": "borussia monchengladbach",
    # 6 sep 2026: zelfde soort als "man city" van gisteren, en het kostte opnieuw een volledig
    # gedekt duel. "Man United" houdt na _DROP ({united} valt weg) alleen {man} over tegen
    # {manchester} in de tabel. Everton – Man United ging daardoor ten onrechte de
    # promovendi-omrekening in en kwam uit op NONE, terwijl Manchester United gewoon in de
    # Premier League-stand van 2025/2026 staat.
    "man united": "manchester united",
    # 6 sep 2026, andere oorzaak dan de rest van deze lijst: dit is geen afkorting maar een
    # ANDERE TAAL. Fotmob schrijft de Deense naam "FC København", The Odds API en BetExplorer
    # de Engelse "FC Copenhagen" — na _DROP blijft {kobenhavn} tegen {copenhagen} over, en dat
    # deelt geen enkel token. Anders dan de gevallen hierboven raakt dit niet de tier maar de
    # PRIJZEN: OB – FC København stond op FULL en kreeg toch nul selecties doorgerekend, omdat
    # `find_event` de wedstrijd bij geen enkele bron kon terugvinden.
    "fc kobenhavn": "fc copenhagen",
    # 26 okt 2026 (Run A): initiaalwoord tegen plaatsnaam, dezelfde soort als "agf" en "qpr",
    # en opnieuw aan de PRIJSkant. Fotmob schrijft de Deense clubafkorting "OB" (Odense
    # Boldklub) en BetExplorer de plaatsnaam "Odense"; na `norm` blijft {ob} tegen {odense}
    # over, geen gedeeld token, en de naamgelijkenis over het paar is 0.25 — ruim onder de
    # vloer van 0.62 van `best_pair`. The Odds API schrijft "OB Odense BK" en kwam wél door,
    # want {ob} is een deelverzameling van {ob, odense, bk}: de wedstrijd kreeg dus gewoon
    # spreads, totals en BTTS, en alleen het gratis BetExplorer-MARKTGEMIDDELDE viel weg.
    #
    # Precies dat marktgemiddelde is waar poort 8 op draait, en daarom kostte dit vandaag meer
    # dan een cijfer in een tabel. FC København - OB kwam uit op `underdog_reason = "geen
    # 1X2-prijzen - geen marktoordeel over wie de mindere is"`, dus poort 8 stond OPEN zonder
    # te zijn getoetst, en de selectie die daardoor doorliep - Asian Handicap OB Odense BK +1 -
    # stond op het punt gepubliceerd te worden. Uit de beste prijzen van The Odds API gede-vigd
    # zet de markt OB op ongeveer 14%, ver onder `sides.UNDERDOG_FLOOR` = 0,35, dus poort 8 had
    # hem moeten tegenhouden. Daarnaast bleef het kalibratieblok van deze wedstrijd leeg (3 van
    # de 21 waarnemingen van de dag). Dezelfde stille faalstand als "qpr" op 9 oktober en als
    # de `is_today`-filter op 7 oktober: niets klaagt, de run ziet er compleet uit.
    "ob": "odense",
    # 6 sep 2026 (Run B), dezelfde soort als "fc kobenhavn": het raakt de PRIJZEN en niet de tier.
    # Fotmob schrijft "NK Lokomotiva" (en zo staat de ploeg ook in de HNL-stand, dus daar valt
    # niets te koppelen), maar BetExplorer kort af tot "Lok. Zagreb". Na _DROP blijft {nk,
    # lokomotiva} tegen {lok, zagreb} over — geen gedeeld token — en de naamgelijkenis over het
    # hele paar komt op 0.48, onder de vloer van 0.62. Slaven – NK Lokomotiva kreeg daardoor nul
    # selecties doorgerekend terwijl de Croatian HNL wél een 1X2-rij bij BetExplorer had.
    "nk lokomotiva": "lok zagreb",
    # 20 sep 2026 (Run B): de tegenhanger van de regel hierboven, in dezelfde wedstrijd. Met
    # alleen "nk lokomotiva" koppelt één van de twee ploegen en eist `find_1x2` ze allebei, dus
    # bleef Dinamo Zagreb – NK Lokomotiva alsnog op nul doorgerekende selecties staan. Fotmob
    # schrijft "Dinamo Zagreb", BetExplorer kort af tot "Din. Zagreb": na _DROP blijft {dinamo,
    # zagreb} tegen {din, zagreb} over — ze delen "zagreb", maar geen van beide is een
    # deelverzameling van de ander, en dat is wat `resolve` eist. Croatië heeft geen sportkey,
    # dus BetExplorer was ook hier de enige prijsbron.
    "dinamo zagreb": "din zagreb",
    # 7 sep 2026 (Run B), opnieuw de prijzen en niet de tier, en dit keer twee ploegen in
    # dezelfde wedstrijd. De Fotmob-stand van de Romanian SuperLiga schrijft de namen voluit
    # ("Universitatea Craiova", "Universitatea Cluj") en BetExplorer kort het eerste woord af
    # tot "Univ." respectievelijk "U.". Na _DROP blijft {universitatea, craiova} tegen {univ,
    # craiova} over: ze delen wél een token, maar geen van beide is een deelverzameling van de
    # ander, en dat is wat `resolve` eist. `best_pair` liep er net langs — 0.727 op Craiova en
    # 0.500 op Cluj is 0.614 over het paar, tegen een vloer van 0.62. Universitatea Craiova –
    # Universitatea Cluj kwam daardoor op nul doorgerekende selecties uit terwijl de rij met
    # vijf boeken gewoon bij BetExplorer stond; Romania heeft geen sportkey, dus dat was de
    # enige prijsbron die er was.
    "universitatea craiova": "univ craiova",
    "universitatea cluj": "u cluj",
    # 13 sep 2026: initiaalwoord tegen plaatsnaam, net als "qpr" en "psg", maar nu aan de prijskant.
    # Fotmob schrijft "AGF", BetExplorer "Aarhus" — geen gedeeld token en een naamgelijkenis van
    # 0.22. Samen met de æ-fout in `norm` hierboven zakte het paar Nordsjælland – AGF onder de
    # vloer van `best_pair`; met alleen de æ-fout hersteld zou het op 0.61 blijven staan, nog net
    # eronder. The Odds API schrijft "AGF Aarhus" en kwam wél door — daar is {agf} een
    # deelverzameling van {agf, aarhus}.
    "agf": "aarhus",
    # 3 okt 2026 (Run B): Braziliaanse Série A, en het is NIET de diakrietenval waar het
    # coverage-briefje van 2 oktober voor waarschuwt — `norm` haalt accenten gewoon weg. Hier
    # schrijven de twee bronnen een ANDER DEEL van de naam: Fotmob "Atlético-MG" (de
    # staatsafkorting) tegen The Odds API "Atletico Mineiro" (de staat voluit), en Fotmob
    # "RB Bragantino" (de sponsor) tegen The Odds API "Bragantino-SP". In beide paren delen de
    # tokens er één maar is geen van beide een deelverzameling van de ander, en dat is wat
    # `resolve` eist.
    #
    # Het faalt stil en het kost meer dan één prijs. `find_event` koppelt de wedstrijd nog wél
    # (`best_pair` haalt de vloer), maar `side_of` draait op `resolve` en gaf None voor allebei
    # de ploegen. Gevolg op 3 oktober bij Atlético-MG – RB Bragantino: van de 1X2 bleef alleen
    # het GELIJKSPEL over (dat heeft geen kant), en Asian Handicap, Draw No Bet en Double Chance
    # kwamen alle drie op nul selecties uit terwijl de spreads-respons gewoon lijnen bevatte.
    # Elf van de veertien doorgerekende selecties van dat duel vielen weg, en in
    # `markets_checked` stond "0 handicaplijnen" — wat leest als "geen boek bood ze aan".
    # BetExplorer koppelde wél ("Atletico-MG" en "Bragantino"), dus het marktgemiddelde en
    # daarmee het kalibratieblok en poort 8 bleven overeind; alleen de bet zelf was blind.
    "atletico mineiro": "atletico mg",
    "atletico mg": "atletico mineiro",
    "bragantino sp": "rb bragantino",
    "rb bragantino": "bragantino sp",
    # 5 okt 2026 (Run B), bij de verhuizing van deze tabel naar `scripts/`: vier gevallen die
    # `settling.DayIndex.lookup` nodig heeft en die de tokenregel niet haalt. Anders dan de
    # regels hierboven raken deze niet de tier en niet de prijzen maar DE AFWIKKELING — ze
    # hielden waarnemingen uit `data/calibration.jsonl` onafgewikkeld, en dat logboek is sinds
    # 20 september de bron van de herijking van §1g.
    #
    # "Sheff Wed" houdt na _DROP {sheff, wed} over tegen {sheffield, wednesday}: geen gedeeld
    # token en in geen van beide richtingen een deelverzameling — dezelfde val als "sheff utd"
    # van 1 september. "MK Dons" geeft {mk, dons} tegen {milton, keynes, dons}; ze delen "dons",
    # maar dat is niet wat de tokenregel eist. "Tottenham" is een deelverzameling van
    # {tottenham, hotspur} en koppelt op zichzelf wél — maar niet wanneer de daglijst óók
    # "Tottenham Hotspur" als aparte naam kent en er dus twee kandidaten zijn. En "Köln" komt na
    # norm op {koln} uit tegen {1, koln} in "1. FC Köln": het cijfer blijft staan omdat het geen
    # generiek woord is, dus de verzamelingen zijn niet gelijk en geen van beide bevat de ander.
    "sheff wed": "sheffield wednesday",
    "mk dons": "milton keynes dons",
    "tottenham": "tottenham hotspur",
    "koln": "1 fc koln",
    # 16 okt 2026 — UNDERSTAT noemt deze club in het Engels: "FC Cologne". Dat is geen variant
    # die de tokenregel kan halen ({fc, cologne} tegen {1, fc, koln}: wel een gedeeld token,
    # maar geen deelverzameling in beide richtingen), en de aliastabel kende alleen de
    # Duitse korte vorm. Gevolg op Eintracht Frankfurt - 1. FC Köln (Run A, 16 okt 2026):
    # `understat_pair` gaf None, dus het kalibratieblok van dat duel miste `p_xg_understat` en
    # §4 kon zijn tweede, onafhankelijke xG-bron niet meten — zonder foutmelding, want
    # `understat_pair` geeft bij een niet-gevonden naam gewoon None terug. Dezelfde stille
    # faalstand als "Sheff Wed" hierboven, nu aan de kant van de tweede xG-bron.
    "fc cologne": "1 fc koln",
    "cologne": "1 fc koln",
    # 18 okt 2026 — UNDERSTAT kort deze club af tot "Borussia M.Gladbach", en na `norm` is dat
    # {borussia, m, gladbach} tegen {borussia, monchengladbach} bij Fotmob: één gedeeld token,
    # geen deelverzameling in beide richtingen, dus de tokenregel haalt hem niet. Gevolg op
    # Borussia Mönchengladbach - Hoffenheim (Run A, 18 okt 2026): `understat_pair` gaf None,
    # dus het kalibratieblok van dat duel miste `p_xg_understat` en §4 kon zijn tweede,
    # onafhankelijke xG-bron daar niet meten — zonder foutmelding. Exact dezelfde stille
    # faalstand als "FC Cologne" twee dagen eerder, en in dezelfde competitie.
    # Beide kanten, want `resolve` leest de tabel sinds 9 okt in twee richtingen:
    "borussia m gladbach": "borussia monchengladbach",
    "m gladbach": "borussia monchengladbach",
    "monchengladbach": "borussia monchengladbach",
    # 22 nov 2026 (Run B) — BETEXPLORER LAAT DE CLUBNAAM WEG EN HOUDT DE STAD OVER, en in Brno
    # staan dit seizoen TWEE clubs in de Chance Liga. Fotmob noteert ze als "Artis Brno" en
    # "FC Zbrojovka Brno", BetExplorer als "Artis Brno" en kaal "Brno". Na `norm` is dat {brno}
    # tegen {zbrojovka, brno}: wél een deelverzameling, maar `is_abbreviation` eist sinds
    # 27 okt 2026 meer dan dat (zie de uitleg daar, FC Eindhoven -> PSV), dus de koppeling
    # faalt. Gevolg op Pardubice - FC Zbrojovka Brno vanochtend: `find_1x2` gaf None, de
    # Tsjechische competitie heeft GEEN sportkey bij The Odds API en dus is het
    # BetExplorer-gemiddelde daar de enige 1X2-bron — het duel kwam met NUL selecties door de
    # analyse ("geen prijzen gevonden") terwijl vijftien boeken een koers hadden. Dat kost drie
    # dingen tegelijk: geen enkele markt doorgerekend, een leeg kalibratieblok (§6e) en poort 8
    # die opengaat op "geen marktoordeel over wie de mindere is" zonder te zijn getoetst.
    # Dezelfde stille faalstand als "LA Galaxy" op 17 okt en de `is_today`-filter op 7 okt.
    # Alleen de KALE stad krijgt de alias: "Artis Brno" koppelt op zijn eigen genormaliseerde
    # naam en wordt hier dus niet door geraakt.
    "brno": "fc zbrojovka brno",
    # 13 dec 2026 (Run A) — VIER gevallen op één ochtend, en alle vier onder de meetstand, waar
    # football-data.co.uk de ENIGE bron is: valt de koppeling, dan is er geen kans en geen prijs,
    # en het duel valt stil uit de analyse met "ploeg niet gevonden". Dat is niet te onderscheiden
    # van een competitie die de bron werkelijk niet dekt, en dat is precies de val die §3 Stage 1
    # en `marketform` beschrijven. Ze kostten vandaag samen vier van de 41 duels.
    #
    # Alle vier dezelfde oorzaak in een andere gedaante: football-data.co.uk draagt een OUDERE of
    # KORTERE clubnaam dan The Odds API, zonder één gedeeld token na `_DROP`.
    #
    # 1. "Atlético Madrid" tegen "Ath Madrid": de tabel kort "Atlético" af tot "Ath", en na `norm`
    #    is dat {atletico, madrid} tegen {ath, madrid} — "ath" is geen voorvoegsel van "atletico"
    #    op woordniveau, dus `is_abbreviation` haalt hem niet. Het duurste van de vier: Atlético
    #    Madrid - Valencia was een duel in de La Liga-ronde van vandaag.
    # 2. "Vitória SC" tegen "Guimaraes": de club heet voluit Vitória Sport Clube uit Guimarães, en
    #    de twee bronnen kiezen elk een andere helft van die naam. Er is dus GEEN gedeeld token;
    #    "sc" valt bovendien weg in `_DROP`, zodat er aan de ene kant alleen {vitoria} overblijft.
    # 3. "Union Saint-Gilloise" tegen "St. Gilloise": de tabel laat "Union" weg en kort "Saint" af
    #    tot "St". Na `norm` is {union, saint, gilloise} tegen {st, gilloise} in geen van beide
    #    richtingen een deelverzameling.
    # 4. "Basaksehir" tegen "Buyuksehyr": de tabel draagt nog de naam van vóór de omdoping van
    #    İstanbul Büyükşehir Belediyespor naar İstanbul Başakşehir. Twee volledig verschillende
    #    woorden voor dezelfde club, dus geen enkele tokenregel of afstandsmaat raakt hem.
    #
    # Beide kanten, want `resolve` leest de tabel sinds 9 okt in twee richtingen.
    "atletico madrid": "ath madrid",
    "ath madrid": "atletico madrid",
    "vitoria sc": "guimaraes",
    "guimaraes": "vitoria sc",
    "union saint gilloise": "st gilloise",
    "st gilloise": "union saint gilloise",
    "basaksehir": "buyuksehyr",
    "buyuksehyr": "basaksehir",
    # 18 dec 2026 (Run A): zelfde stille faalvorm als "Erzurum BB" van 12 december, en opnieuw in
    # de Süper Lig. The Odds API schrijft "Amed SK", football-data.co.uk "Amedspor" — na _DROP
    # blijft {amed, sk} tegen {amedspor} over, dus geen gedeeld token, en difflib blijft op 0,67
    # steken tegen een vloer van 0,75. `meetstand.resolve` gaf daarom "ploeg niet gevonden
    # (Amed SK)" bij Amed SK – Goztepe, en dat is onder de meetstand niet te onderscheiden van
    # een competitie die deze bron werkelijk niet dekt. Het was één van de acht duels van de dag
    # en de enige van de zeven doorrekenbare die uit de meting viel.
    "amed sk": "amedspor",
    "amedspor": "amed sk",
}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.replace("ø", "o").replace("Ø", "o").replace("ł", "l").replace("đ", "d").replace("ß", "ss")
    # 13 sep 2026: æ en œ zijn LIGATUREN en geen letter-met-teken, dus NFKD laat ze staan en de
    # regex hieronder gooide ze wég in plaats van ze uit te schrijven. "Nordsjælland" werd daardoor
    # "nordsjlland" tegen "nordsjaelland" bij The Odds API en BetExplorer: geen gedeeld token, en
    # de naamgelijkenis over het paar Nordsjælland – AGF kwam op 0.57 tegen een vloer van 0.62.
    # Gevolg op 13 sep: één duel zonder 1X2-marktgemiddelde, dus zonder kalibratieblok (§6e) én
    # met poort 8 open omdat er geen marktoordeel over de zwakkere ploeg was.
    s = s.replace("æ", "ae").replace("Æ", "ae").replace("œ", "oe").replace("Œ", "oe")
    # Dubbele spaties platslaan: een punt of koppelteken wordt hierboven een spatie, zodat
    # "Lok. Zagreb" anders op "lok  zagreb" uitkomt en niet meer gelijk is aan de vorm waarin
    # een alias hierboven geschreven staat. Zonder dit is `norm` niet idempotent.
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s.lower())).strip()


def tokens(s: str) -> frozenset:
    return frozenset(t for t in norm(s).split() if t not in _DROP) or frozenset(norm(s).split())


def ordered_tokens(s: str) -> list:
    """Als `tokens`, maar met de woordvolgorde erin — nodig voor `is_abbreviation`."""
    parts = [t for t in norm(s).split() if t not in _DROP]
    return parts or norm(s).split()


def is_abbreviation(a: str, b: str) -> bool:
    """Zijn dit twee schrijfwijzen van DEZELFDE club, op niets dan ruiswoorden na?

    Dit vervangt de regel `tokens(a) <= tokens(b) or tokens(b) <= tokens(a)`, en het is strenger
    dan de eis die §4 aan `promotion.find_team` stelt (*"een afkorting alleen als voorvoegsel"*) —
    want een voorvoegsel is hier **niet genoeg** gebleken.

    **Waarom dit moest, gevonden op 27 okt 2026 in de KNVB Beker, in twee stappen op één ochtend.**

    1. Een deelverzameling zegt alleen dat alle woorden van de korte naam in de lange voorkomen, en
       niet WAAR. `fc` staat in `_DROP`, dus `FC Eindhoven` houdt het ene token `eindhoven` over, en
       dat is een deelverzameling van `{psv, eindhoven}`: de Eerste-Divisieclub FC Eindhoven
       koppelde aan **PSV Eindhoven** in de Eredivisie-stand. Precies één treffer, dus de
       veiligheidsregel "alleen bij één kandidaat" ving het niet.
    2. De eerste reparatie eiste daarop een **voorvoegsel** op woordniveau, en die liet er één door
       die even erg is: `Excelsior '31` (Tweede Divisie, Rijssen) koppelde aan **Excelsior**
       (Eredivisie, Rotterdam), want `['excelsior']` is een leidend voorvoegsel van
       `['excelsior', '31']`. Daar zit het onderscheidende deel juist in de STAART.

    De les van die twee samen: het onderscheidende deel van een clubnaam kan vooraan staan (`PSV`,
    `Jong`) of achteraan (`'31`, `II`), en er is geen positieregel die beide gevallen vangt. Wat
    deze lus werkelijk hoort op te vangen is alleen het verschil in **ruiswoorden** — de daglijst
    schrijft `Wigan` en de tabel `Wigan Athletic`, de daglijst `Ipswich` en de tabel `Ipswich Town`.
    Daarom: gelijk ná het weglaten van `_DROP`, en anders niet. Een echte afkorting die méér
    weglaat dan een ruiswoord (`QPR`, `M'gladbach`) hoort in `ALIASES` te staan, waar ze expliciet
    en na te lopen is — niet in een regel die raadt.

    Dezelfde faalvorm als de `Jong Ajax`-koppeling waarop `promotion.measure_gap` op 31 aug een
    factor van 1.010 vond. En het gevaarlijke eraan is dat geen enkele poort het kan zien: alle
    negen toetsen of een KANS te ruim is, niet of het de juiste PLOEG is.
    """
    ta, tb = ordered_tokens(a), ordered_tokens(b)
    return bool(ta) and ta == tb

