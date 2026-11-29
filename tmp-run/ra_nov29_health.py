"""Run A, 29 nov 2026 — bronprobe voor source-health.json (§6b-3).

DRIEENVEERTIG duels in het inzetvenster over DERTIEN competities, tegen een ZONDAGcap van 55:
niets afgekapt.

GEEN ENKELE BRONSTORING AAN DE KANT VAN DEZE REPO. `store["errors"]` is over de hele run leeg
gebleven en de tweede-bronbevestiging van §1 is het over ALLE DERTIEN spelende competities eens:
43 tegen 43. De enige bron die niet levert is Understat — ELFDE rundag op rij.

WAT VANDAAG DE BEVINDING IS: de Over-kant van de doelpuntenselectie is voor het eerst ook
significant scheef (z = -2,13 over 90), naast de Under-kant die op z = +5,02 staat over 158.
"""

import json, datetime

now = datetime.datetime.now(datetime.timezone.utc).isoformat()
H = json.load(open("data/source-health.json"))
S = H["sources"]


def note(key, status, detail):
    prev = S.get(key, {})
    hist = prev.get("detail_history") or []
    if prev.get("detail") and prev.get("last_checked"):
        hist = (hist + [{"date": prev["last_checked"], "detail": prev["detail"]}])[-6:]
    S[key] = {**prev, "status": status, "last_checked": now[:10], "detail": detail,
              "detail_history": hist}
    print(f"{key:34} {status:14} {detail[:70]}")


note("fotmob", "ok",
     "29 nov (run A): daglijsten 29 en 30 nov opgehaald, en voor de afwikkeling die van 27, 28 en "
     "29 nov. Standen van DERTIEN competities over twee seizoenen, alle dertien met xG in BEIDE "
     "seizoenen. Wedstrijdcontext van ALLE DRIEENVEERTIG duels opgehaald ZONDER EEN ENKELE FOUT, "
     "voor de afkapping zoals Stage 4 eist. Marktvormfrequenties via marketform.match_block op "
     "alle 40 doorgerekende duels, 0 fouten; voorbeschouwingsblokken via preview.match_block op "
     "de vier gepubliceerde duels, 0 fouten, met onderlinge historie voor alle vier. DE "
     "STATUSCONTROLE VOOR DE AFWIKKELING IS HIER OOK LANGSGEGAAN EN DAT WAS DEZE WEEK GEEN "
     "FORMALITEIT: zes van de afgewikkelde regels zijn MLS-PLAYOFFDUELS, dus knock-out, en daar "
     "kan scoreStr de eindstand NA verlenging zijn (Sec. 6d). Per duel zijn de doelpuntminuten "
     "opgevraagd: alle zes stonden op FT en geen van de zestien doelpunten viel na de 90e "
     "minuut, dus er is niets herrekend. ENIGE KANSBRON VAN DEZE RUN, want Understat ligt voor de "
     "elfde rundag eruit; alle 43 duels halen hun tier op Fotmob alleen (33 FULL, 7 LIGHT, 3 op "
     "NONE door conversion_in_range).")

note("the_odds_api", "ok",
     "29 nov (run A): sleutel werkt, NIET afgewezen. 18674 credits over, 1326 verbruikt deze "
     "maand; 34 van de 34 sportkeys van de repo actief vandaag. Plafond suggest_cap(18674, 2) = "
     "4663, verdeling split_budget(4663, 13) = 13 spreads / 13 totals, en de bulk paste voor ALLE "
     "DERTIEN competities (3 credits elk: h2h + spreads + totals, 39 van 4663). Daarna 32 "
     "BTTS-aanroepen voor de 32 duels met een kandidaat-edge (de vereniging van beide schalen, "
     "Sec. 1a stap 2), 32 credits. TOTAAL 71 VAN 4663, nog 18603 over. MARKTBALANS SLAAGT "
     "MAXIMAAL: dertien van de dertien competities met zowel een doelpunten- als een "
     "uitkomstmarkt, dus alle zes de markten dongen in elke competitie mee. Dat is vandaag het "
     "punt, want er kwamen VIER doelpuntenregels en NUL uitkomstregels uit - die scheefheid komt "
     "dus niet uit de portemonnee (Sec. 1a, 29 aug 2026). Geen enkele competitie waar "
     "BetExplorer de enige 1X2-bron was. Drie actieve sportkeys die de repo niet kent, "
     "onveranderd: Coupe de France, 3. Liga, UEFA Nations League.")

