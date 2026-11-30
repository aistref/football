"""De `parameters`-tekst van Run A, 30 nov 2026 — apart gehouden zodat `ra_nov30_publiceer.py`
alleen de rekenlogica hoeft te zijn (zelfde opzet als `ra_nov29_params.py`).

Vier dingen die vandaag vooraan horen:

* **De kleinste runlijst van deze reeks: zes van de zestien competities, negen duels.** Maandag na
  een volle speelronde; de Premier League, Bundesliga, Ligue 1, Championship, Eredivisie, Belgian
  Pro League en Scottish Premiership spelen niet, en de drie Europese toernooien evenmin.
* **TWEE regels op een maandaglijst van twee, dus de lijstlengte bindt op de millimeter maar kost
  niets.** Precies twee selecties haalden alle negen de poorten én hun eigen drempel én hun ruwe
  schaal.
* **VIER van de zes bekers spelen vandaag WEL en staan buiten de runlijst.** Copa del Rey 10
  duels, KNVB Beker 6, DFB Pokal 4, Coppa Italia 1. Dat is de eerste rundag waarop het besluit van
  18/19 november werkelijk iets kost, en het is precies het geval waarvoor `run-a.md` punt 3 het
  onderscheid met `GEEN WEDSTRIJD` eist.
* **De Over-kant van `goalbias` is terug onder de twee standaardfouten.** z = -1,76 over 93
  gevallen, tegen -2,13 over 90 gisteren — de drie Overs van 29 november vielen alle drie ruim
  boven de lijn. De Under-kant staat onveranderd hard: +0,661 over 161 bij z = +5,04.
"""


