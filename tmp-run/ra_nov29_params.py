"""De `parameters`-tekst van Run A, 29 nov 2026 — apart gehouden zodat `ra_nov29_publiceer.py`
alleen de rekenlogica hoeft te zijn (zelfde opzet als `ra_nov28_params.py`).

Vijf dingen die vandaag vooraan horen:

* **ALLE VIJF de gekwalificeerde selecties zijn een Over/Under, en op BEIDE kanten van die as
  meet §6g nu een SIGNIFICANT selectie-effect.** `margins.py goalbias` van vandaag: Under
  gespeeld +0,665 doelpunt per duel over 158 gevallen bij z = +5,02, Over gespeeld −0,414 over 90
  bij z = −2,13. Die tweede is vandaag voor het eerst over de twee standaardfouten heen (gisteren
  −1,87). Het MODEL staat goed (+0,018 over 2614 duels, z = +0,53).
* **DE ZONDAGLIJST IS VIER REGELS EN ER ZIJN ER VIJF, dus de lijstlengte BINDT.** Fulham – AFC
  Bournemouth strandt als rang 5 en wordt een `lijstlengte`-rij (§5b, 26 sep 2026).
* **PINNACLE IS HET BIJ ALLE VIJF ONEENS, en bij vier van de vijf fors.** Zie hieronder.
* **De cap bindt niet** (43 duels op een zondagcap van 55) en er is niets afgekapt.
* **De fit is bij het rekenen actueel** (`fitted_through` = 2026-11-28), maar `calibration.py
  settle` is deze run per ongeluk ná de eerste analysepas gedraaid; de analyse is daarom opnieuw
  gedraaid op de bijgewerkte fit. Zie `HERIJKING`.
"""