note("betexplorer", "ok",
     "29 nov (run A): fixturespagina's van alle dertien spelende competities gelezen, 0 fouten, "
     "gratis. Gebruikt voor het marktGEMIDDELDE (Sec. 1a: gemiddelde om te meten, beste prijs om "
     "te spelen) en daarmee voor het kalibratieblok van Sec. 6e en voor poort 8. TWEEDE-BRON"
     "BEVESTIGING VAN Sec. 1: het aantal duels van vandaag per competitie is naast de "
     "Fotmob-daglijst gelegd en is DERTIEN VAN DE DERTIEN GELIJK - 6/4/4/3/3/1/5/2/4/3/1/4/3.")

note("understat", "geen_json_elfde_rundag", 
     "29 nov (run A): ELFDE rundag op rij geen JSON. getLeagueData/EPL/2026 geeft 26719 bytes "
     "HTML in plaats van de verwachte JSON-payload; UnderstatError. Alle vijf de competities die "
     "Understat dekt speelden vandaag (Premier League 6, Serie A 4, La Liga 4, Bundesliga 3, "
     "Ligue 1 3 = TWINTIG duels), dus het kost opnieuw de redundantie die Sec. 4 op 31 aug 2026 "
     "als hoofdreden noemde: voor die twintig duels komt de kansinput nu uit Fotmob alleen, en "
     "Fotmob-xG en Fotmob-splits zijn twee doorsnedes van dezelfde meting. GEEN ENKEL duel is "
     "hierdoor op een lager tier uitgekomen - Fotmob heeft in alle dertien competities xG in "
     "beide seizoenen. Dit is geen actiepunt voor de gebruiker; het is een bron van derden die "
     "eruit ligt.")

note("goalbias_selectie", "beide_kanten_nu_significant_scheef",
     "29 nov (run A) - DE BEVINDING VAN VANDAAG. margins.py goalbias: ALLE DOORGEREKENDE DUELS "
     "+0,018 doelpunt per duel over 2614 bij z = +0,53 (het MODEL staat goed). UNDER GESPEELD "
     "+0,665 over 158 bij z = +5,02. OVER GESPEELD -0,414 over 90 bij z = -2,13 - EN DAT IS "
     "VANDAAG VOOR HET EERST OVER DE TWEE STANDAARDFOUTEN (28 nov: -0,368 over 87 bij z = "
     "-1,87). Daarmee zijn het twee fouten in plaats van een: welke kant van de doelpuntenas de "
     "routine ook kiest, ze kiest juist de duels waar haar eigen lambda de verkeerde kant op "
     "staat. NOOIT OPTELLEN (Sec. 6g): de bovenste regel meet het model, de twee eronder de "
     "selectie. Het beeld van 11 okt - een GERICHTE fout op een kant met een vormfout eronder - "
     "houdt geen stand: de vormfout is op 28 okt gemeten en afgewezen, en een vormfout zou beide "
     "kanten DEZELFDE kant op duwen en niet tegengesteld. De vormtabel is klein: 1,3 pp te veel "
     "massa op twee doelpunten en 1,2 pp te weinig op vijf, wat P(Under 2.5) 1,4 pp te hoog zet "
     "over de hele populatie - een orde kleiner dan 0,665 doelpunt. EXTRA GEWICHT VANDAAG: alle "
     "vier de gepubliceerde regels staan op deze as (drie Over, een Under), de scheefste "
     "verdeling van deze reeks, en niet door de inkoop. ER WORDT NIETS VERZET: poort 9 blijft "
     "zoals hij staat en een run verzet een parameter nooit op eigen initiatief. De vraag over "
     "een rem op de Over-kant hoort voorgelegd bij ~150 gevallen, naar verwachting rond de "
     "jaarwisseling.")

