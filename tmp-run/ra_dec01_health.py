"""Run A, 1 dec 2026 — bronprobe voor source-health.json (§6b-3).

EEN duel in het inzetvenster, in EEN van de zestien competities, tegen een DINSDAGcap van 40:
niets afgekapt. Dit is de kleinste Run A-lijst van de hele reeks — de midweekse speelronde van
de Premier League, La Liga en de Scottish Premiership trapt op 2 december af en hoort dus bij
de run van morgen.

GEEN ENKELE BRONSTORING AAN DE KANT VAN DEZE REPO. `store["errors"]` is over de hele run leeg
gebleven en de tweede-bronbevestiging van §1 is het eens: 1 tegen 1. De enige bron die niet
levert is Understat — DERTIENDE rundag op rij.

WAT VANDAAG DE BEVINDING IS: het enige duel van de dag is een duel tussen TWEE PROMOVENDI, dus
beide ploegen zijn omgerekend en het duel kan nooit FULL worden. Daarmee lag de lat op 16,0 pp,
en de sterkste kandidaat stond op +11,00 pp — maar hij is niet op de lat gesneuveld: poort 7
hield hem tegen omdat Coventry City 33% van zijn selectiewaarde mist tegen 0% bij Ipswich Town.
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
     "1 dec (run A): daglijsten 1 en 2 dec opgehaald, en voor de afwikkeling die van 29 en 30 nov "
     "plus 1 dec (585 duels geindexeerd). Stand van de Premier League over twee seizoenen, beide "
     "met xG, plus de stand van de Championship 2025/2026 voor de omrekening van BEIDE ploegen. "
     "Wedstrijdcontext van het enige duel opgehaald ZONDER FOUT, voor de afkapping zoals Stage 4 "
     "eist. Marktvormfrequenties via marketform.match_block op het doorgerekende duel, 0 fouten. "
     "Geen voorbeschouwingsblokken: nul bets, dus niets voor te beschouwen. ENIGE KANSBRON VAN "
     "DEZE RUN, want Understat ligt voor de dertiende rundag eruit - en vandaag is dat juist de "
     "competitie die Understat dekt (EPL), dus het kost de redundantie op het enige duel van de "
     "dag. HET TIER IS ER NIET DOOR GERAAKT: het duel is LIGHT omdat BEIDE ploegen zijn "
     "omgerekend (Sec. 4, 'een omgerekende ploeg is nooit FULL'), niet omdat er xG ontbrak.")

note("the_odds_api", "ok",
     "1 dec (run A): sleutel werkt, NIET afgewezen. CREDITBUDGET IS OP 1 DECEMBER TERUGGEZET: "
     "20000 over, 0 verbruikt deze maand, 32 van de 34 sportkeys van de repo actief vandaag. TWEE "
     "UITZONDERINGEN: soccer_belgium_first_div (Belgian Pro League, tweede dag op rij niet actief) "
     "en soccer_italy_coppa_italia (Coppa Italia) kwamen als NIET ACTIEF terug. Geen van beide "
     "competities heeft vandaag een duel op de runlijst - de Coppa Italia valt tot 1 januari "
     "sowieso buiten de lijst - dus het kost deze run niets; het staat hier als boekhouding, want "
     "een sportkey die stil wegvalt op een dag dat de competitie wel speelt is het soort storing "
     "waar Sec. 3 voor waarschuwt. Plafond suggest_cap(20000, 31) = 322, verdeling "
     "split_budget(322, 1) = 1 spreads / 1 totals, en de bulk paste (3 credits: h2h + spreads + "
     "totals, 3 van 322). Daarna 1 BTTS-aanroep voor het enige duel met een kandidaat-edge (de "
     "vereniging van beide schalen, Sec. 1a stap 2), 1 credit. TOTAAL 4 VAN 322, nog 19996 over. "
     "MARKTBALANS SLAAGT, MAAR ZO KRAP ALS HIJ KAN: een van de een competities heeft zowel een "
     "doelpunten- als een uitkomstmarkt. Dat getal is niet te verbeteren op een dag met een "
     "competitie, en Sec. 1a eist dat de ruimte erbij wordt gemeld: een op een is formeel "
     "geslaagd en inhoudelijk de kleinst mogelijke marge. ALLE ZES MARKTEN WAREN TE KOOP in dat "
     "ene duel: 1X2, AH (5 lijnen), DNB (0.0-lijn), DC (+0.5-lijn), OU (6 lijnen) en BTTS. Geen "
     "competitie waar BetExplorer de enige 1X2-bron was. Drie actieve sportkeys die de repo niet "
     "in zijn actieve lijst heeft: 3. Liga (GER), Copa del Rey (ESP - bekend id 138, valt tot 1 "
     "januari buiten de runlijst) en de UEFA Nations League (Run C).")

note("betexplorer", "ok",
     "1 dec (run A): fixturespagina van de Premier League gelezen (30 rijen), 0 fouten, gratis. "
     "Gebruikt voor het marktGEMIDDELDE (Sec. 1a: gemiddelde om te meten, beste prijs om te "
     "spelen) en daarmee voor het kalibratieblok van Sec. 6e en voor poort 8. TWEEDE-BRON"
     "BEVESTIGING VAN Sec. 1: BetExplorer markeert precies EEN duel als vandaag, en dat is "
     "hetzelfde duel dat de Fotmob-daglijst in het inzetvenster zet - EEN TEGEN EEN. Het "
     "marktgemiddelde over 4 boeken is 2,31 / 3,49 / 2,93; de beste prijs bij The Odds API staat "
     "op 2,48 / 3,65 / 3,05 (alle drie Betfair, dus na 2% commissie 2,4504 / 3,597 / 3,009), "
     "oftewel 3,95% beter dan het gemiddelde - de winst die Sec. 1a van 5 sep 2026 beschrijft, "
     "vandaag iets onder de daar gemeten +7,78%.")

note("understat", "geen_json_dertiende_rundag",
     "1 dec (run A): DERTIENDE rundag op rij geen JSON. getLeagueData/EPL/2026 geeft 26719 bytes "
     "HTML in plaats van de verwachte JSON-payload; UnderstatError, byte-identiek aan gisteren. "
     "VANDAAG KOST DAT MEER DAN GISTEREN, want de enige competitie die speelt (Premier League) is "
     "een van de vijf die Understat dekt: de tweede, onafhankelijke xG-bron van Sec. 4 ontbreekt "
     "dus bij 1 van de 1 doorgerekende duels. GEEN ENKEL duel is hierdoor op een lager tier "
     "uitgekomen - Fotmob heeft xG in beide Premier League-seizoenen, en het LIGHT-tier van "
     "vandaag komt van de promovendi-omrekening en niet van een ontbrekende kansbron. Dit is geen "
     "actiepunt voor de gebruiker; het is een bron van derden die eruit ligt.")

note("goalbias_selectie", "under_kant_onveranderd_hard_over_kant_onder_de_grens",
     "1 dec (run A): margins.py goalbias over 2712 doorgerekende duels. ALLE DOORGEREKENDE DUELS "
     "+0,008 doelpunt per duel bij z = +0,24 (het MODEL staat goed). UNDER GESPEELD +0,661 over "
     "161 bij z = +5,04 - onveranderd, want er is vandaag geen Under afgewikkeld. OVER GESPEELD "
     "-0,342 over 94 bij z = -1,80, dus onder de twee standaardfouten; de ene afgewikkelde Over "
     "van vandaag (Casa Pia AC - Braga, Over 2.5, 1-1) verloor met 2 doelpunten tegen 2,93 "
     "verwacht en duwt die regel dus iets verder van nul af dan gisteren (-0,336 over 93 bij z = "
     "-1,76). DAT IS GEEN KERING EN GEEN BEVINDING: een z die tussen -1,76 en -1,80 beweegt op een "
     "reeks van 94 is precies de ruis waar Sec. 6d voor waarschuwt, en de bevinding van 29 "
     "november ('de Over-kant staat nu OOK significant scheef') houdt daarmee voor de tweede dag "
     "op rij geen stand. NOOIT OPTELLEN (Sec. 6g): de bovenste regel meet het model, de twee "
     "eronder de selectie. ER WORDT NIETS VERZET.")

note("niveaucorrectie_meting", "de_gemeten_fout_loopt_verder_van_nul_af_in_de_ANDERE_richting",
     "1 dec (run A): gridfit.py measure op 1909 duels met lambdas van na 20 sep (shrink = 1.00). "
     "Geen enkele kandidaat haalt de lat: rho = -0,025 staat op alle vier de helften positief "
     "(+0,00082 gepaard, t = +1,91, beter in 18,1%) maar DRAAIT VAN TEKEN op de onafhankelijke 803 "
     "duels van voor de shrink-overstap (-0,00042, t = -0,62); scale = 1.032 doet hetzelfde "
     "(-0,00201, t = -1,09) en narrow b is op elke partitie slechter. Zelfde uitkomst als 28 "
     "oktober, 29 en 30 november. DE SPLITSING VAN Sec. 6g PUNT 4, OP DE 736 DUELS DIE DE "
     "CORRECTIE AL IN ZICH DRAGEN (vanaf 3 nov; gisteren 724): gemiddeld totaal voorspeld 3,093 "
     "tegen werkelijk 2,984, dus -0,109 bij z = -1,59, en P(Under 2.5) +1,62 pp bij z = +0,89. OP "
     "DE 1173 DUELS VAN 20 SEP T/M 2 NOV, ZONDER DE CORRECTIE: +0,099 bij z = +1,92 en -2,38 pp. "
     "HET TEKEN IS DUS AAN BEIDE KANTEN OMGESLAGEN EN DE FOUT LOOPT VERDER VAN NUL AF: -0,097 "
     "gisteren, -0,109 vandaag, en op P(Under 2.5) van +1,39 naar +1,62 pp. Sec. 6g schrijft voor "
     "dat de regel 'gemiddeld totaal' op die duels naar NUL hoort te zakken, en hij beweegt er nu "
     "drie dagen op rij van af - alleen aan de andere kant dan voor 3 november. BEIDE z-WAARDEN "
     "LIGGEN ONDER 2, dus dit is een reeks om te volgen en geen besluitpunt; de gepaarde toets op "
     "alleen die 736 duels geeft scale = 1.032 bovenop het huidige grid -0,00498 bij t = -2,36, "
     "wat zegt dat een TWEEDE correctie slechter zou zijn en niet dat de eerste eruit moet. EEN "
     "RUN VERZET DEZE KNOP NIET OP EIGEN INITIATIEF (Sec. 6g).")

note("margekalibratie", "geen_enkele_cel_boven_twee_standaardfouten_op_de_volle_reeks",
     "1 dec (run A): margins.py stats over 2712 duels (83 rundagen, 25 aug t/m 30 nov), waarvan "
     "723 met een duidelijke favoriet (lambda-ratio >= 1.8). GEEN ENKELE CEL DRAAGT VANDAAG EEN "
     "MARKERING op de volle reeks. Het totaal aantal doelpunten staat er netjes bij (0 of 1: +0,1 "
     "pp, 4 of meer: +0,7 pp, 6 of meer: -0,9 pp), het gelijkspel op -1,4 pp en 'favoriet wint met "
     "2 of meer' op -1,2 pp. De cel die het verst afstaat is 'favoriet wint met 4 of meer' (+2,1 "
     "pp, voorspeld 11,6% tegen werkelijk 13,7%) - dezelfde richting als de oorspronkelijke "
     "bevinding van 19 sep 2026, maar een vijfde van de +9,0 pp die er toen op 'wint met 2 of "
     "meer' stond. Teken onveranderd, omvang klein. Bij deze aantallen geen besluit.")

note("poort_7_context", "hield_het_ENIGE_duel_van_de_dag_tegen_en_de_reeks_staat_op_t_min_3",
     "1 dec (run A): POORT 7 IS VANDAAG DE HELE RUN. Van de 19 doorgerekende selecties op "
     "COVENTRY CITY - IPSWICH TOWN staan er vijf op de Coventry-kant (1X2, AH -0.25, AH -0.5, AH "
     "-1 en Draw No Bet), alle vijf met de hoogste scores van het duel, en alle vijf zijn door "
     "poort 7 tegengehouden: Coventry City mist 33% van zijn selectiewaarde (zes uitvallers) tegen 0% bij Ipswich "
     "Town - Caleb Yirenkyi (injury, Doubtful), Aurele Amenda (injury, terug begin januari 2027) "
     "en Luke Woolfenden (injury, terug begin december 2026). Drieendertig procentpunt is ruim "
     "drie keer de drempel van 10 pp uit Sec. 1c. DE REEKS STAAT OP 172 KANDIDATEN, 168 "
     "AFGEWIKKELD, -25,6% (t = -2,97 op de netto-eenheden): naast de FULL-Under-reeks de enige "
     "poortreeks in dit logboek die |t| = 2 haalt, en de hardst negatieve van allemaal. De poort "
     "doet dus aantoonbaar zijn werk, en vandaag is dat het verschil tussen nul bets en een "
     "gepubliceerde bet op een ploeg die een derde van zijn selectiewaarde mist.")

note("herijking_fitted_through", "op_de_vorige_rundag_en_de_volgorde_is_opnieuw_GOED_gegaan",
     "1 dec (run A): recalibrate.load_fit() staat op a=1,030, b=0,019 over 9507 afgerekende "
     "gevallen met fitted_through = 2026-11-30, dus op de vorige rundag zoals Sec. 6b-5c eist. DE "
     "VOLGORDE IS OPNIEUW GOED GEGAAN: calibration.py settle is gedraaid VOORDAT er een enkele "
     "wedstrijd is doorgerekend (36 waarnemingen afgewikkeld, 9906 van 9948 compleet), zodat "
     "load_fit() op de stand van gisteren rekende. Tweede dag op rij voorkomen in plaats van "
     "gerepareerd. OPENSTAAND BLIJFT het punt van 29 november: er is nog geen controle die VOOR de "
     "analyse weigert als fitted_through ouder is dan de vorige rundag - de juiste volgorde is nog "
     "steeds een gewoonte en geen poort.")

note("lijstlengte_reeks", "vijfendertig_gevallen_en_de_lengte_bindt_vandaag_NIET",
     "1 dec (run A): NUL selecties haalden alle negen de poorten, dus er is geen rangorde om af te "
     "kappen en de lijstlengte bindt vandaag niet. Geen gekwalificeerd_niet_gepubliceerd-blok en "
     "geen lijstlengte-rij. De reeks staat onveranderd op 36 rijen, 35 afgewikkeld, +5,45u = "
     "+15,6% (t = +0,73). De gebruiker kijkt opnieuw bij 100 afgewikkelde gevallen en NIET EERDER; "
     "een run verandert MAX_SHORTLIST nooit op eigen initiatief.")

note("divisiekaart_promovendi", "TWEE_promovendi_in_EEN_duel_en_beide_omrekeningen_lukten",
     "1 dec (run A): het enige duel van de dag is COVENTRY CITY - IPSWICH TOWN, en BEIDE ploegen "
     "staan buiten de Premier League-stand van 2025/2026 - ze zijn samen gepromoveerd uit de "
     "Championship. Beide omrekeningen lukten langs het football-data-paar E0/E1 (x0,541 aanval / "
     "x1,783 verdediging, n=33): Coventry relatieve aanval 1,619 en verdediging 0,751 over 46 "
     "duels, omgerekend naar 0,876 / 1,339; Ipswich 1,335 / 0,784, omgerekend naar 0,722 / 1,399. "
     "BEIDE VALLEN BINNEN HET GEMETEN BEREIK (aanval 0,933-1,837, verdediging 0,284-1,022), dus "
     "conversion_in_range liet ze allebei door en er is geen NONE. DE COVENTRY-VAL VAN Sec. 4 IS "
     "DUS NIET AFGEGAAN, en dat is het vermelden waard omdat Coventry City de ploeg is waaraan die "
     "poort zijn naam heeft. GEVOLG VOOR DE LAT: een omgerekende ploeg is nooit FULL (Sec. 4), dus "
     "het duel is LIGHT en de lat lag op 16,0 pp in plaats van 8,0. De sterkste kandidaat stond op "
     "+11,00 pp en had die lat dus niet gehaald - maar hij is er niet op gesneuveld, want poort 7 "
     "staat ervoor.")

note("pinnacle_vergelijking", "eens_op_de_doelpunten_oneens_op_de_thuiszege",
     "1 dec (run A): Sec. 3 Stage 5 stap 2. Geschreven voorspellingen onveranderd niet te halen "
     "(Forebet 403, Pinnacle-artikelen 404, Matchbook-blog 530, Betfair-blog 403), dus de de-vigde "
     "Pinnacle-prijs apart is wat die stap oplevert. Pinnacle-1X2 voor het enige duel, marge 3,1%: "
     "Pinnacle 0,406 / 0,274 / 0,320 tegen de eigen xG-methode 0,483 / 0,245 / 0,272, dus +7,76 pp "
     "BOVEN Pinnacle op de thuiszege van Coventry en -4,83 pp eronder op de uitzege - gemiddelde "
     "absolute afstand 5,17 pp. OP DE TOTALEN IS HET MODEL HET BIJNA MET HEM EENS: lijn 2,75, "
     "Pinnacle P(Under) 48,3% tegen eigen 46,9%, dus -1,48 pp. DE SCHERPSTE BOOKMAKER VAN DE MARKT "
     "STEUNT DUS DE KANT DIE POORT 7 HEEFT TEGENGEHOUDEN - het model ziet Coventry ruim zeven "
     "procentpunt sterker dan Pinnacle, en dat is precies de ploeg die een derde van zijn "
     "selectiewaarde mist. Dat is geen bewijs dat de poort fout zit (Pinnacle kan de blessures ook "
     "al in zijn prijs hebben), maar het hoort erbij te staan. HARDE GRENS (Sec. 2/4): dit getal "
     "zit niet in my_prob en niet in prob_sources.")

note("cups_grens", "vier_van_de_zes_bekers_spelen_vandaag_WEL_en_dat_kost_eenenveertig_duels",
     "1 dec (run A): cups.filter_runlist met de rundag houdt FA Cup, League Cup, Coppa Italia, "
     "KNVB Beker, DFB Pokal en Copa del Rey van de runlijst (besluit van de gebruiker van 18 en 19 "
     "nov 2026, grens 1 juli t/m 31 december). VANDAAG KOST DAT BESLUIT HET MEESTE VAN DE HELE "
     "REEKS: in de twee daglijsten staan Copa del Rey 22 duels (de tweede ronde), KNVB Beker 9, "
     "DFB Pokal 8 en Coppa Italia 2 - samen EENENVEERTIG duels die niet zijn doorgerekend, tegen "
     "EEN duel dat wel op de runlijst staat. Alleen de FA Cup en de League Cup spelen ook werkelijk "
     "niet. Alle zes krijgen BUITEN DE RUNLIJST in de dekkingstabel en NIET GEEN WEDSTRIJD; "
     "run-a.md punt 3 eist dat onderscheid uitdrukkelijk. Eerstvolgende keer dat ze meedoen: "
     "1 januari 2027.")

S["last_run_run_a"] = {
    "date": "2026-12-01", "run": "A", "bets": 0, "matches": 1,
    "sources_deze_run": {
        "fotmob": "ok - 1/1 context, 3 standen (PL x2 + Championship), beide daglijsten, 0 fouten",
        "the_odds_api": "ok - 4 van 322 credits, 1/1 bulk, 1 BTTS; 32/34 sportkeys actief",
        "betexplorer": "ok - 1/1 fixturespagina, tweede-bronbevestiging 1 tegen 1",
        "understat": "eruit, dertiende rundag - geen JSON (26719 bytes HTML)",
        "pinnacle_via_odds_api": "ok - 1 duel 1X2 (marge 3,1%), 1 (duel, lijn)-paar op de totalen",
    },
    "samenvatting":
        "EEN duel in EEN van de zestien competities: Coventry City - Ipswich Town, Premier League, "
        "21:00 NL. De kleinste Run A-lijst van de reeks. Vijftien competities op GEEN WEDSTRIJD en "
        "de zes bekers op BUITEN DE RUNLIJST - waarvan VIER vandaag WEL speelden, samen 41 duels "
        "(Copa del Rey 22, KNVB Beker 9, DFB Pokal 8, Coppa Italia 2). De midweekse speelronde van "
        "de Premier League (8 duels), La Liga (2) en de Scottish Premiership (6) trapt op 2 "
        "december af en valt dus buiten het inzetvenster [08:00 NL 1 dec, 08:00 NL 2 dec); die "
        "duels horen bij de run van morgen. DINSDAGcap 40, NIETS AFGEKAPT; datarijkdom 7,0. Het "
        "duel stond op de daglijst van de rundag zelf en is playable. BEIDE PLOEGEN ZIJN "
        "PROMOVENDUS en beide omrekeningen lukten binnen het gemeten bereik, dus het duel is LIGHT "
        "(lat 16,0 pp) en niet NONE. 19 selecties doorgerekend over alle ZES markten, NUL met alle "
        "poorten open. POORT 7 IS DE HELE RUN: de vijf sterkste selecties staan alle vijf op de "
        "Coventry-kant en zijn alle vijf tegengehouden omdat Coventry 33% van zijn selectiewaarde "
        "mist tegen 0% bij Ipswich. NUL BETS, langs EEN poort - en de reeks van die poort staat op "
        "168 afgewikkelde gevallen met -25,6% (t = -2,97), de hardst negatieve van het logboek.",
}
hist = H.get("last_run_run_a_history") or []
H["last_run_run_a_history"] = (hist + [{"date": "2026-12-01", "bets": 0, "matches": 1,
                                        "note": "1 duel in 1 competitie - de kleinste runlijst van "
                                                "de reeks - tussen twee promovendi, nul bets omdat "
                                                "poort 7 de vijf sterkste selecties tegenhield "
                                                "(Coventry mist 33% van zijn selectiewaarde); 41 "
                                                "bekerduels speelden wel maar staan buiten de "
                                                "runlijst"}])[-8:]
H["updated"] = now
json.dump(H, open("data/source-health.json", "w"), ensure_ascii=False, indent=1)
print("\ndata/source-health.json bijgewerkt;", len(S), "bronnen.")