def parameters(res, max_shortlist_waarde):
    return {
        "HERIJKING": (
            "recalibrate.apply, fit op uitslagen uit data/calibration.jsonl — a=1,028, b=0,018 op "
            "9207 afgerekende gevallen, fitted_through 2026-11-28. §6b-5c eist dat dat getal op de "
            "vorige rundag staat of daarna, en de vorige rundag IS 28 november, dus de fit is bij "
            "het rekenen van vandaag actueel. LET OP DE VOLGORDE, want die is deze run eerst FOUT "
            "GEGAAN en daarna hersteld: `calibration.py settle` is pas ná de eerste analysepas "
            "gedraaid, zodat die pas nog op `fitted_through = 2026-11-27` rekende (a=1,037, "
            "b=0,024). Na het afwikkelen van 285 waarnemingen (9606 van 9654 compleet) is de "
            "analyse VOLLEDIG OPNIEUW gedraaid op de bijgewerkte fit; de gepubliceerde cijfers "
            "komen uit die tweede pas. Het verschil was klein maar niet nul — de nieuwe fit tilt "
            "een kans 0,04 tot 0,27 pp MINDER op dan de oude — en het raakte geen enkele "
            "poortuitkomst: dezelfde vijf regels, met edges 0,2 tot 0,3 pp lager. Dat is geen "
            "vrijbrief: Arsenal – Manchester City staat op +7,64 pp tegen een lat van 8,0 en Lyon "
            "– Monaco op ruw +7,80 tegen herijkt +8,21, dus een verschuiving van twee tienden kan "
            "op zo'n dag wél een regel kosten of opleveren. DE FIT VERHOOGT EEN KANS OVER VRIJWEL "
            "DE HELE SPEELBARE BAND: -0,1 pp op 30%, +0,2 pp op 40%, +0,5 pp op 50%, +0,7 pp op "
            "60%, +0,9 pp op 70%, +0,9 pp op 80%. Bij alle vijf de regels tilt hij de kans dus OP, "
            "en bij geen van de vijf is dat beslissend: `bet_beide` is bij ALLE VIJF waar, dus "
            "elke regel haalt zijn lat ook op de ruwe schaal. Het ruwe model zei gemiddeld 33,3% "
            "en het gebeurde 33,3%. LEES DAT NIET ALS 'het model is goed': het is gekalibreerd op "
            "de ONGESELECTEERDE ijksteekproef (§1g, 20 sep 2026), en de scheefstand die telt zit "
            "in de GESELECTEERDE groep — `ledger.py stats` verwachtte over 552 afgewikkelde bets "
            "331,5 winnaars en er werden er 258 (-73,5), met een Brier van 0,2626 tegen 0,2437 "
            "voor de markt. De markt schat nog steeds scherper, en dat is de regel die telt."
        ),
        "MAX_DEEP_ANALYSES": res["afkapping"]["cap"],
        "MAX_SHORTLIST": max_shortlist_waarde,
        "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
        "MAX_LIGHT_IN_SHORTLIST": 2, "MIN_ODDS": 1.30, "MAX_ODDS": 6.00,
        "SHRINK": 1.00, "XG_WEIGHT": 0.80, "CREDIBILITY_K": 8,
        "LEVEL_SCALE": 1.032,
        "SELECTIE": "§5b — rangorde over de hele runlijst, drempel als afkapping",

        "ALLE_VIJF_DE_REGELS_ZIJN_EEN_DOELPUNTENMARKT_EN_BEIDE_KANTEN_STAAN_NU_SIGNIFICANT_SCHEEF": (
            "LEES DIT EERST. Toulouse – Rennes Over 2.5, Como – Juventus Under 2.5, Gil Vicente – "
            "Estoril Over 2.5, Real Sociedad – Sevilla Over 2.5 en (als rang 5) Fulham – AFC "
            "Bournemouth Over 2.5: VIJF VAN DE VIJF zijn een Over/Under, vier op de Over-kant en "
            "één op de Under-kant. Geen enkele uitkomstmarkt haalde de lijst, terwijl alle zes de "
            "markten te koop waren in alle dertien competities. `margins.py goalbias` van vandaag "
            "meet op BEIDE kanten een selectie-effect en ze zijn nu BEIDE significant: UNDER "
            "GESPEELD +0,665 DOELPUNT PER DUEL OVER 158 GEVALLEN BIJ z = +5,02, OVER GESPEELD "
            "-0,414 OVER 90 BIJ z = -2,13. Die tweede is vandaag voor het eerst over de twee "
            "standaardfouten (gisteren -1,87 over 87). Het MODEL staat daarentegen goed: +0,018 "
            "doelpunt per duel over 2614 doorgerekende duels, z = +0,53. Die twee regels mogen "
            "nooit worden opgeteld (§6g) — de bovenste meet het model, de onderste de selectie — "
            "maar ze wijzen hetzelfde aan: de routine kiest aan BEIDE uiteinden van de "
            "doelpuntenas juist de duels waar haar eigen lambda de verkeerde kant op staat. Speelt "
            "ze Under, dan vallen er ruim een half doelpunt MEER dan ze verwachtte; speelt ze "
            "Over, dan vallen er vier tiende MINDER. Een dag waarop alle vijf de regels op die as "
            "staan, is dus precies de dag waarop deze meting het hardst meeweegt. DIT IS GEEN "
            "GROND OM VANDAAG EEN LAT TE VERZETTEN (§6d, §1h): poort 9 staat en een run verzet hem "
            "niet op eigen initiatief. Het hoort in het rapport en in de voorbeschouwingen, en de "
            "vraag hoort pas voorgelegd te worden als `gridfit.py measure` op een grotere "
            "homogene reeks iets anders zegt dan op 28 oktober."
        ),
        "PINNACLE_IS_HET_BIJ_ALLE_VIJF_ONEENS_EN_BIJ_VIER_VAN_DE_VIJF_FORS": (
            "De scherpste bookmaker van de markt (marge 2,7 tot 3,4% op deze vijf) ligt bij geen "
            "enkele regel dicht bij de eigen kans, en de richting van het verschil volgt exact de "
            "kant die gespeeld wordt. Op P(Under), eigen kans tegen Pinnacle's de-vigde: COMO – "
            "JUVENTUS (de enige Under) 66,8% tegen 48,6%, oftewel +18,24 pp BOVEN Pinnacle — de "
            "grootste afwijking van de hele dag, op precies de kant waar §6g z = +5,02 meet. En de "
            "vier Overs liggen alle vier de andere kant op: Toulouse – Rennes -14,66 pp, Gil "
            "Vicente – Estoril -12,03, Fulham – AFC Bournemouth -9,30, Real Sociedad – Sevilla "
            "-6,40 (een negatief getal op de Under-kant betekent dat het model MEER doelpunten "
            "verwacht dan Pinnacle). Over alle 38 (duel, lijn)-paren van vandaag: gemiddeld -1,38 "
            "pp op de Under-kant, 14 van 38 boven Pinnacle. HARDE GRENS (§2/§4): dit getal zit "
            "niet in `my_prob` en niet in `prob_sources`; het is marktafgeleid en hoort in de "
            "vergelijking. Maar het hoort er wél bij te staan, want het is het enige "
            "onafhankelijke expertoordeel dat deze run kan ophalen, en het is het bij alle vijf "
            "oneens."
        ),
        "DE_LIJSTLENGTE_BINDT_VANDAAG_WEL_EN_DAT_KOST_FULHAM": (
            "Vijf selecties haalden alle negen de poorten EN hun eigen drempel EN hun ruwe schaal "
            "(`bet_beide` vijf van de vijf), en er passen VIER regels in de zondaglijst "
            "(`ranking.max_shortlist` = 4 op zondag sinds 19 nov 2026 — de zondag splitst sinds "
            "die datum van de zaterdag, dus het zijn vier regels en geen vijf). FULHAM – AFC "
            "BOURNEMOUTH, Over 2.5 @1,8526, +9,34 pp, score 5,914, komt als RANG 5 binnen en "
            "wordt daarmee geen bet maar een `gekwalificeerd_niet_gepubliceerd`-blok plus een "
            "`near_miss` met `failed_gate = \"lijstlengte\"` (§5b, 26 sep 2026). Er is geen enkele "
            "poort die hem heeft tegengehouden, en daarom staat hij op de pagina BOVENAAN de "
            "dekkingsrapportage, groen gemarkeerd (§5, 18 nov 2026). De reeks `lijstlengte` staat "
            "daarmee op 35 rijen, 34 afgewikkeld, +4,60u = +13,5%. DE GEBRUIKER KIJKT OPNIEUW BIJ "
            "100 AFGEWIKKELDE GEVALLEN en niet eerder (§5b, 18 nov 2026); een run verandert "
            "`MAX_SHORTLIST` nooit op eigen initiatief."
        ),
        "DE_CAP_BINDT_NIET_EN_ER_IS_NIETS_AFGEKAPT": (
            "43 duels in het inzetvenster op een ZONDAGcap van 55 (`ranking.max_deep_analyses`), "
            "dus `afgekapt = 0` en de dekkingstabel krijgt geen `AFGEKAPT`-regel. De datarijkdom "
            "van de hele run loopt van 5,0 tot 8,0; er is geen laagste-die-het-haalde en geen "
            "hoogste-die-afviel om te noemen, want er viel niets af. Alle 43 duels kregen hun "
            "context vóór de rangschikking opgehaald (§3 Stage 4) en bij geen enkel duel gaf "
            "`context.fetch_match_context` een fout."
        ),
        "TIEN_OMREKENINGEN_EN_DRIE_ERVAN_LOPEN_OP_NONE_UIT": (
            "Tien duels hebben een ploeg die niet in de stand van 2025/2026 staat en gaan langs "
            "`promotion.convert` (§4): Hull City, Monza, Deportivo A Coruña, Cardiff City, ADO Den "
            "Haag, Çorum FK, Erzurumspor FK, Lyngby, AC Horsens en Wieczysta Kraków. Geen enkel "
            "duel heeft er een aan beide kanten. ZEVEN rekenen door op `LIGHT` (een omgerekende "
            "ploeg is nooit `FULL`) en DRIE komen op `NONE` uit omdat `conversion_in_range` de "
            "omrekening weigert — Crystal Palace – Hull City, Fenerbahçe – Erzurumspor FK en "
            "Randers FC – AC Horsens. Dat is de Coventry-val die precies doet waarvoor hij "
            "bestaat: buiten het gemeten invoerbereik is de factor een extrapolatie en geen "
            "meting. Lees die drie dus NIET als een bronstoring en niet als `GEEN WEDSTRIJD` — er "
            "is gewoon geen verantwoorde kansinput, en §2 zegt dan geen bet."
        ),
        "HET_NIVEAU_KOMT_BIJ_TWAALF_VAN_DE_DERTIEN_UIT_VORIG_SEIZOEN_PLUS_UPLIFT": (
            "`league_level` kiest per competitie de route en legt hem vast (§3 Stage 5). TWAALF "
            "competities staan op `vorig+uplift` (lopend seizoen onder de helft van zijn "
            "speeldagen) en ÉÉN op `lopend`: de Danish Superliga, op 16 van 22 speeldagen, dus "
            "halverwege — daar komt het niveau uit het lopende seizoen zelf en niet uit de "
            "gepoolde correctie. De gepoolde uplift-factor staat op 1,1131 over 163 speeldagen in "
            "twaalf competities; de Danish Superliga is als enige uit `uplift_observations` "
            "overgeslagen, met reden, en dat hoort er zo bij te staan — een stil weggelaten "
            "waarneming is hetzelfde probleem als een stille truncatie."
        ),
        "DE_INKOOP_IS_VOLLEDIG_EN_DE_MARKTBALANS_SLAAGT_ZO_RUIM_ALS_HIJ_KAN": (
            "Plafond `suggest_cap(18674, 2)` = 4663 credits, verdeling `split_budget(4663, 13)` = "
            "13 spreads / 13 totals, en de bulk paste voor ALLE DERTIEN competities (3 credits "
            "elk: h2h + spreads + totals, 39 van 4663). Daarna 32 BTTS-aanroepen voor de 32 duels "
            "met een kandidaat-edge (§1a stap 2, de vereniging van beide schalen), samen 71 "
            "credits van een plafond van 4663 — nog 18603 over. DE MARKTBALANS-CONTROLE SLAAGT "
            "MAXIMAAL: dertien van de dertien competities hebben zowel een doelpuntenmarkt als "
            "een uitkomstmarkt, dus alle zes de markten konden in elke competitie meedingen. Dat "
            "is precies waarom de uitkomst van vandaag — vijf van de vijf op de doelpuntenas — "
            "NIET aan de inkoop kan worden toegeschreven (§1a, 29 aug 2026). Deze keer is het de "
            "analyse die spreekt, en dat maakt de meting van `goalbias` hierboven juist "
            "zwaarwegender en niet lichter."
        ),
        "STAGE_0_WIKKELDE_TIEN_PICKS_EN_TWEEENZEVENTIG_SCHADUWRIJEN_AF": (
            "Tien echte picks af: VIJF GEWONNEN, VIJF VERLOREN. Gewonnen: Vancouver Whitecaps DNB "
            "(0-1), Manchester United – Brentford Over 2.5 (0-4), AFC Wimbledon – Barnsley Under 3 "
            "(2-0), Rosenborg – Molde Under 4 (2-1) en Motherwell DNB (3-0). Verloren: Las Palmas "
            "– FC Andorra Under 2.5 (4-1), Hamburger SV – Bayern München Over 3.5 (0-0), "
            "Bodø/Glimt – KFUM Under 4.5 (6-0), Torino – Lazio Under 2.5 (1-2) en Vitória de "
            "Guimarães – Estrela da Amadora Over 2.5 (1-1). Daarnaast 72 schaduwrijen (35 "
            "gewonnen, 32 verloren, 4 void, 1 halve uitkomst op een kwartlijn). ALLE MLS-DUELS "
            "ZIJN OP VERLENGING NAGETROKKEN: het zijn playoffduels, dus `status.scoreStr` kan de "
            "eindstand ná verlenging zijn (§6d). Alle zes afgewikkelde MLS-duels stonden op `FT` "
            "met geen enkel doelpunt na de 90e minuut, dus de stand na 90' is gelijk aan de "
            "eindstand en er is niets herrekend. Twee schaduwrijen blijven open: Portland Timbers "
            "– FC Dallas had bij het afwikkelen nog niet afgetrapt."
        ),
        "STAGE_MIN_2_HONDERDTWEE_TAKKEN_NAGELOPEN_OP_DE_INHOUD_EN_NIET_OP_DE_GRAAF": (
            "`branchaudit.py --ref HEAD` over 102 takken, per record op de inhoud. `origin/main` "
            "is bij het begin van deze run BYTE-IDENTIEK aan HEAD (dezelfde commit a149913), en "
            "van de elf takken die geschiedenis met HEAD delen staat er geen enkele vóór. DE "
            "OVERIGE 91 TAKKEN HEBBEN EEN NIET-VERWANTE GESCHIEDENIS (`git merge-base` geeft "
            "LEEG): de geschiedenis is op 18/19 nov 2026 herschreven, en commit e971ac5 "
            "('Vereniging vóór het opruimen') zegt zelf dat de tien bladpaden die branchaudit op "
            "oudere takken vond toen in `main` zijn verwerkt. Dat is de reden dat de commitgraaf "
            "daar honderden 'eigen' commits meldt die er inhoudelijk allemaal al in zitten — "
            "precies het valse alarm dat §3 Stage -2 beschrijft, nu in zijn scherpste vorm. "
            "PICKS.JSONL, CONTEXT-LOG.JSONL EN CALIBRATION.JSONL ZIJN VOLLEDIG (619, 2748 en 9637 "
            "records, nul ontbrekend). De twee bekende uitzonderingen staan er nog en zijn opnieuw "
            "per record nagerekend: de VIER kale `shadow-2026-10-03-c-*`-rijen zijn op 7 nov 2026 "
            "met opzet verwijderd als dubbeltelling (de bewaarde rijen dragen de `-p8-0`-suffix, "
            "alle vier aanwezig op HEAD) en §3 Stage -2 zegt met zoveel woorden ze bij een merge "
            "NIET aan te vullen; de VIJFTIEN `source-health`-bladpaden staan alle vijftien al op "
            "HEAD, één nestlaag dieper dan het padgewijze oordeel van branchaudit kijkt (in "
            "`last_run_run_*.history[...]` en `detail_history[...]`, per pad nagerekend). "
            "Daarnaast is per bestand in `scripts/` en `prompts/` de laatste wijzigingsdatum op "
            "elke tak vergeleken met HEAD: GEEN ENKELE TAK heeft een nieuwere EN afwijkende versie "
            "van een van de 48 bestanden. Er viel dus niets te mergen, en de regels zijn ná die "
            "controle gelezen zoals §3 Stage -2 eist."
        ),
        "POORT_5_VANGT_DRIEKWART_WEG_EN_POORT_7_KOSTTE_DRIE_DUELS": (
            "614 selecties doorgerekend over 40 duels (de drie `NONE`-duels leveren er nul). Per "
            "poort, geteld over ALLE selecties: `tweede_methode` 476, `edge` 55, `underdog` 26, "
            "`context` 23, `odds` 13, `robuustheid` 8, `doelpunten_onder` 2, en ELF selecties "
            "waar geen enkele poort iets op tegen had. POORT 5 IS MET 476 VAN 614 (78%) OPNIEUW "
            "DE GROOTSTE ZEEF, en dat is geen storing maar de poort die aantoonbaar geld bespaart "
            "(§6d: 356 afgewikkelde kandidaten, -2,6%). Gemeten per duel — de poort waarop de "
            "STERKSTE selectie van dat duel sneuvelde — ziet het er anders uit: `tweede_methode` "
            "14, `underdog` 8, `edge` 6, `context` 3, `NONE` 3, `doelpunten_onder` 2, "
            "`robuustheid` 1, plus de vijf bets en Lyon – Monaco dat alleen op de ruwe schaal "
            "sneuvelde. POORT 7 KOSTTE DRIE DUELS: Sunderland – Tottenham Hotspur (rust: 3 dagen "
            "tegen 8), Roma – Monza (Monza mist 17% van de selectiewaarde tegen 5%) en Auxerre – "
            "Marseille (Auxerre mist 22% tegen 4%). POORT 9 KOSTTE TWEE SELECTIES — Unders op "
            "`FULL` in de band tussen 8,0 en 10,0 pp, precies de band waarvoor hij is gemaakt. De "
            "reeks `doelpunten_onder` staat op 54 afgewikkelde gevallen met -30,7%, dus ruim over "
            "de ~30 van §6d en hard negatief: de poort houdt verliezers tegen en doet zijn werk."
        ),
        "DERTIEN_VAN_DE_ZESTIEN_COMPETITIES_SPELEN_EN_DAT_IS_OP_TWEE_BRONNEN_NAGETROKKEN": (
            "Dertien competities met samen 43 duels in het inzetvenster `[08:00 NL 29 nov, 08:00 "
            "NL 30 nov)`: Premier League 6, Eredivisie 5, Serie A 4, La Liga 4, Belgian Pro "
            "League 4, Danish Superliga 4, Bundesliga 3, Ligue 1 3, Super Lig 3, Ekstraklasa 3, "
            "Primeira Liga 2, Championship 1, Scottish Premiership 1. ALLE 43 STONDEN OP DE "
            "DAGLIJST VAN 29 NOVEMBER ZELF (`source_day`), geen enkel duel kwam van de lijst van "
            "30 november, en alle 43 zijn `playable = True` — er is dus geen duel dat al was "
            "afgetrapt voordat de gebruiker kon inzetten. De Champions League, Europa League en "
            "Conference League hebben geen duel in het venster; dat is `GEEN WEDSTRIJD` en geen "
            "storing (§3 Stage 2). Het aantal duels per competitie is naast de Fotmob-daglijst ook "
            "tegen de BetExplorer-fixturespagina gelegd: 6/4/4/3/3/1/5/2/4/3/1/4/3 vandaag, "
            "dertien van de dertien gelijk."
        ),
        "DE_ZES_BEKERS_STAAN_BUITEN_DE_RUNLIJST_EN_GEEN_VAN_ZES_SPEELT_VANDAAG": (
            "FA Cup, League Cup, Coppa Italia, KNVB Beker, DFB Pokal en Copa del Rey vallen van 1 "
            "juli t/m 31 december buiten de runlijst (`cups.filter_runlist` met de rundag, "
            "besluit van de gebruiker van 18 en 19 nov 2026). Ze krijgen daarom een eigen regel "
            "`BUITEN DE RUNLIJST` in de dekkingstabel en NIET `GEEN WEDSTRIJD` — dat onderscheid "
            "is uitdrukkelijk voorgeschreven (`run-a.md` punt 3). Vandaag valt het samen: geen van "
            "de zes heeft ook werkelijk een duel in de daglijsten van 29 of 30 november, dus het "
            "besluit kost deze run niets. Eerstvolgende keer dat ze meedoen: 1 januari 2027."
        ),
        "DE_DRIE_BRONNEN_DIE_ER_UIT_LIGGEN_EN_WAT_DAT_VANDAAG_KOST": (
            "`api_check.py`: The Odds API OK (18674 credits over, 1326 verbruikt deze maand, 34 "
            "van 34 sportkeys van de repo actief vandaag). API-Football is overgeslagen omdat "
            "`API_FOOTBALL_KEY` niet is gezet, en dat is een BESLUIT van de gebruiker van 27 sep "
            "2026 en geen storing of actiepunt (§3) — het staat hier als boekhouding. GEEN ENKELE "
            "SLEUTEL IS AFGEWEZEN. Fotmob leverde deze run alles: 43 van 43 wedstrijdcontexten, "
            "26 competitiestanden (dertien competities x twee seizoenen) en alle daglijsten, "
            "zonder één fout — dat is de bron waarvan §3 punt 3 zegt dat zijn uitval vooraan in de "
            "notificatie hoort, en hij staat overeind. Wat dicht blijft is onveranderd en bekend: "
            "fbref, Forebet, FootyStats, PredictZ en whoscored achter Cloudflare, Pinnacle-"
            "artikelen 404, Matchbook-blog 530, Betfair-blog 403. Dat kost vandaag de stap "
            "'geschreven voorspellingen van derden' uit §3 Stage 5 stap 2, en wat die stap wél "
            "oplevert is de de-vigde Pinnacle-prijs apart (zie hierboven). The Odds API gaf voor "
            "alle dertien competities zowel h2h als spreads als totals, dus er is geen competitie "
            "waar BetExplorer de enige 1X2-bron was."
        ),
    }