note("niveaucorrectie_meting", "houdt_stand_op_1811_duels",
     "29 nov (run A): gridfit.py measure op de homogene populatie (1811 duels met lambdas van na "
     "20 sep, dus shrink = 1.00). Diagnose: gemiddeld totaal voorspeld 3,035 tegen werkelijk "
     "3,069, dus +0,034 bij z = +0,80, en P(Under 2.5) 1,21 pp te hoog. DE CORRECTIE VAN 2 "
     "NOVEMBER HOUDT DUS STAND - het verwachte totaal staat binnen een twintigste doelpunt van "
     "de werkelijkheid, waar de meting die de verhoging rechtvaardigde op +0,100 TE WEINIG stond. "
     "Geen enkele kandidaat verbetert het grid: rho = -0,025 staat op alle vier de helften "
     "positief (+1,83 gepaard) maar DRAAIT VAN TEKEN op de onafhankelijke 803 duels van voor de "
     "shrink-overstap (t = -0,62), scale = 1.032 nog een stap verder doet hetzelfde (-0,41 "
     "gepaard, t = -1,09 buiten de steekproef), en narrow b is op elke partitie slechter. Zelfde "
     "uitkomst als 28 oktober, nu op 1811 in plaats van 1718 duels. Dit is ook het antwoord op "
     "de trigger die Sec. 1h voor poort 9 beschrijft: gridfit zegt niets anders, dus poort 9 "
     "blijft staan.")

note("margekalibratie", "favoriet_wint_met_twee_of_meer_op_min_vier_drie_pp",
     "29 nov (run A): margins.py stats --since 2026-09-20 over 508 duels met een duidelijke "
     "favoriet (lambda-ratio >= 1.8). De cel om in de gaten te houden is 'favoriet wint met 2 of "
     "meer': voorspeld 43,6% tegen werkelijk 39,4%, dus -4,3 pp, waar de volle reeks (690 duels) "
     "op -1,8 pp staat. Teken onveranderd. Het wijst de kant op dat het scoregrid een duel met "
     "een favoriet MINDER scheef laat aflopen dan het werkelijk doet, en dat is de richting die "
     "een handicap op de underdog te aantrekkelijk maakt. Bij 508 duels geen besluit; laat "
     "meegroeien. Op de hele populatie staat het totaal aantal doelpunten netjes (0 of 1: -0,1 "
     "pp, 4 of meer: +0,9 pp), dus dit is een vorm- en geen niveaukwestie.")

note("poort_5_tweede_methode", "vangt_achtenzeventig_procent_weg",
     "29 nov (run A): 476 van de 614 doorgerekende selecties (78%) sneuvelden op poort 5, "
     "opnieuw de grootste zeef, en per duel gemeten was het bij 14 van de 43 duels de poort die "
     "de STERKSTE selectie wegnam. Dat is geen storing: over 356 afgewikkelde kandidaten staat "
     "de reeks op -2,6%, dus de poort bespaart geld. De twee extreemste gevallen van vandaag "
     "laten zien waarom hij bestaat: FC Kobenhavn - FC Midtjylland (splitsmethode +41,9 pp, "
     "xG-methode -4,6 pp over dezelfde selectie) en Feyenoord - Ajax (+20,9 tegen -2,4). Dat "
     "zijn twee schatters die het oneens zijn over wie er wint, niet twee nuances.")

note("poort_7_context", "hield_drie_duels_tegen_en_de_reeks_raakt_zijn_meetgrens",
     "29 nov (run A): poort 7 kostte DRIE duels, alle drie met een gemeten reden - Sunderland - "
     "Tottenham (rust: 3 dagen tegen 8), Roma - Monza (Monza mist 17% van de selectiewaarde "
     "tegen 5%) en Auxerre - Marseille (Auxerre 22% tegen 4%). ROMA - MONZA IS HET GEVAL OM TE "
     "ONTHOUDEN: die selectie (Monza +2 bij 2,02) haalde met +19,65 pp de LIGHT-lat van 16,0 "
     "RUIM, en is de enige selectie van vandaag die op de drempel door zou zijn gegaan en op een "
     "andere poort sneuvelde - een handicap op de underdog in een duel waar die underdog een "
     "zesde van zijn selectie mist, precies waarvoor de poort in aug 2026 is gebouwd. DE REEKS "
     "RAAKT VOOR HET EERST ZIJN EIGEN MEETGRENS: ctxlog.py stats staat op 2740 afgewikkelde "
     "wedstrijden, waarbij een effect vanaf ~11 pp per eenheid aantoonbaar is, en de gemeten "
     "helling van het MODEL staat op -11,0 pp bij t = -1,89. Teken is het verwachte. MAAR: niet "
     "significant, en de MARKT doet vrijwel hetzelfde (-8,7 pp bij t = -1,53), dus het is niet "
     "iets dat de routine ziet en de bookmaker mist. POORT 7 BLIJFT EEN REM EN GEEN BIJSTELLING "
     "(Sec. 1c).")

