"""De `parameters`-tekst van Run B, 29 nov 2026 — apart gehouden zodat
`rb_nov29_publiceer.py` alleen de rekenlogica van 1 november hoeft te zijn.

Vier dingen die vandaag vooraan horen:

* **VEERTIEN van de zeventien competities spelen, met 51 duels in het inzetvenster** — de
  ruimste runlijstdag van de maand op 28 november na, en de zondagcap van 55 kapt NIETS af.
* **VIER regels, en twee ervan zijn opnieuw een Under.** Drie halen hun eigen drempel, één komt
  volledig op rangorde (§5b).
* **De Under-reeks heeft vandaag voor het eerst |t| = 2 op FULL gehaald in combinatie met een
  z boven 5 op de selectie-meting** — en de routine publiceert er diezelfde dag twee. Dat is
  geen tegenspraak maar het wel degelijk vermelden waard.
* **Poort 9 hield nul selecties tegen, per ontwerp**, en dat is dezelfde bevinding als op
  28 november: zijn band ligt tussen 8,0 en 10,0 pp op FULL en daar zat vandaag niemand.
"""


def parameters(res, max_shortlist_waarde):
    return {
        "HERIJKING": (
            "recalibrate.apply, fit op uitslagen uit data/calibration.jsonl — a=1,028, b=0,018 op "
            "9207 afgerekende gevallen, fitted_through 2026-11-28. DAT IS DE VORIGE RUNDAG, dus "
            "calibration.py settle is niet blijven liggen (§6b-5c eist die controle aan dit ene "
            "getal). De fit VERHOOGT een kans over vrijwel de hele speelbare band (+0,5 pp op 50%, "
            "+0,9 pp op 70%) en verlaagt alleen onder ongeveer 33%. Vandaag tilt hij alle vier de "
            "regels: Malmö FF – Brommapojkarna van +13,43 naar +14,34 pp, Sion – Young Boys van "
            "+11,69 naar +12,50, Modena – Padova van +9,23 naar +9,92 en Cádiz – Córdoba van "
            "+6,99 naar +7,82. `bet_beide` is voor de bovenste DRIE regels TRUE — die halen hun "
            "drempel op beide schalen — en voor Cádiz FALSE, want die haalt de 8,0 op geen van "
            "beide schalen en staat er puur op rangorde. LEES DE FIT NIET ALS 'het model is goed "
            "gekalibreerd en dus goed': hij is gefit op de ONGESELECTEERDE ijksteekproef (§1g, "
            "20 sep 2026), en de scheefstand die telt zit in de GESELECTEERDE groep — die staat "
            "vandaag op z = +5,02 over 158 gespeelde Unders. Daarom staan poort 8 en poort 9 aan."
        ),
        "MAX_DEEP_ANALYSES": res["afkapping"]["cap"],
        "MAX_SHORTLIST": max_shortlist_waarde,
        "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
        "MAX_LIGHT_IN_SHORTLIST": 2, "MIN_ODDS": 1.30, "MAX_ODDS": 6.00,
        "SHRINK": 1.00, "XG_WEIGHT": 0.80, "CREDIBILITY_K": 8, "LEVEL_SCALE": 1.032,
        "SELECTIE": "§5b — rangorde over de hele runlijst, drempel als afkapping",
        "VIER_REGELS_WAARVAN_DRIE_BOVEN_DE_LAT": (
            "MAX_SHORTLIST is 4 op zondag (ranking.max_shortlist; de wijziging van 18 nov 2026 "
            "bindt sinds 19 nov en splitst de zondag van de zaterdag — `weekday() >= 4` is geen "
            "geldige lezing meer). Er staan precies vier regels: Malmö FF – Brommapojkarna "
            "Under 3.5 @1,6664 (+14,34 pp), Sion – Young Boys Draw No Bet op FC Sion @1,8624 "
            "(+12,50 pp), Modena – Padova BTTS nee @2,00 (+9,92 pp) en Cádiz – Córdoba Under 3.5 "
            "@1,69 (+7,82 pp). Alle vier op FULL, dus MAX_LIGHT_IN_SHORTLIST = 2 bindt niet. "
            "DRIE HALEN EEN AANGETOOND VOORDEEL boven hun eigen drempel van 8,0 en de vierde "
            "staat op RANGORDE: §5b schrijft voor dat dat er per regel bij staat, en dat is de "
            "enige lezing die klopt — dit is het beste van vandaag, geen gevonden voordeel. "
            "DE LIJSTLENGTE BINDT NIET: er zijn drie wedstrijden met een selectie die alle negen "
            "poorten én de drempel haalt en er passen vier regels in de lijst, dus er is geen "
            "enkele `gekwalificeerd_niet_gepubliceerd`-regel. De reeks `lijstlengte` blijft "
            "daarmee op 36 kandidaten, 34 afgewikkeld, 16 winnaars, +4,60u = +13,5% staan. De "
            "gebruiker kijkt bij 100 afgewikkelde gevallen opnieuw (§5b, 18 nov 2026); het zijn "
            "er 34, dus die vraag hoort vandaag niet gesteld."
        ),
        "DE_UNDER_REEKS_HAALT_T_IS_TWEE_EN_ER_STAAN_VANDAAG_TWEE_UNDERS_OP_DE_LIJST": (
            "DIT IS DE BELANGRIJKSTE REGEL VAN VANDAAG EN ZE MOET ONGEMAKKELIJK BLIJVEN STAAN. "
            "Twee van de vier gepubliceerde regels zijn een Over/Under op de Under-kant, en dat "
            "is precies de markt-en-kant waarvan dit logboek de hardste negatieve meting heeft. "
            "Stand vandaag, en alle drie de cijfers zijn vandaag gemeten en niet overgenomen: "
            "(1) de FULL-Under-reeks staat op 157 afgewikkelde picks, -16,5% rendement, 70 "
            "winnaars, t = -2,18 — daarmee is zij de ENIGE reeks in picks.jsonl die |t| = 2 "
            "haalt, en over alle tiers samen 197 gevallen op -15,5% bij t = -2,30; (2) "
            "`margins.py goalbias` meet op de 158 duels waarin werkelijk een Under is gespeeld "
            "+0,665 doelpunt per duel méér dan de eigen lambda zei, z = +5,02, terwijl de hele "
            "populatie van 2614 doorgerekende duels op +0,018 staat (z = +0,53) — dus SELECTIE en "
            "geen rekenfout; (3) de Over-kant staat op 117 gevallen, +5,0%, t = +0,57. "
            "WAT ER VANDAAG BIJ KOMT: de onafhankelijke toets tegen Pinnacle wijst dezelfde kant "
            "op bij de bovenste regel. Op de 3,25-lijn van Malmö FF – Brommapojkarna staat de "
            "eigen P(Under) op 67,51% tegen Pinnacle's de-vigde 53,11% — +14,41 procentpunt, de "
            "grootste afwijking van alle 36 (duel, lijn)-paren van vandaag, bij een "
            "Pinnacle-marge van 4,0%. Bij Cádiz – Córdoba is het +7,09 pp op de hele lijn van 3,0. "
            "Over alle 36 paren staat de eigen Under-kant +1,90 pp boven Pinnacle (21 van 36 "
            "erboven), en op de acht ZUIVERE halve lijnen -0,33 pp — dus de afwijking zit in de "
            "lijnen met pushmassa en niet in de halve. WAT HIERUIT NIET VOLGT: geen poort erbij, "
            "geen lat verzet, geen quotum op markten (§1 verbiedt bets forceren om een verdeling "
            "te halen, en dat geldt ook de andere kant op), en de twee regels blijven staan omdat "
            "de poorten openstaan en de rangorde ze aanwijst. De meting is een reden om ze met "
            "argwaan te lezen, niet een reden om ze op eigen initiatief weg te halen (§1h, §6g). "
            "NIETS VERZET."
        ),
        "POORT_9_HIELD_NUL_SELECTIES_TEGEN_EN_DAT_IS_PER_ONTWERP": (
            "`unders.check` bindt uitsluitend in de band tussen de gewone drempel (8,0) en de "
            "verzwaarde lat (10,0) op FULL, en vandaag zit daar geen enkele selectie in. Malmö FF "
            "– Brommapojkarna staat op +14,34 pp en haalt de lat van 10,0 dus ruim; Cádiz – "
            "Córdoba staat op +7,82 pp en ligt onder de 8,0, waar `unders.check` zelf "
            "`passed = True` geeft met als reden dat `edge` de bindende poort is en niet poort 9. "
            "ONDER §5b IS `edge` GEEN POORT MEER MAAR EEN AFKAPPING, dus die tweede Under is "
            "langs geen enkele doelpuntenrem gegaan. Dat is geen nieuwe bevinding en geen defect: "
            "het is de vraag die van 22 t/m 26 november aan de gebruiker is voorgelegd "
            "(`owner = besluit`) en die Run B van 27 november heeft teruggezet naar `owner = ik` "
            "omdat de meting de uitbreiding niet steunt. §1h, §6c en §9 (rem 3) verbieden het "
            "opnieuw stellen van een voorgelegde vraag, en dat gebeurt hier dus niet. De stand "
            "van de reeks, als meting: `doelpunten_onder` 57 kandidaten, 54 afgewikkeld, 20 "
            "winnaars, -16,58u = -30,7% — de poort bespaart geld en doet zijn werk. Op de "
            "FULL-Under-kant van picks.jsonl per band, niet cumulatief: 0-8 pp n=71 op -17,2%, "
            "8-10 pp n=17 op -33,2%, 10-12 pp n=28 op -12,0%, 12-14 pp n=20 op -14,5%, 14+ pp "
            "n=21 op -8,2%. De band 8-10 is nog steeds de slechtste van de reeks, precies zoals "
            "§1h hem heeft gekozen. NIETS VERZET."
        ),
        "DE_NIVEAUCORRECTIE_SCHUIFT_NAAR_NUL_EN_IS_NOG_NIET_TE_BEOORDELEN": (
            "§6g eist dat op de duels van ná 3 november de regel 'gemiddeld totaal' van "
            "`gridfit.py measure` naar nul zakt en de fout op P(Under 2.5) klein blijft. Stand "
            "vandaag op die 638 duels (gisteren 545): gemiddeld totaal voorspeld 3,092 tegen "
            "werkelijk 3,006, dus -0,086 per duel bij z = -1,16, en P(Under 2.5) voorspeld "
            "41,22% tegen werkelijk 42,16%, dus +0,95 pp bij z = +0,48. Vóór de correctie stond "
            "datzelfde gemiddelde op +0,100 (z = +1,93) en P(Under 2.5) op -2,35 pp; gisteren op "
            "-0,097 en +1,94 pp. DE FOUT KOMT DUS NAAR NUL TOE op P(Under 2.5) — van +1,94 naar "
            "+0,95 pp in één dag met 93 duels erbij — maar het teken is nog steeds omgeslagen en "
            "beide z-waarden liggen onder 1,2. Dat is te weinig om iets te beslissen, en §6g "
            "schrijft ook niets anders voor dan meten. De gepaarde toets op dezelfde populatie "
            "wijst nog steeds geen variant aan die de lat haalt: `scale = 1.032` bovenop het "
            "huidige grid geeft -0,00054 bij t = -0,41, en de drie `narrow`-varianten zijn alle "
            "drie negatief. NIETS VERZET."
        ),
        "VEERTIEN_COMPETITIES_EN_NUL_AFGEKAPT": (
            "Veertien van de zeventien competities uit `prompts/run-b.md` spelen in het venster "
            "[08:00 NL 29 nov, 08:00 NL 30 nov), met samen 51 duels. De drie stille zijn English "
            "League One, English League Two en MLS; dat is `GEEN WEDSTRIJD` en geen gat (§3 Stage "
            "2), en het is langs drie onafhankelijke wegen nagetrokken: `idcheck.py` 33 van 33 "
            "groen met afsluitcode 0, de twee daglijsten van `runwindow.py`, en BetExplorer per "
            "competitie (17 van 17 eens over het aantal duels, 51 tegen 51). De zondagcap van 55 "
            "kapt NIETS af: `afgekapt = 0`, laagste datarijkdom in de run 4,75 en hoogste 8,0. "
            "De tierverdeling is 28 FULL, 18 LIGHT en 5 NONE; die vijf NONE zijn alle vijf een "
            "promovendus of degradant zonder omrekenbare divisie (Hajduk Split – Rudeš en "
            "Coritiba – Flamengo en Mirassol – Athletico Paranaense omdat Kroatië en Brazilië "
            "geen gemeten divisiepaar hebben, Arezzo – Pisa en Magdeburg – Energie Cottbus omdat "
            "de degradant niet in de stand van de divisie erboven staat). 46 duels zijn werkelijk "
            "doorgerekend over 528 selecties in zes markten."
        ),
        "DE_VIER_KALENDERJAARCOMPETITIES_ZITTEN_AAN_HET_EIND_VAN_HUN_SEIZOEN": (
            "Eliteserien (28 van 30 speeldagen), Allsvenskan (29 van 30) en Série A (BRA) (37 van "
            "38) staan alle drie ruim over de helft, dus `model.league_level` kiest daar route "
            "`lopend` en haalt het niveau rechtstreeks uit het lopende seizoen in plaats van uit "
            "vorig seizoen × de gepoolde uplift (§3 Stage 5, 24 sep 2026). MLS speelt vandaag "
            "niet. `uplift_observations` laat daarom negen van de veertien competities uit de "
            "pool: vijf omdat ze geen xG hebben (Czech First League, Croatian HNL, Hungarian NB "
            "I, Romanian SuperLiga, Keuken Kampioen Divisie) en vier omdat hun seizoen over de "
            "helft is (Eliteserien, Allsvenskan, Austrian Bundesliga, Série A). De gepoolde "
            "factor komt daarmee op 1,0395 over 70 speeldagen in vijf competities. Dat weglaten "
            "is zelf de meting en staat hier daarom uitgeschreven in plaats van stil te blijven "
            "(§3 Stage 5)."
        ),
        "VIJF_COMPETITIES_DRAAIEN_OP_HET_GRATIS_MARKTGEMIDDELDE": (
            "Czech First League, Croatian HNL, Hungarian NB I, Romanian SuperLiga en Keuken "
            "Kampioen Divisie hebben geen sportkey bij The Odds API, dus hun 1X2 komt van het "
            "BetExplorer-marktgemiddelde en er is daar geen beste prijs, geen Asian Handicap, "
            "geen Draw No Bet, geen Double Chance en geen Over/Under. Die vijf zijn bovendien "
            "exact de vijf zonder xG bij Fotmob (coverage.json: has_xg=false), dus ze draaien op "
            "doelpunten als sterktemaat en komen op LIGHT uit met de lat van 16,0 pp "
            "(`prompts/run-b.md`). Elf van hun elf duels komen daardoor met één markt en drie "
            "selecties de analyse in, en geen van elf haalt de 16,0. Het hoogste wat ze geven is "
            "Oțelul Galați – UTA Arad op +10,18 pp. De edge valt daar systematisch TE LAAG uit "
            "omdat een marktgemiddelde strenger is dan een beste prijs (§1a), dus dit is "
            "conservatief en geen risico op te veel bets."
        ),
        "MARKTBALANS_OP_DE_INKOOP": (
            "§1a eist dat geen enkele run voor de hele runlijst maar één soort markt koopt, en "
            "dat is vandaag met de ruimste mogelijke marge gehaald: alle NEGEN inkoopbare "
            "competities kregen de volledige bulk (h2h + spreads + totals, 3 credits per "
            "competitie), dus negen van de negen hebben zowel een uitkomstmarkt (1X2, AH, DNB, "
            "DC) als een doelpuntenmarkt (O/U). Plafond `suggest_cap(18603, 2)` = 4645 credits, "
            "`split_budget(4645, 9)` = (9, 9), uitgegeven 27 aan de bulk en 23 aan BTTS voor "
            "23 van de 24 duels met een kandidaat-edge (Oțelul Galați – UTA Arad viel af: geen "
            "sportkey). Samen 50 van 4645, nog 18553 over. De verdeling van de gepubliceerde bets "
            "over de twee soorten is DRIE doelpuntenmarkten (Under 3.5, Under 3.5 en BTTS nee — "
            "BTTS hoort bij doelpunten, zie de inkooptabel van §1a) tegen ÉÉN uitkomstmarkt "
            "(Draw No Bet). Dat is scheef en het is geen quotum: §1 verbiedt bets forceren om een "
            "verdeling te halen, dus dit is de uitkomst van `selection_score` en niet van de "
            "portemonnee — de inkoop zelf was voor alle negen competities volledig."
        ),
    }