def parameters(res, max_shortlist_waarde):
    return {
        "HERIJKING": (
            "recalibrate.apply, fit op uitslagen uit data/calibration.jsonl — a=1,028, b=0,018 op "
            "9471 afgerekende gevallen, fitted_through 2026-11-29. §6b-5c eist dat dat getal op de "
            "vorige rundag staat of daarna, en de vorige rundag IS 29 november, dus de fit is bij "
            "het rekenen van vandaag actueel. DE VOLGORDE IS DEZE RUN GOED GEGAAN en dat is met "
            "opzet: `calibration.py settle` is gedraaid VOORDAT er een enkele wedstrijd is "
            "doorgerekend (264 waarnemingen afgewikkeld, 9870 van 9912 compleet), zodat "
            "`load_fit()` op de stand van gisteren rekent. Dat is de fout die Run A van 29 "
            "november maakte en herstelde; ze is hier voorkomen in plaats van gerepareerd. DE FIT "
            "TILT EEN KANS OVER VRIJWEL DE HELE SPEELBARE BAND OP: -0,1 pp op 30%, +0,2 pp op "
            "40%, +0,4 pp op 50%, +0,7 pp op 60%, +0,9 pp op 70%, +0,9 pp op 80%. Bij beide "
            "gepubliceerde regels tilt hij de kans dus op, en bij geen van de twee is dat "
            "beslissend: `bet_beide` is bij BEIDE waar, dus elke regel haalt zijn lat ook op de "
            "ruwe schaal (Espanyol ruw +9,16 tegen herijkt +9,95; Casa Pia ruw +8,25 tegen "
            "herijkt +8,90). Het ruwe model zei gemiddeld 33,3% en het gebeurde 33,3%. LEES DAT "
            "NIET ALS 'het model is goed': het is gekalibreerd op de ONGESELECTEERDE "
            "ijksteekproef (§1g, 20 sep 2026), en de scheefstand die telt zit in de GESELECTEERDE "
            "groep — `ledger.py stats` verwachtte over 561 afgewikkelde bets 337,5 winnaars en er "
            "werden er 263 (-74,5), met een Brier van 0,2624 tegen 0,2438 voor de markt. De markt schat "
            "nog steeds scherper, en dat is de regel die telt."
        ),
        "MAX_DEEP_ANALYSES": res["afkapping"]["cap"],
        "MAX_SHORTLIST": max_shortlist_waarde,
        "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
        "MAX_LIGHT_IN_SHORTLIST": 2, "MIN_ODDS": 1.30, "MAX_ODDS": 6.00,
        "SHRINK": 1.00, "XG_WEIGHT": 0.80, "CREDIBILITY_K": 8,
        "LEVEL_SCALE": 1.032,
        "SELECTIE": "§5b — rangorde over de hele runlijst, drempel als afkapping",

        "DE_KLEINSTE_RUNLIJST_VAN_DEZE_REEKS_EN_TWEE_REGELS_OP_EEN_LIJST_VAN_TWEE": (
            "LEES DIT EERST. ZES van de zestien competities hebben een duel in het inzetvenster "
            "`[08:00 NL 30 nov, 08:00 NL 1 dec)`, met samen NEGEN duels: Serie A 2, Primeira Liga "
            "2, Super Lig 2, La Liga 1, Danish Superliga 1 en de Ekstraklasa 1. Dat is de "
            "kleinste Run A-lijst van deze maand op 26 november na, en het is geen storing maar "
            "de maandag na een volle speelronde. PRECIES TWEE SELECTIES halen alle negen de "
            "poorten EN hun eigen drempel van 8,0 pp EN hun ruwe schaal (`bet_beide` twee van "
            "twee), en er passen TWEE regels in de maandaglijst (`ranking.max_shortlist` = 2 op "
            "ma-do sinds 19 nov 2026). De lijstlengte bindt dus op de millimeter en kost niets: "
            "er is geen derde gekwalificeerde selectie en dus geen `lijstlengte`-rij. ESPANYOL – "
            "GETAFE, BTTS 'nee' @1,8036, +9,95 pp, score 6,508, en CASA PIA AC – BRAGA, Over 2.5 "
            "@2,02, +8,90 pp, score 5,199. De twee staan op TEGENGESTELDE kanten van de "
            "doelpuntenas — de eerste wedt dat een van beide ploegen droog blijft, de tweede dat "
            "er drie doelpunten vallen — en dat is na vier dagen met uitsluitend "
            "doelpuntenregels op één kant het vermelden waard."
        ),
        "DE_OVER_KANT_VAN_GOALBIAS_IS_TERUG_ONDER_DE_TWEE_STANDAARDFOUTEN": (
            "`margins.py goalbias` van vandaag, over 2700 doorgerekende duels: HET MODEL STAAT "
            "GOED (+0,012 doelpunt per duel, z = +0,35). UNDER GESPEELD +0,661 OVER 161 GEVALLEN "
            "BIJ z = +5,04 — onveranderd hard, en dat is de meting waarop poort 9 staat. OVER "
            "GESPEELD -0,336 OVER 93 BIJ z = -1,76, en dat is de verandering van vandaag: "
            "gisteren stond die regel op -0,414 over 90 bij z = -2,13 en was hij voor het eerst "
            "over de twee standaardfouten. DE DRIE OVERS VAN 29 NOVEMBER HEBBEN HEM "
            "TERUGGEDUWD: Toulouse – Rennes 3-2 (5 doelpunten tegen 3,69 verwacht), Gil Vicente "
            "– Estoril 4-1 (5 tegen 3,16) en Real Sociedad – Sevilla 2-4 (6 tegen 3,11), alle "
            "drie gewonnen en alle drie ruim boven de eigen verwachting. LEES DAT NIET ALS 'de "
            "Over-kant is in orde': drie duels zijn geen reeks, de z stond gisteren op -2,13 en "
            "vandaag op -1,76, en dat verschil is precies de ruis waar §6d voor waarschuwt. Wat "
            "het wél zegt, is dat de bevinding van gisteren ('de Over-kant staat nu OOK "
            "significant scheef') vandaag niet standhoudt en dus niet als vaststaand mag worden "
            "doorgegeven. De twee regels mogen nooit worden opgeteld (§6g) — de bovenste meet het "
            "model, de onderste de selectie. EEN RUN VERZET OP GROND HIERVAN GEEN LAT (§6d, §1h)."
        ),
        "VIER_VAN_DE_ZES_BEKERS_SPELEN_VANDAAG_WEL_EN_STAAN_BUITEN_DE_RUNLIJST": (
            "FA Cup, League Cup, Coppa Italia, KNVB Beker, DFB Pokal en Copa del Rey vallen van 1 "
            "juli t/m 31 december buiten de runlijst (`cups.filter_runlist` met de rundag, "
            "besluit van de gebruiker van 18 en 19 nov 2026). VANDAAG IS DE EERSTE RUN A WAAROP "
            "DAT BESLUIT WERKELIJK DUELS KOST: in de twee daglijsten staan Copa del Rey 10 duels, "
            "KNVB Beker 6, DFB Pokal 4 en Coppa Italia 1 — samen EENENTWINTIG duels die niet zijn "
            "doorgerekend. Alleen de FA Cup en de League Cup spelen ook werkelijk niet. Ze "
            "krijgen daarom alle zes een regel `BUITEN DE RUNLIJST` in de dekkingstabel en NIET "
            "`GEEN WEDSTRIJD`: er wordt gespeeld, het staat alleen niet op de runlijst, en dat "
            "onderscheid is uitdrukkelijk voorgeschreven (`run-a.md` punt 3 — een toernooi dat "
            "buiten de lijst valt als 'niets op de kalender' opschrijven is hetzelfde probleem "
            "als een stille truncatie in Stage 4). Eerstvolgende keer dat ze meedoen: 1 januari "
            "2027."
        ),
        "DE_CAP_BINDT_NIET_EN_ER_IS_NIETS_AFGEKAPT": (
            "Negen duels in het inzetvenster op een MAANDAGcap van 40 (`ranking.max_deep_"
            "analyses`), dus `afgekapt = 0` en de dekkingstabel krijgt geen `AFGEKAPT`-regel. De "
            "datarijkdom van de hele run loopt van 5,0 (Beşiktaş – Galatasaray en Korona Kielce – "
            "Cracovia) tot 7,0 (Lecce – Atalanta en OB – Nordsjælland); er is geen laagste-die-"
            "het-haalde en geen hoogste-die-afviel te noemen, want er viel niets af. Alle negen "
            "duels kregen hun context vóór de rangschikking opgehaald (§3 Stage 4) en bij geen "
            "enkel duel gaf `context.fetch_match_context` een fout."
        ),
        "ALLE_NEGEN_DUELS_ZIJN_FULL_EN_ER_IS_GEEN_ENKELE_OMREKENING": (
            "Geen van de achttien ploegen staat buiten de stand van 2025/2026, dus "
            "`promotion.convert` en `convert_relegated` komen vandaag NIET aan de orde en er is "
            "geen enkel duel op `NONE`. Alle negen duels staan op `FULL` en daarmee op de lat van "
            "8,0 pp; de LIGHT-lat van 16,0 bindt vandaag nergens. Dat is sinds weken niet "
            "voorgekomen — op 29 november liepen er tien duels langs de omrekening en kwamen er "
            "drie op `NONE` uit. De kruis-grenstak van `interleague.py` komt ook niet aan de "
            "orde: de drie Europese toernooien spelen niet."
        ),
        "PINNACLE_IS_HET_BIJ_BEIDE_REGELS_ONEENS_EN_BIJ_DE_EERSTE_FORS": (
            "De scherpste bookmaker van de markt (marge 2,6 tot 4,4% op de negen duels van "
            "vandaag) ligt bij beide gepubliceerde regels aan de andere kant. ESPANYOL – GETAFE: "
            "Pinnacle zet P(Under 2.0) op 46,2% waar het model op 55,9% uitkomt, oftewel +9,75 pp "
            "BOVEN Pinnacle — de grootste afwijking op de Under-kant van de dag, en de "
            "gepubliceerde bet (BTTS 'nee') is dezelfde mening in een andere markt. Op het 1X2 "
            "staat het model +5,46 pp boven Pinnacle op de thuiszege. CASA PIA AC – BRAGA: "
            "Pinnacle zet P(Under 2.5) op 52,2% en het model op 44,0%, dus het model verwacht "
            "MEER doelpunten dan Pinnacle (-8,18 pp op de Under-kant, +8,18 op de Over-kant waar "
            "de bet staat). Over alle acht (duel, lijn)-paren van vandaag: gemiddeld -1,14 pp op "
            "de Under-kant, 4 van 8 boven Pinnacle; de gemiddelde absolute afstand tot het "
            "Pinnacle-1X2 is 3,66 pp over 8 duels. GROOTSTE AFWIJKING VAN DE DAG IS GEEN BET: "
            "Göztepe – Trabzonspor staat 16,06 pp boven Pinnacle op de thuiszege en -17,86 pp op "
            "de Under-kant, en juist daar wijzen de twee methodes tegengesteld (poort 5). HARDE "
            "GRENS (§2/§4): dit getal zit niet in `my_prob` en niet in `prob_sources`; het is "
            "marktafgeleid en hoort in de vergelijking. Maar het hoort er wél bij te staan, want "
            "het is het enige onafhankelijke expertoordeel dat deze run kan ophalen."
        ),
        "DE_INKOOP_IS_VOLLEDIG_EN_DE_MARKTBALANS_SLAAGT_ZO_RUIM_ALS_HIJ_KAN": (
            "Plafond `suggest_cap(18553, 1)` = 9266 credits, verdeling `split_budget(9266, 6)` = "
            "6 spreads / 6 totals, en de bulk paste voor ALLE ZES competities (3 credits elk: h2h "
            "+ spreads + totals, 18 van 9266). Daarna 7 BTTS-aanroepen voor de 7 duels met een "
            "kandidaat-edge (§1a stap 2, de vereniging van beide schalen), samen 25 credits van "
            "een plafond van 9266 — nog 18528 over. DE MARKTBALANS-CONTROLE SLAAGT MAXIMAAL: zes "
            "van de zes competities hebben zowel een doelpuntenmarkt als een uitkomstmarkt, dus "
            "alle zes de markten konden in elke competitie meedingen. Er is geen competitie waar "
            "BetExplorer de enige 1X2-bron was. DAT IS VANDAAG EXTRA RELEVANT: beide gepubliceerde "
            "regels staan op de doelpuntenas, en dat kan dus niet aan de inkoop worden "
            "toegeschreven (§1a, 29 aug 2026). TWEE KANTTEKENINGEN BIJ DE DEKKING PER DUEL: bij "
            "Casa Pia AC – Braga zat er geen 0.0- en geen +0.5-lijn in de spreads-respons, dus "
            "Draw No Bet en Double Chance waren daar niet te koop (genoteerd met die reden in "
            "`markets_checked`, niet als gat), en de Belgian Pro League stond vandaag als enige "
            "sportkey van de repo NIET actief bij The Odds API — die competitie heeft vandaag geen "
            "duel, dus het kost niets, maar het staat als boekhouding in het rapport."
        ),
        "POORT_5_VANGT_TWEEDERDE_WEG_EN_POORT_7_KOSTTE_DE_TOPPER_VAN_DE_DAG": (
            "114 selecties doorgerekend over 9 duels. Per poort, geteld over ALLE selecties: "
            "`tweede_methode` 77, `edge` 15, `underdog` 6, `robuustheid` 5, `context` 4, `odds` "
            "4, `doelpunten_onder` 1, en TWEE selecties waar geen enkele poort iets op tegen had. "
            "POORT 5 IS MET 77 VAN 114 (68%) OPNIEUW DE GROOTSTE ZEEF, en dat is geen storing "
            "maar de poort die aantoonbaar geld bespaart (§6d). Gemeten per duel — de poort "
            "waarop de STERKSTE selectie van dat duel sneuvelde — ziet het er zo uit: `edge` 3 "
            "(Lecce – Atalanta +6,54, Benfica – Famalicão +6,57, OB – Nordsjælland +7,20, alle "
            "drie onder de 8,0), `tweede_methode` 1 (Göztepe – Trabzonspor, +12,88 xG tegen -8,32 "
            "splits) en `context` 1, plus de twee bets en twee duels waar de sterkste kandidaat "
            "geen `near_miss`-drempel haalde. POORT 7 KOSTTE DE AFFICHE VAN DE DAG: BEŞIKTAŞ – "
            "GALATASARAY is tegengehouden omdat Galatasaray 47% VAN ZIJN SELECTIEWAARDE mist "
            "tegen 12% bij Beşiktaş (Deniz Gül, Lucas Torreira en Roland Sallai), en de "
            "kandidaat-bet stond juist op de uitzege (+8,05 pp). Dat is de poort die precies doet "
            "waarvoor hij in augustus is gemaakt: 47 procentpunt ontbrekende selectiewaarde is "
            "ruim vier keer de drempel van 10 pp. POORT 9 KOSTTE ÉÉN SELECTIE — een Under op "
            "`FULL` in de band tussen 8,0 en 10,0 pp, precies de band waarvoor hij is gemaakt."
        ),
        "ZES_VAN_DE_ZESTIEN_COMPETITIES_SPELEN_EN_DAT_IS_OP_TWEE_BRONNEN_NAGETROKKEN": (
            "Negen duels in het inzetvenster `[08:00 NL 30 nov, 08:00 NL 1 dec)`. ALLE NEGEN "
            "STONDEN OP DE DAGLIJST VAN 30 NOVEMBER ZELF (`source_day`), geen enkel duel kwam van "
            "de lijst van 1 december, en alle negen zijn `playable = True` — er is dus geen duel "
            "dat al was afgetrapt voordat de gebruiker kon inzetten. De Premier League, "
            "Bundesliga, Ligue 1, Championship, Eredivisie, Belgian Pro League en Scottish "
            "Premiership hebben geen duel in het venster, en de Champions League, Europa League "
            "en Conference League evenmin; dat is `GEEN WEDSTRIJD` en geen storing (§3 Stage 2). "
            "Het aantal duels per competitie is naast de Fotmob-daglijst ook tegen de "
            "BetExplorer-fixturespagina gelegd: 2/1/2/2/1/1 vandaag, ZES VAN DE ZES GELIJK."
        ),
        "STAGE_0_WIKKELDE_NEGEN_PICKS_EN_DRIEENZESTIG_SCHADUWRIJEN_AF": (
            "Negen echte picks af: VIJF GEWONNEN, VIER VERLOREN. Gewonnen: Malmö FF – "
            "Brommapojkarna Under 3.5 (1-1), Modena – Padova BTTS 'nee' (3-0), Toulouse – Rennes "
            "Over 2.5 (3-2), Gil Vicente – Estoril Over 2.5 (4-1) en Real Sociedad – Sevilla Over "
            "2.5 (2-4). Verloren: Los Angeles FC – St. Louis City Under 3.5 (4-1), Sion – Young "
            "Boys DNB Sion (0-1), Cádiz – Córdoba Under 3.5 (1-3) en Como – Juventus Under 2.5 "
            "(3-0). Daarnaast 63 schaduwrijen (26 gewonnen, 33 verloren, 4 void; drie halve "
            "uitkomsten op een kwartlijn). HET MLS-PLAYOFFDUEL IS OP VERLENGING NAGETROKKEN "
            "(§6d): Los Angeles FC – St. Louis City stond op `reason = FT` zonder verlengings"
            "helften, en de doelpuntminuten zijn 7', 20', 22', 80' en 85' — geen enkel doelpunt "
            "na de 90e minuut, dus 4-1 IS de stand na 90 minuten en er is niets herrekend. ALLE "
            "OPENSTAANDE RIJEN ZIJN AFGEWIKKELD: `ledger.py open` en `shadow.py open` geven na "
            "deze stap beide nul."
        ),
        "STAGE_MIN_2_HONDERDDRIE_TAKKEN_EN_NA_HET_UNSHALLOWEN_VALT_ER_NIETS_TE_MERGEN": (
            "De repo kwam als ONDIEPE KLOON aan (`--is-shallow-repository` -> true, drie "
            "afgekapte punten in `.git/shallow`), en in die toestand meldde `rev-list --count "
            "HEAD..<tak>` bij 93 van de 103 takken tussen 8 en 730 'eigen' commits — precies het "
            "valse alarm dat §3 Stage -2 beschrijft. NA `git fetch --unshallow origin` IS DAT "
            "GETAL BIJ ALLE 103 TAKKEN NUL. `origin/main` is bij het begin van deze run "
            "byte-identiek aan HEAD (dezelfde commit f3b47db, de afronding van Run B van 29 "
            "november), en de sessie staat op branch `claude/stoic-davinci-k1vx6z` met expliciete "
            "toestemming uit de scheduler-prompt om naar `main` te pushen (§6a). Er viel dus "
            "niets te mergen, en `picks.jsonl` bevatte geen openstaande pick van een run die op "
            "een andere tak nooit is afgewikkeld: de negen open picks van Stage 0 stonden alle "
            "negen op `main` zelf. De regels in `prompts/` zijn ná die controle gelezen, zoals §3 "
            "Stage -2 eist."
        ),
        "DE_BRONNEN_EN_WAT_DAT_VANDAAG_KOST": (
            "`api_check.py`: The Odds API OK (18553 credits over, 1447 verbruikt deze maand, 33 "
            "van 34 sportkeys van de repo actief vandaag — de Belgian Pro League stond als enige "
            "NIET actief, en die competitie speelt vandaag niet). API-Football is overgeslagen "
            "omdat `API_FOOTBALL_KEY` niet is gezet, en dat is een BESLUIT van de gebruiker van "
            "27 sep 2026 en geen storing of actiepunt (§3) — het staat hier als boekhouding. GEEN "
            "ENKELE SLEUTEL IS AFGEWEZEN. Fotmob leverde deze run alles: 9 van 9 "
            "wedstrijdcontexten, 12 competitiestanden (zes competities x twee seizoenen) en beide "
            "daglijsten, zonder één fout — dat is de bron waarvan §3 punt 3 zegt dat zijn uitval "
            "vooraan in de notificatie hoort, en hij staat overeind. Wat dicht blijft is "
            "onveranderd en bekend: fbref, Forebet, FootyStats, PredictZ en whoscored achter "
            "Cloudflare, Pinnacle-artikelen 404, Matchbook-blog 530, Betfair-blog 403. Dat kost "
            "vandaag de stap 'geschreven voorspellingen van derden' uit §3 Stage 5 stap 2, en wat "
            "die stap wél oplevert is de de-vigde Pinnacle-prijs apart (zie hierboven). Drie "
            "actieve sportkeys kent de repo niet: 3. Liga (GER), Copa del Rey (ESP — de repo kent "
            "hem wél als competitie maar hij valt tot 1 januari buiten de runlijst) en de UEFA "
            "Nations League (Run C)."
        ),
    }