note("poort_9_doelpunten_onder", "hield_twee_selecties_tegen_reeks_op_vierenvijftig_en_hard_negatief",
     "29 nov (run A): poort 9 hield TWEE selecties tegen - Unders op FULL in de band tussen 8,0 "
     "en 10,0 pp, precies de band waarvoor hij in oktober is gemaakt. De reeks "
     "doelpunten_onder staat op 54 AFGEWIKKELDE GEVALLEN MET -30,7%: ruim over de ~30 die Sec. "
     "6d eist en hard negatief, dus de poort houdt verliezers tegen en doet zijn werk. DAT IS "
     "RELEVANT NAAST DE BEVINDING VAN VANDAAG: de rem op de Under-kant werkt aantoonbaar, en de "
     "kant die nu OOK meetbaar scheef blijkt staan (Over, z = -2,13) is juist de kant ZONDER "
     "rem. De enige gepubliceerde Under van vandaag (Como - Juventus, Under 2.5 bij 2,07) haalde "
     "de verzwaarde lat van 10,0 met +6,48 pp marge.")

note("herijking_fitted_through", "op_de_vorige_rundag_maar_de_volgorde_ging_eerst_fout",
     "29 nov (run A): recalibrate.load_fit() staat op a=1,028, b=0,018 over 9207 afgerekende "
     "gevallen met fitted_through = 2026-11-28, dus op de vorige rundag zoals Sec. 6b-5c eist. "
     "MAAR DE VOLGORDE IS DEZE RUN EERST FOUT GEGAAN EN DAT HOORT HIER TE STAAN: calibration.py "
     "settle is pas NA de eerste analysepas gedraaid, zodat die pas nog op fitted_through = "
     "2026-11-27 rekende (a=1,037, b=0,024). Na het afwikkelen van 285 waarnemingen (9606 van "
     "9654 compleet) is de analyse VOLLEDIG OPNIEUW gedraaid op de bijgewerkte fit; de "
     "gepubliceerde cijfers komen uit die tweede pas. Het verschil was klein - de nieuwe fit "
     "tilt een kans 0,04 tot 0,27 pp MINDER op dan de oude - en raakte geen enkele "
     "poortuitkomst: dezelfde vijf gekwalificeerde selecties, edges 0,2 tot 0,3 pp lager. GEEN "
     "VRIJBRIEF: Arsenal - Manchester City stond op +7,64 pp tegen een lat van 8,0 en Lyon - "
     "Monaco op ruw +7,80 tegen herijkt +8,21, dus twee tienden kan op zo'n dag wel een regel "
     "kosten. Dit is exact de stille faalvorm die Sec. 6b-5c beschrijft (elf dagen onopgemerkt "
     "in september): niets klaagt, want load_fit() levert gewoon een geldige fit op de laatste "
     "stand die hij heeft. OPENSTAAND: een controle die voor de analyse weigert als "
     "fitted_through ouder is dan de vorige rundag.")

