"""De `parameters`-tekst van Run B, 30 nov 2026 — apart gehouden zodat
`rb_nov30_publiceer.py` alleen de rekenlogica van 1 november hoeft te zijn.

Vier dingen die vandaag vooraan horen:

* **VIER van de zeventien competities spelen, met vier duels in het inzetvenster** — de krapste
  runlijstdag van de maand, en de maandagcap van 40 kapt niets af.
* **NUL bets, en de reden is per duel een andere poort.** Dat is de eerlijke uitkomst van
  §5b: geen enkele selectie haalt de ondergrens die de rangorde zelf stelt.
* **De dagranglijst is leeg terwijl er twee kandidaten op de ruwe lijst staan** — Lillestrøm
  (poort 7 dicht) en Catanzaro (edge onder de ondergrens van `toplist.NEAR`).
* **De Pinnacle-toets wijst vandaag de ANDERE kant op dan de Under-reeks**: de eigen Under-kant
  staat −2,59 pp ónder Pinnacle in plaats van erboven.
"""


def parameters(res, max_shortlist_waarde):
    return {
        "HERIJKING": (
            "recalibrate.apply, fit op uitslagen uit data/calibration.jsonl — a=1,028, b=0,018 op "
            "9471 afgerekende gevallen, fitted_through 2026-11-29. DAT IS DE VORIGE RUNDAG, dus "
            "calibration.py settle is niet blijven liggen (§6b-5c eist die controle aan dit ene "
            "getal). De fit VERHOOGT een kans over vrijwel de hele speelbare band (+0,5 pp op 50%, "
            "+0,9 pp op 70%) en verlaagt alleen onder ongeveer 33%. Vandaag tilt hij de twee "
            "kandidaten die er zijn: Lillestrøm – Hamarkameratene 1X2 van +3,22 naar +3,98 pp en "
            "Catanzaro – Avellino Over 2.5 van +1,23 naar +1,80 pp. GEEN VAN BEIDE HAALT DAARMEE "
            "IETS: de eerste staat achter een dichte poort 7 en de tweede blijft onder de "
            "ondergrens van 3,0 pp die `toplist.NEAR` aan de rangorde stelt. LEES DE FIT NIET ALS "
            "'het model is goed gekalibreerd en dus goed': hij is gefit op de ONGESELECTEERDE "
            "ijksteekproef (§1g, 20 sep 2026), en de scheefstand die telt zit in de GESELECTEERDE "
            "groep — die staat vandaag op z = +5,04 over 161 gespeelde Unders."
        ),
        "MAX_DEEP_ANALYSES": res["afkapping"]["cap"],
        "MAX_SHORTLIST": max_shortlist_waarde,
        "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
        "MAX_LIGHT_IN_SHORTLIST": 2, "MIN_ODDS": 1.30, "MAX_ODDS": 6.00,
        "SHRINK": 1.00, "XG_WEIGHT": 0.80, "CREDIBILITY_K": 8, "LEVEL_SCALE": 1.032,
        "SELECTIE": "§5b — rangorde over de hele runlijst, drempel als afkapping",
        "NUL_BETS_EN_WAAROM_DAT_GEEN_LEGE_RUN_IS": (
            "MAX_SHORTLIST is 2 op maandag (ranking.max_shortlist; de wijziging van 18 nov 2026 "
            "bindt sinds 19 nov). Er staan NUL regels, en dat is niet omdat er niets is bekeken "
            "maar omdat geen van de vier duels een selectie oplevert die mag meedingen. Per duel: "
            "(1) LILLESTRØM – HAMARKAMERATENE levert de hoogste edge van de dag, +3,98 pp op '1' "
            "@1,6762 (Matchbook, beurs; 1,69 bruto), maar POORT 7 STAAT DICHT op de thuiskant — "
            "Lillestrøm had 3,9 dagen rust tegen 9,1 bij HamKam, dus ≤ 4 dagen én ≥ 2 dagen minder "
            "dan de tegenstander, exact het ruststcriterium van §1c. Poort 7 houdt alleen tegen en "
            "stelt niets bij, dus die selectie is geen bet en ook geen rangordekandidaat. "
            "(2) UNIVERSITATEA CRAIOVA – DINAMO BUCUREȘTI: alle drie de 1X2-selecties hebben een "
            "NEGATIEVE edge (−2,23, −3,12 en −3,33 pp) en vallen bovendien op poort 5 "
            "(tweede_methode). Deze competitie heeft geen sportkey bij The Odds API, dus er zijn "
            "maar drie selecties in één markt — het BetExplorer-marktgemiddelde over 16 boeken. "
            "(3) REAL OVIEDO – CELTA FORTUNA komt op data_tier NONE uit: BEIDE ploegen moeten "
            "worden omgerekend (Oviedo degradant uit La Liga, Celta Fortuna promovendus uit de "
            "Primera Federación) en bij Celta Fortuna ligt de verdediging op 1,042 buiten het "
            "gemeten bereik 0,498–0,925 van het divisiepaar LaLiga2/Primera Federación. Poort 4 "
            "(data_tier ≠ NONE) sluit dat duel, en dat is de bedoeling: §4 eist dat een omrekening "
            "buiten haar gemeten bereik luidruchtig faalt in plaats van stil te gokken. "
            "(4) CATANZARO – AVELLINO is het enige FULL-duel van de dag en de sterkste selectie is "
            "Over 2.5 @1,882 op +1,80 pp. Alle negen poorten staan daar open — `failed_gate` is "
            "`edge` en dat is onder §5b geen poort meer — maar de rangorde heeft haar eigen "
            "ONDERGRENS: `toplist.NEAR` eist 3,0 pp op FULL, met de uitleg 'wat te zwak is om te "
            "loggen, is te zwak om te spelen'. +1,80 pp haalt die niet. "
            "DIT IS DUS GEEN GEVAL VAN DE LIJSTLENGTE: er is geen enkele gekwalificeerde selectie "
            "die op MAX_SHORTLIST strandde, dus er komt geen `gekwalificeerd_niet_gepubliceerd`- "
            "regel en geen `lijstlengte`-rij bij. Die reeks blijft op 36 kandidaten, 35 "
            "afgewikkeld, 17 winnaars, +5,45u = +15,6% staan. De gebruiker kijkt bij 100 "
            "afgewikkelde gevallen opnieuw (§5b, 18 nov 2026); het zijn er 35, dus die vraag "
            "hoort vandaag niet gesteld."
        ),
        "VIER_COMPETITIES_EN_NUL_AFGEKAPT": (
            "Vier van de zeventien competities uit `prompts/run-b.md` spelen in het venster "
            "[08:00 NL 30 nov, 08:00 NL 1 dec), met samen vier duels — één per competitie. De "
            "dertien stille zijn `GEEN WEDSTRIJD` en geen gat (§3 Stage 2), en dat is langs drie "
            "onafhankelijke wegen nagetrokken: `idcheck.py` 33 van 33 groen met afsluitcode 0, de "
            "twee daglijsten van `runwindow.py` (46 competities en 89 duels op 30 nov, 42 en 139 "
            "op 1 dec), en BetExplorer per competitie — 17 van 17 eens over het aantal duels, 4 "
            "tegen 4. De maandagcap van 40 kapt NIETS af: `afgekapt = 0`, laagste datarijkdom in "
            "de run 4,75 (Real Oviedo – Celta Fortuna) en hoogste 7,5 (Universitatea Craiova – "
            "Dinamo București). De tierverdeling is 1 FULL, 2 LIGHT en 1 NONE. Alle vier de duels "
            "zijn speelbaar (`playable = True`): twee om 19:00 NL en twee om 20:30 NL. Er is "
            "vandaag geen enkel duel in een Amerikaanse tijdzone — MLS en Série A (BRA) spelen "
            "niet — dus de band van 00:00 tot 08:00 NL waar `runwindow.py` voor is gemaakt, is "
            "leeg."
        ),
        "DRIE_VAN_DE_VIER_DUELS_GAAN_LANGS_DE_OMREKENING_VAN_PARAGRAAF_4": (
            "Lillestrøm staat niet in de Eliteserien-stand van 2025 en is omgerekend uit de "
            "1. Divisjon (Fotmob 203): relatieve aanval 1,815 en verdediging 0,375 over 30 duels, "
            "met de op 9 okt 2026 zelf gemeten factor voor het paar Eliteserien/1. Divisjon "
            "(×0,600 aanval, ×1,592 verdediging, n=22) naar 1,089/0,598. BEIDE waarden liggen "
            "BINNEN het gemeten bereik, dus het duel komt op LIGHT uit in plaats van NONE — de "
            "omrekening verlaagt het tier altijd, ook als ze lukt. Bij Real Oviedo – Celta "
            "Fortuna moeten BEIDE ploegen worden omgerekend en lukt dat voor één van de twee niet: "
            "Oviedo (degradant uit La Liga, 0,508/1,172 over 38 duels) valt binnen het bereik van "
            "SP1/SP2 down, maar Celta Fortuna's verdediging van 1,042 valt buiten 0,498–0,925 van "
            "LaLiga2/Primera Federación up. Dat geeft NONE. Universitatea Craiova – Dinamo "
            "București heeft geen promovendus en Catanzaro – Avellino ook niet."
        ),
        "ELITESERIEN_SPEELT_ZIJN_LAATSTE_SPEELDAGEN_EN_KRIJGT_DAAROM_ROUTE_LOPEND": (
            "Eliteserien is een kalenderjaarcompetitie met 28 van de 30 speeldagen gespeeld, dus "
            "ruim over `SEASON_MATURE_SHARE`: `model.league_level` kiest route `lopend` en haalt "
            "het niveau rechtstreeks uit het lopende seizoen (thuis 1,933 / uit 1,444 / basis "
            "1,720) in plaats van uit vorig seizoen × de gepoolde uplift (§3 Stage 5, 24 sep "
            "2026). De seizoensnotatie is `\"2025\"`/`\"2026\"` en niet `\"2025/2026\"`, want "
            "Fotmob valt op een onbekende notatie stil terug op het lopende seizoen "
            "(`run-b.md`). Romanian SuperLiga krijgt óók route `lopend` omdat hij geen xG heeft en "
            "dan het doelpuntgemiddelde de noemer is. `uplift_observations` laat daarom TWEE van "
            "de vier competities uit de pool: Eliteserien (halverwege het seizoen) en Romanian "
            "SuperLiga (geen xG in vorig of lopend seizoen). De gepoolde factor komt daarmee op "
            "1,0323 over 30 speeldagen in twee competities (Segunda División en Serie B). Dat "
            "weglaten is zelf de meting en staat hier daarom uitgeschreven in plaats van stil te "
            "blijven (§3 Stage 5)."
        ),
        "DE_UNDER_REEKS_STAAT_NOG_STEEDS_SCHEEF_EN_DE_PINNACLE_TOETS_WIJST_VANDAAG_DE_ANDERE_KANT_OP": (
            "De hardste negatieve meting van dit logboek blijft staan en groeit: de FULL-Under-"
            "reeks staat op 161 afgewikkelde picks, −17,5% rendement, 71 winnaars, t = −2,35, en "
            "over alle tiers samen 201 gevallen op −16,3% bij t = −2,46. `margins.py goalbias` "
            "meet op de 161 duels waarin werkelijk een Under is gespeeld +0,661 doelpunt per duel "
            "méér dan de eigen lambda zei, z = +5,04, terwijl de hele populatie van 2700 "
            "doorgerekende duels op +0,012 staat (z = +0,35) — dus SELECTIE en geen rekenfout. De "
            "Over-kant staat op 120 gevallen, +7,0%, t = +0,80. "
            "WAT ER VANDAAG BIJ KOMT EN WAT DE ANDERE KANT OP WIJST: de onafhankelijke toets tegen "
            "Pinnacle. Over de twee (duel, lijn)-paren van vandaag staat de eigen Under-kant "
            "−2,59 pp ÓNDER Pinnacle (0 van 2 erboven): op de 3,25-lijn van Lillestrøm – "
            "Hamarkameratene eigen 49,3% tegen Pinnacle's de-vigde 53,2% (−3,86 pp) en op de "
            "2,5-lijn van Catanzaro – Avellino eigen 46,5% tegen 47,8% (−1,33 pp), bij "
            "Pinnacle-marges van 3,3% en 3,6%. Dat is het omgekeerde van 29 november (+1,90 pp "
            "over 36 paren) en het is met twee paren ook niets: §6d eist ~30 gevallen en dit zijn "
            "er twee. NOEM HET DAAROM ALS WAARNEMING EN NIET ALS KEER. "
            "WAT HIERUIT NIET VOLGT: geen poort erbij, geen lat verzet, geen quotum op markten. "
            "NIETS VERZET."
        ),
        "POORT_9_HIELD_NUL_SELECTIES_TEGEN_EN_DAT_IS_PER_ONTWERP": (
            "`unders.check` bindt uitsluitend in de band tussen de gewone drempel (8,0) en de "
            "verzwaarde lat (10,0) op FULL, en vandaag zit daar geen enkele selectie in — de "
            "hoogste Under-edge van de dag is −3,06 pp (Catanzaro – Avellino Under 2.5, en die "
            "valt bovendien op poort 5). Er is dus niets voor poort 9 te doen. De stand van de "
            "reeks, als meting: `doelpunten_onder` 58 kandidaten, 56 afgewikkeld, 21 winnaars, "
            "−16,92u = −30,2% — de poort bespaart geld en doet zijn werk. §1h, §6c en §9 (rem 3) "
            "verbieden het opnieuw stellen van de vraag over uitbreiding naar de band onder 8,0; "
            "die is van 22 t/m 26 november voorgelegd en op 27 november door Run B teruggezet naar "
            "`owner = ik` omdat de meting de uitbreiding niet steunt. Dat gebeurt hier dus niet. "
            "NIETS VERZET."
        ),
        "POORT_8_HIELD_NUL_SELECTIES_TEGEN": (
            "`sides.check` heeft vandaag geen enkele selectie geblokkeerd: bij Lillestrøm en "
            "Catanzaro staan `poort8_geblokkeerd` en `poort8_ruw` leeg, bij Craiova ook. Dat komt "
            "doordat de kandidaten die een kant hebben alle drie op de FAVORIETENkant staan "
            "(Lillestrøm 1 @1,6762 op 62,9% marktkans) of boven `UNDERDOG_FLOOR` liggen. De stand "
            "van de reeks, als meting zoals §1e sinds 5 okt 2026 voorschrijft: `underdog` 513 "
            "kandidaten, 484 afgewikkeld, 240 winnaars, −11,63u = −2,4%; de tegenhanger "
            "`underdog_ruw` 17 gevallen op −8,8%. Die twee blijven twee populaties en mogen nooit "
            "worden opgeteld. De reeks staat negatief, dus er is vandaag geen aanleiding om de "
            "vraag van 5 oktober opnieuw te stellen."
        ),
        "DE_NIVEAUCORRECTIE_SCHUIFT_VERDER_VAN_NUL_AF_EN_IS_NOG_NIET_TE_BEOORDELEN": (
            "§6g eist dat op de duels van ná 3 november de regel 'gemiddeld totaal' van "
            "`gridfit.py measure` naar nul zakt en de fout op P(Under 2.5) klein blijft. Stand "
            "vandaag op die 724 duels (gisteren 638): gemiddeld totaal voorspeld 3,094 tegen "
            "werkelijk 2,997, dus −0,097 per duel bij z = −1,40, en P(Under 2.5) voorspeld 41,15% "
            "tegen werkelijk 42,54%, dus +1,39 pp bij z = +0,76. Vóór de correctie stond datzelfde "
            "gemiddelde op +0,100 (z = +1,93) en P(Under 2.5) op −2,35 pp; gisteren op −0,086 en "
            "+0,95 pp. DE FOUT LOOPT DUS WEER VAN NUL AF, niet ernaartoe: van +0,95 naar +1,39 pp "
            "op P(Under 2.5) en van −0,086 naar −0,097 op het gemiddelde, met 86 duels erbij. Dat "
            "is een omslag van het teken ten opzichte van vóór 3 november en beide z-waarden "
            "liggen onder 1,5 — te weinig om iets te beslissen, en §6g schrijft ook niets anders "
            "voor dan meten. De gepaarde toets op dezelfde populatie wijst nog steeds geen variant "
            "aan die de lat haalt: `scale = 1.032` bovenop het huidige grid geeft −0,00460 bij "
            "t = −2,16, en de drie `narrow`-varianten zijn alle drie negatief. NIETS VERZET."
        ),
        "EEN_VAN_DE_VIER_COMPETITIES_DRAAIT_OP_HET_GRATIS_MARKTGEMIDDELDE": (
            "Romanian SuperLiga heeft geen sportkey bij The Odds API, dus zijn 1X2 komt van het "
            "BetExplorer-marktgemiddelde over 16 boeken (1 @1,71, X @3,57, 2 @4,50) en er is daar "
            "geen beste prijs, geen Asian Handicap, geen Draw No Bet, geen Double Chance en geen "
            "Over/Under. Het is bovendien exact de competitie zonder xG bij Fotmob "
            "(coverage.json: has_xg=false), dus hij draait op doelpunten als sterktemaat en komt "
            "op LIGHT uit met de lat van 16,0 pp (`prompts/run-b.md`). Het duel komt daardoor met "
            "één markt en drie selecties de analyse in, en alle drie hebben een negatieve edge. De "
            "edge valt daar systematisch TE LAAG uit omdat een marktgemiddelde strenger is dan een "
            "beste prijs (§1a), dus dit is conservatief en geen risico op te veel bets."
        ),
        "MARKTBALANS_OP_DE_INKOOP": (
            "§1a eist dat geen enkele run voor de hele runlijst maar één soort markt koopt, en dat "
            "is vandaag gehaald: alle DRIE de inkoopbare competities (Eliteserien, Segunda "
            "División, Serie B) kregen de volledige bulk (h2h + spreads + totals, 3 credits per "
            "competitie), dus drie van de drie hebben zowel een uitkomstmarkt (1X2, AH, DNB, DC) "
            "als een doelpuntenmarkt (O/U). Plafond `suggest_cap(18528, 1)` = 9254 credits, "
            "`split_budget(9254, 3)` = (3, 3), uitgegeven 9 aan de bulk en 0 aan BTTS — er is geen "
            "enkel duel met een kandidaat-edge, dus de tweede ronde van §1a stap 2 kocht niets. "
            "Samen 9 van 9254, nog 18519 over. ER ZIJN NUL GEPUBLICEERDE BETS, dus er is geen "
            "verdeling over de twee soorten markten om te melden; de inkoop zelf was voor alle "
            "drie de competities volledig."
        ),
    }