note("lijstlengte_reeks", "vierendertig_gevallen_en_vandaag_BINDT_de_lengte",
     "29 nov (run A): VIJF selecties haalden alle negen de poorten, hun eigen drempel EN hun "
     "ruwe schaal (bet_beide 5 van 5), en er passen VIER regels in de zondaglijst "
     "(ranking.max_shortlist = 4 op zondag sinds 19 nov 2026 - de zondag splitst sinds die datum "
     "van de zaterdag, dus vier en geen vijf). DE LIJSTLENGTE BINDT DUS, voor het eerst sinds de "
     "wijziging. Fulham - AFC Bournemouth (Over 2.5 bij 1,8526, +9,34 pp, score 5,914) komt als "
     "RANG 5 binnen en is vastgelegd als gekwalificeerd_niet_gepubliceerd plus een near_miss met "
     "failed_gate = 'lijstlengte' (Sec. 5b, 26 sep 2026). Geen enkele poort hield hem tegen, dus "
     "hij staat BOVENAAN de dekkingsrapportage, groen gemarkeerd (Sec. 5, 18 nov 2026), en "
     "poort8_vervallen.gepubliceerd is voor hem op False gezet. De laagste gepubliceerde "
     "selection_score is 7,401, dus het scheelde 1,49 punt. DE REEKS STAAT OP 35 RIJEN, 34 "
     "AFGEWIKKELD, +4,60u = +13,5%. De gebruiker kijkt opnieuw bij 100 afgewikkelde gevallen en "
     "NIET EERDER; een run verandert MAX_SHORTLIST nooit op eigen initiatief.")

note("divisiekaart_promovendi", "tien_omrekeningen_drie_geweigerd_nul_gepoold",
     "29 nov (run A): TIEN duels met een ploeg die niet in de stand van 2025/2026 staat, geen "
     "enkel duel met een aan BEIDE kanten. ZEVEN rekenen door op LIGHT (een omgerekende ploeg "
     "wordt nooit FULL) en DRIE komen op NONE uit omdat conversion_in_range de omrekening "
     "weigert: Crystal Palace - Hull City, Fenerbahce - Erzurumspor FK en Randers FC - AC "
     "Horsens. Dat is de Coventry-val die doet waarvoor hij bestaat - buiten het gemeten "
     "invoerbereik is de factor een extrapolatie en geen meting - en het is dus GEEN bronstoring "
     "en geen GEEN WEDSTRIJD. NUL van de tien liep langs POOLED_GAP. Geen van de zeven "
     "doorgerekende duels haalde de lijst; de hoogste edge was Roma - Monza met +19,65 pp, die "
     "de LIGHT-lat ruim haalde en op poort 7 sneuvelde (zie poort_7_context), daarna Swansea - "
     "Cardiff +11,29 en Legia - Wieczysta +10,61, beide onder de 16,0.")

note("pinnacle_vergelijking", "alle_vier_de_regels_oneens_en_drie_boven_negen_pp",
     "29 nov (run A): Sec. 3 Stage 5 stap 2. Geschreven voorspellingen onveranderd niet te halen "
     "(Forebet 403, Pinnacle-artikelen 404, Matchbook-blog 530, Betfair-blog 403), dus de "
     "de-vigde Pinnacle-prijs apart is het beste publieke expertoordeel. OP DE DOELPUNTENKANT, "
     "eigen P(Under) tegen Pinnacle: Como - Juventus (de enige Under) 66,8% tegen 48,6% = +18,24 "
     "pp BOVEN Pinnacle, de grootste afwijking van de dag en op precies de kant waar goalbias z "
     "= +5,02 meet. De drie Overs liggen alle drie de andere kant op: Toulouse - Rennes -14,66 "
     "pp, Gil Vicente - Estoril -12,03, Real Sociedad - Sevilla -6,40 (en de niet-gepubliceerde "
     "Fulham -9,30). DE RICHTING VAN HET VERSCHIL VOLGT BIJ ALLE VIJF DE GESPEELDE KANT, dus "
     "dezelfde vorm als het selectie-effect van goalbias, nu gemeten tegen het scherpste "
     "publieke oordeel in plaats van tegen uitslagen. Geen onafhankelijk bewijs - een "
     "bookmakerprijs is geen uitkomst - maar twee invalshoeken die hetzelfde aanwijzen. Over "
     "alle 38 (duel, lijn)-paren: gemiddeld -1,38 pp op de Under-kant, 14 van 38 boven Pinnacle. "
     "Op de uitkomstkant over 38 duels: gemiddelde absolute afstand 4,73 pp bij een gemiddelde "
     "Pinnacle-marge van 3,55%. HARDE GRENS (Sec. 2/4): dit getal zit niet in my_prob en niet in "
     "prob_sources.")

note("cups_grens", "zes_bekers_buiten_de_runlijst_en_geen_van_zes_speelt",
     "29 nov (run A): cups.filter_runlist met de rundag houdt FA Cup, League Cup, Coppa Italia, "
     "KNVB Beker, DFB Pokal en Copa del Rey van de runlijst (besluit van de gebruiker van 18 en "
     "19 nov 2026, grens 1 juli t/m 31 december). Ze krijgen BUITEN DE RUNLIJST in de "
     "dekkingstabel en NIET GEEN WEDSTRIJD - run-a.md punt 3 eist dat onderscheid uitdrukkelijk. "
     "Vandaag valt het samen: nul duels voor alle zes in beide daglijsten, dus het besluit kost "
     "deze run niets. Eerstvolgende keer dat ze meedoen: 1 januari 2027.")

S["last_run_run_a"] = {
    "date": "2026-11-29", "run": "A", "bets": 4, "matches": 43,
    "sources_deze_run": {
        "fotmob": "ok - 43/43 contexten, 26 standen, alle daglijsten, 0 fouten",
        "the_odds_api": "ok - 71 van 4663 credits, 13/13 bulk, 32 BTTS",
        "betexplorer": "ok - 13/13 fixturespagina's, tweede-bronbevestiging 43 tegen 43",
        "understat": "eruit, elfde rundag - geen JSON (26719 bytes HTML)",
        "pinnacle_via_odds_api": "ok - 38 duels 1X2, 38 (duel, lijn)-paren op de totalen",
    },
    "samenvatting":
        "43 duels in DERTIEN van de zestien competities: Premier League 6, Eredivisie 5, Serie A "
        "4, La Liga 4, Belgian Pro League 4, Danish Superliga 4, Bundesliga 3, Ligue 1 3, Super "
        "Lig 3, Ekstraklasa 3, Primeira Liga 2, Championship 1, Scottish Premiership 1. Drie op "
        "GEEN WEDSTRIJD (de Europese toernooien, terug op 8 en 10 dec) en de zes bekers op "
        "BUITEN DE RUNLIJST, geen van zes speelt werkelijk. ZONDAGcap 55, NIETS AFGEKAPT; "
        "datarijkdom 5,0 tot 8,0. Alle 43 duels stonden op de daglijst van de rundag zelf en "
        "alle 43 zijn playable. DRIE duels op NONE, alle drie doordat conversion_in_range een "
        "promovendi-omrekening weigert (Hull City, Erzurumspor FK, AC Horsens); tien "
        "omrekeningen in totaal, nul gepoold. 614 selecties doorgerekend, 11 met alle poorten "
        "open over zes duels; poort 5 ving er 476 weg (78%), poort 8 zesentwintig, poort 7 drie "
        "hele duels en poort 9 twee selecties. MAX_SHORTLIST is 4 op ZONDAG; VIJF selecties "
        "haalden alles en er passen vier, dus DE LIJSTLENGTE BINDT en Fulham - AFC Bournemouth "
        "valt als rang 5 buiten de lijst. ALLE VIER de regels hebben bet_beide = True. ALLE VIER "
        "DE REGELS ZIJN EEN DOELPUNTENMARKT (drie Over, een Under) en NUL een uitkomstmarkt, "
        "terwijl alle zes de markten in alle dertien competities meedongen - zie "
        "goalbias_selectie, de bevinding van vandaag: de Over-kant is nu ook significant scheef.",
}
hist = H.get("last_run_run_a_history") or []
H["last_run_run_a_history"] = (hist + [{"date": "2026-11-29", "bets": 4, "matches": 43,
                                        "note": "43 duels in 13 competities, vier bets en alle "
                                                "vier een doelpuntenmarkt; de Over-kant van de "
                                                "selectie is vandaag ook significant scheef "
                                                "geworden en de lijstlengte bond voor het eerst"}])[-8:]
H["updated"] = now
json.dump(H, open("data/source-health.json", "w"), ensure_ascii=False, indent=1)
print("\ndata/source-health.json bijgewerkt;", len(S), "bronnen.")
