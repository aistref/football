"""Run A, 30 nov 2026 — bronprobe voor source-health.json (§6b-3).

NEGEN duels in het inzetvenster over ZES competities, tegen een MAANDAGcap van 40: niets
afgekapt. De kleinste Run A-lijst van deze maand na 26 november.

GEEN ENKELE BRONSTORING AAN DE KANT VAN DEZE REPO. `store["errors"]` is over de hele run leeg
gebleven en de tweede-bronbevestiging van §1 is het over ALLE ZES spelende competities eens:
9 tegen 9. De enige bron die niet levert is Understat — TWAALFDE rundag op rij.

WAT VANDAAG DE BEVINDING IS: de Over-kant van de doelpuntenselectie staat NIET meer significant
scheef (z = -1,76 over 93, tegen -2,13 over 90 gisteren). Dat is een CORRECTIE op de bevinding van
29 november, veroorzaakt door de drie Overs van die dag die alle drie ingingen met meer doelpunten
dan verwacht. De Under-kant staat onveranderd op z = +5,04 over 161.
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
     "30 nov (run A): daglijsten 30 nov en 1 dec opgehaald, en voor de afwikkeling die van 28, 29 "
     "en 30 nov. Standen van ZES competities over twee seizoenen, alle zes met xG in BEIDE "
     "seizoenen. Wedstrijdcontext van ALLE NEGEN duels opgehaald ZONDER EEN ENKELE FOUT, voor de "
     "afkapping zoals Stage 4 eist. Marktvormfrequenties via marketform.match_block op alle negen "
     "doorgerekende duels, 0 fouten; voorbeschouwingsblokken via preview.match_block op de twee "
     "gepubliceerde duels, 0 fouten, met onderlinge historie voor beide. DE STATUSCONTROLE VOOR DE "
     "AFWIKKELING IS HIER OOK LANGSGEGAAN: Los Angeles FC - St. Louis City staat als 'Major League "
     "Soccer Playoff' in de daglijst, dus knock-out, en daar kan scoreStr de eindstand NA "
     "verlenging zijn (Sec. 6d). Opgevraagd: reason = FT, geen verlengingshelften gestart, "
     "doelpuntminuten 7', 20', 22', 80' en 85' - geen doelpunt na de 90e minuut, dus 4-1 IS de "
     "stand na 90 minuten en er is niets herrekend. ENIGE KANSBRON VAN DEZE RUN, want Understat "
     "ligt voor de twaalfde rundag eruit; alle negen duels halen hun tier op Fotmob alleen, en "
     "alle negen komen op FULL uit - geen enkele omrekening en geen enkele NONE.")

note("the_odds_api", "ok",
     "30 nov (run A): sleutel werkt, NIET afgewezen. 18553 credits over, 1447 verbruikt deze "
     "maand; 33 van de 34 sportkeys van de repo actief vandaag. DE UITZONDERING IS "
     "soccer_belgium_first_div (Belgian Pro League), die vandaag als NIET ACTIEF terugkwam - die "
     "competitie heeft vandaag geen duel, dus het kost deze run niets, maar het staat hier als "
     "boekhouding: een sportkey die stil wegvalt op een dag dat de competitie wel speelt is het "
     "soort storing waar Sec. 3 voor waarschuwt. Plafond suggest_cap(18553, 1) = 9266, verdeling "
     "split_budget(9266, 6) = 6 spreads / 6 totals, en de bulk paste voor ALLE ZES competities (3 "
     "credits elk: h2h + spreads + totals, 18 van 9266). Daarna 7 BTTS-aanroepen voor de 7 duels "
     "met een kandidaat-edge (de vereniging van beide schalen, Sec. 1a stap 2), 7 credits. TOTAAL "
     "25 VAN 9266, nog 18528 over. MARKTBALANS SLAAGT MAXIMAAL: zes van de zes competities met "
     "zowel een doelpunten- als een uitkomstmarkt. BIJ EEN DUEL MISTEN TWEE MARKTEN: Casa Pia AC - "
     "Braga had geen 0.0-lijn en geen plus/min 0.5-lijn in de spreads-respons, dus DNB en DC zijn "
     "daar genoteerd met die reden en niet als gat (Sec. 6b-5b). Geen enkele competitie waar "
     "BetExplorer de enige 1X2-bron was. Drie actieve sportkeys die de repo niet in zijn actieve "
     "lijst heeft: 3. Liga, UEFA Nations League (Run C) en Copa del Rey - die laatste kent de repo "
     "wel (id 138) maar hij valt tot 1 januari buiten de runlijst.")

note("betexplorer", "ok",
     "30 nov (run A): fixturespagina's van alle zes spelende competities gelezen, 0 fouten, "
     "gratis. Gebruikt voor het marktGEMIDDELDE (Sec. 1a: gemiddelde om te meten, beste prijs om "
     "te spelen) en daarmee voor het kalibratieblok van Sec. 6e en voor poort 8. TWEEDE-BRON"
     "BEVESTIGING VAN Sec. 1: het aantal duels van vandaag per competitie is naast de "
     "Fotmob-daglijst gelegd en is ZES VAN DE ZES GELIJK - 2/1/2/2/1/1.")

note("understat", "geen_json_twaalfde_rundag",
     "30 nov (run A): TWAALFDE rundag op rij geen JSON. getLeagueData/EPL/2026 geeft 26719 bytes "
     "HTML in plaats van de verwachte JSON-payload; UnderstatError. Van de vijf competities die "
     "Understat dekt speelden vandaag alleen de Serie A (2 duels) en La Liga (1), dus het kost "
     "vandaag de redundantie bij DRIE duels in plaats van bij twintig gisteren. GEEN ENKEL duel is "
     "hierdoor op een lager tier uitgekomen - Fotmob heeft in alle zes competities xG in beide "
     "seizoenen. Dit is geen actiepunt voor de gebruiker; het is een bron van derden die eruit "
     "ligt.")

note("goalbias_selectie", "over_kant_terug_onder_de_grens_under_kant_onveranderd",
     "30 nov (run A) - DE BEVINDING VAN VANDAAG, EN HET IS EEN CORRECTIE OP GISTEREN. margins.py "
     "goalbias: ALLE DOORGEREKENDE DUELS +0,012 doelpunt per duel over 2700 bij z = +0,35 (het "
     "MODEL staat goed). UNDER GESPEELD +0,661 over 161 bij z = +5,04 - onveranderd hard. OVER "
     "GESPEELD -0,336 over 93 bij z = -1,76, EN DAARMEE TERUG ONDER DE TWEE STANDAARDFOUTEN. "
     "Gisteren stond die regel op -0,414 over 90 bij z = -2,13 en meldde Run A als hoofdbevinding "
     "dat de Over-kant VOOR HET EERST OOK significant scheef stond. DAT HOUDT VANDAAG GEEN STAND. "
     "De oorzaak zijn de drie Overs van 29 november, die alle drie ingingen met meer doelpunten "
     "dan verwacht: Toulouse - Rennes 3-2 (5 tegen 3,69 verwacht), Gil Vicente - Estoril 4-1 (5 "
     "tegen 3,16) en Real Sociedad - Sevilla 2-4 (6 tegen 3,11), samen zestien doelpunten waar er "
     "tien werden verwacht. WAT HIERUIT VOLGT IS EEN LES OVER DE MELDING EN NIET OVER HET MODEL: "
     "een z die in een dag van -2,13 naar -1,76 springt was nooit een vaststaand feit, en Sec. 6d "
     "zegt met zoveel woorden dat een reeks niet op een dag gelezen mag worden. De meting van "
     "gisteren was juist; de bevinding had met het voorbehoud gebracht moeten worden en niet als "
     "vaststelling. NOOIT OPTELLEN (Sec. 6g): de bovenste regel meet het model, de twee eronder de "
     "selectie. ER WORDT NIETS VERZET: poort 9 blijft zoals hij staat, er komt geen rem op de "
     "Over-kant, en de vraag hoort pas voorgelegd bij ~150 Over-gevallen EN alleen als het teken "
     "dan nog dezelfde kant op wijst.")

note("niveaucorrectie_meting", "houdt_stand_maar_de_populatie_is_niet_meer_homogeen",
     "30 nov (run A): gridfit.py measure op 1897 duels met lambdas van na 20 sep (shrink = 1.00). "
     "Geen enkele kandidaat verbetert het grid: rho = -0,025 staat op alle vier de helften "
     "positief (+1,84 gepaard, beter in 18,0%) maar DRAAIT VAN TEKEN op de onafhankelijke 803 "
     "duels van voor de shrink-overstap (-0,00042, t = -0,62), scale = 1.032 doet hetzelfde "
     "(-0,00201, t = -1,09) en narrow b is op elke partitie slechter. Zelfde uitkomst als 28 "
     "oktober en 29 november. WAT ZWAARDER GAAT WEGEN: 724 van de 1897 duels dragen "
     "model.LEVEL_SCALE = 1.032 AL IN ZICH, dus de populatie is niet meer homogeen op het NIVEAU "
     "en de regel scale = 1.032 toetst daar een DUBBELE correctie. De vraag 'werkt de correctie "
     "van 2 november' hoort dus op alleen die 724 duels gesteld te worden, en die reeks is nog te "
     "klein (Sec. 6d). Dit is ook het antwoord op de trigger die Sec. 1h voor poort 9 beschrijft: "
     "gridfit zegt niets anders, dus poort 9 blijft staan.")

note("margekalibratie", "gelijkspel_op_min_twee_vijf_pp_en_dat_is_nieuw",
     "30 nov (run A): margins.py stats --since 2026-09-20 over 1897 duels, waarvan 535 met een "
     "duidelijke favoriet (lambda-ratio >= 1.8). TWEE CELLEN OM IN DE GATEN TE HOUDEN. De eerste "
     "staat voor het eerst met een markering: GELIJKSPEL voorspeld 23,6% tegen werkelijk 21,0%, "
     "dus -2,5 pp en daarmee meer dan twee standaardfouten van de voorspelling af - het scoregrid "
     "verwacht meer gelijke spelen dan er vallen. Op de volle reeks (2700 duels) staat dat op -1,4 "
     "pp. De tweede is de bekende: 'favoriet wint met 2 of meer' voorspeld 43,6% tegen werkelijk "
     "40,2%, dus -3,4 pp, tegen -1,3 pp op de volle reeks. Teken onveranderd. Beide wijzen de kant "
     "op dat het grid de VORM van een uitslag niet goed heeft; het totaal aantal doelpunten staat "
     "er netjes bij (0 of 1: +0,1 pp, 4 of meer: +0,0 pp, 6 of meer: -0,3 pp). Bij deze aantallen "
     "geen besluit; laat meegroeien. Relevant voor Sec. 6f: een te hoge gelijkspelkans maakt een "
     "Draw No Bet en een dubbele kans te aantrekkelijk.")

note("poort_5_tweede_methode", "vangt_achtenzestig_procent_weg",
     "30 nov (run A): 77 van de 114 doorgerekende selecties (68%) sneuvelden op poort 5, opnieuw "
     "de grootste zeef, en per duel gemeten was het bij 1 van de 9 duels de poort die de STERKSTE "
     "selectie wegnam. Dat is geen storing: over 371 afgewikkelde kandidaten staat de reeks op "
     "-2,9%, dus de poort bespaart geld. Het extreemste geval van vandaag is tegelijk het duel "
     "waar het model het verst van Pinnacle af staat: GOZTEPE - TRABZONSPOR, waar de xG-methode "
     "+12,88 pp zegt en de splitsmethode -8,32 pp over dezelfde selectie (Over 3 bij 2,05), en "
     "waar het model +16,06 pp boven het Pinnacle-1X2 staat op de thuiszege. Een groot verschil "
     "met de markt is geen signaal als de eigen twee schatters het oneens zijn.")

note("poort_7_context", "hield_de_affiche_tegen_en_de_reeks_is_voor_het_eerst_significant",
     "30 nov (run A): poort 7 kostte EEN duel, en het was de affiche van de dag. BESIKTAS - "
     "GALATASARAY is tegengehouden omdat Galatasaray 47% VAN ZIJN SELECTIEWAARDE mist tegen 12% "
     "bij Besiktas - Deniz Gul (tot half december), Lucas Torreira (een tot twee weken) en Roland "
     "Sallai (tot half december) - en de kandidaat-bet stond juist op de uitzege van Galatasaray "
     "(+8,05 pp bij 3,352). Zevenenveertig procentpunt is ruim vier keer de drempel van 10 pp uit "
     "Sec. 1c. De reeks context staat op 167 afgewikkelde gevallen met -25,1%, dus de poort doet "
     "aantoonbaar zijn werk. DE REEKS VAN HET CONTEXTLOGBOEK IS VANDAAG VOOR HET EERST "
     "SIGNIFICANT: ctxlog.py stats staat op 2835 afgewikkelde wedstrijden (2475 met marktkans en "
     "uitslag) en de gemeten helling van het MODEL is -11,8 pp per eenheid bij t = -2,07, tegen "
     "-11,0 bij t = -1,89 gisteren. Teken is het verwachte. MAAR DE MARKT MEET HETZELFDE (-9,7 pp "
     "bij t = -1,73), dus het is geen informatie die de routine heeft en de bookmaker mist, en over "
     "het waargenomen bereik gaat het om ongeveer 1,9 procentpunt (spreiding 0,164). POORT 7 "
     "BLIJFT EEN REM EN GEEN BIJSTELLING (Sec. 1c) en er is GEEN besluitpunt voor de gebruiker: "
     "zolang de markt dezelfde helling meet, is er geen voorstel te doen dat meer is dan het "
     "nabouwen van de bookmaker.")

note("poort_9_doelpunten_onder", "hield_een_selectie_tegen_reeks_op_zesenvijftig_en_hard_negatief",
     "30 nov (run A): poort 9 hield EEN selectie tegen - Benfica - Famalicao, Under 2.5 bij 3,00 "
     "(+8,03 pp), een Under op FULL in de band tussen 8,0 en 10,0 pp, precies de band waarvoor hij "
     "in oktober is gemaakt. De reeks doelpunten_onder staat op 56 AFGEWIKKELDE GEVALLEN MET "
     "-30,2%: ruim over de ~30 die Sec. 6d eist en hard negatief, dus de poort houdt verliezers "
     "tegen. DAT IS RELEVANT NAAST DE CORRECTIE VAN VANDAAG: de rem staat op de kant die "
     "onveranderd scheef is (Under, z = +5,04), en de kant waarvan gisteren werd gemeld dat hij "
     "OOK scheef stond (Over) is vandaag terug onder de grens - er is dus geen aanleiding om een "
     "tweede rem voor te stellen.")

note("herijking_fitted_through", "op_de_vorige_rundag_en_de_volgorde_is_deze_run_GOED_gegaan",
     "30 nov (run A): recalibrate.load_fit() staat op a=1,028, b=0,018 over 9471 afgerekende "
     "gevallen met fitted_through = 2026-11-29, dus op de vorige rundag zoals Sec. 6b-5c eist. DE "
     "VOLGORDE IS DEZE RUN GOED GEGAAN EN DAT IS MET OPZET: calibration.py settle is gedraaid "
     "VOORDAT er een enkele wedstrijd is doorgerekend (264 waarnemingen afgewikkeld, 9870 van 9912 "
     "compleet), zodat load_fit() op de stand van gisteren rekende. Dat is de procesfout die Run A "
     "van 29 november maakte en moest herstellen door de hele analyse opnieuw te draaien; ze is "
     "hier voorkomen in plaats van gerepareerd. OPENSTAAND BLIJFT het punt van gisteren: er is nog "
     "geen controle die vóór de analyse weigert als fitted_through ouder is dan de vorige rundag - "
     "de juiste volgorde is nog steeds een gewoonte en geen poort.")

note("lijstlengte_reeks", "vijfendertig_gevallen_en_de_lengte_bindt_op_de_millimeter",
     "30 nov (run A): PRECIES TWEE selecties haalden alle negen de poorten, hun eigen drempel EN "
     "hun ruwe schaal (bet_beide 2 van 2), en er passen TWEE regels in de maandaglijst "
     "(ranking.max_shortlist = 2 op ma-do sinds 19 nov 2026). DE LIJSTLENGTE BINDT DUS OP DE "
     "MILLIMETER EN KOST NIETS: er is geen derde gekwalificeerde selectie, dus geen "
     "gekwalificeerd_niet_gepubliceerd-blok en geen lijstlengte-rij vandaag. De reeks staat "
     "onveranderd op 36 rijen, 35 afgewikkeld, +5,45u = +15,6%. De gebruiker kijkt opnieuw bij 100 "
     "afgewikkelde gevallen en NIET EERDER; een run verandert MAX_SHORTLIST nooit op eigen "
     "initiatief.")

note("divisiekaart_promovendi", "nul_omrekeningen_voor_het_eerst_in_weken",
     "30 nov (run A): GEEN ENKEL duel heeft een ploeg die buiten de stand van 2025/2026 staat, dus "
     "promotion.convert en convert_relegated zijn deze run NERGENS aangeroepen en er is geen duel "
     "op NONE. Alle negen duels staan op FULL en daarmee op de lat van 8,0 pp; de LIGHT-lat van "
     "16,0 bindt vandaag nergens. Dat is voor het eerst in weken: op 29 november liepen er tien "
     "duels langs de omrekening en kwamen er drie op NONE uit doordat conversion_in_range weigerde. "
     "De tak blijft in de scripts staan en is alleen vandaag niet geraakt.")

note("pinnacle_vergelijking", "beide_regels_oneens_en_de_grootste_afwijking_is_geen_bet",
     "30 nov (run A): Sec. 3 Stage 5 stap 2. Geschreven voorspellingen onveranderd niet te halen "
     "(Forebet 403, Pinnacle-artikelen 404, Matchbook-blog 530, Betfair-blog 403), dus de de-vigde "
     "Pinnacle-prijs apart is wat die stap oplevert. Pinnacle-1X2 voor 8 van de 9 duels (OB - "
     "Nordsjaelland niet), gemiddelde absolute afstand 3,66 pp bij een gemiddelde marge van 3,77%. "
     "Op de totalen 8 (duel, lijn)-paren, gemiddeld -1,14 pp op de Under-kant, 4 van 8 boven "
     "Pinnacle. BEIDE GEPUBLICEERDE REGELS: Espanyol - Getafe staat +9,75 pp boven Pinnacle op "
     "P(Under 2.0) - de grootste Under-afwijking van de dag, en de bet (BTTS 'nee') is dezelfde "
     "mening in een andere markt - en +5,46 pp boven hem op de thuiszege; Casa Pia AC - Braga staat "
     "-8,18 pp op de Under-kant, dus het model verwacht MEER doelpunten dan Pinnacle, op de kant "
     "waar de bet staat. DE GROOTSTE AFWIJKING VAN DE DAG IS GEEN BET: Goztepe - Trabzonspor "
     "+16,06 pp op de thuiszege en -17,86 pp op de Under-kant, en juist daar wijzen de twee "
     "methodes tegengesteld (poort 5). HARDE GRENS (Sec. 2/4): dit getal zit niet in my_prob en "
     "niet in prob_sources.")

note("cups_grens", "vier_van_de_zes_bekers_spelen_vandaag_WEL_en_dat_kost_eenentwintig_duels",
     "30 nov (run A): cups.filter_runlist met de rundag houdt FA Cup, League Cup, Coppa Italia, "
     "KNVB Beker, DFB Pokal en Copa del Rey van de runlijst (besluit van de gebruiker van 18 en 19 "
     "nov 2026, grens 1 juli t/m 31 december). VANDAAG IS DE EERSTE RUN A WAAROP DAT BESLUIT "
     "WERKELIJK DUELS KOST: in de twee daglijsten staan Copa del Rey 10 duels, KNVB Beker 6, DFB "
     "Pokal 4 en Coppa Italia 1 - samen EENENTWINTIG duels die niet zijn doorgerekend. Alleen de FA "
     "Cup en de League Cup spelen ook werkelijk niet. Alle zes krijgen BUITEN DE RUNLIJST in de "
     "dekkingstabel en NIET GEEN WEDSTRIJD; run-a.md punt 3 eist dat onderscheid uitdrukkelijk, en "
     "tot vandaag viel het samen en was het dus niet te controleren. Eerstvolgende keer dat ze "
     "meedoen: 1 januari 2027.")

S["last_run_run_a"] = {
    "date": "2026-11-30", "run": "A", "bets": 2, "matches": 9,
    "sources_deze_run": {
        "fotmob": "ok - 9/9 contexten, 12 standen, beide daglijsten, 0 fouten",
        "the_odds_api": "ok - 25 van 9266 credits, 6/6 bulk, 7 BTTS; 33/34 sportkeys actief",
        "betexplorer": "ok - 6/6 fixturespagina's, tweede-bronbevestiging 9 tegen 9",
        "understat": "eruit, twaalfde rundag - geen JSON (26719 bytes HTML)",
        "pinnacle_via_odds_api": "ok - 8 duels 1X2, 8 (duel, lijn)-paren op de totalen",
    },
    "samenvatting":
        "9 duels in ZES van de zestien competities: Serie A 2, Primeira Liga 2, Super Lig 2, La "
        "Liga 1, Danish Superliga 1, Ekstraklasa 1. Zeven op GEEN WEDSTRIJD (Premier League, "
        "Bundesliga, Ligue 1, Championship, Eredivisie, Belgian Pro League, Scottish Premiership) "
        "plus de drie Europese toernooien, en de zes bekers op BUITEN DE RUNLIJST - waarvan VIER "
        "vandaag WEL speelden, samen 21 duels (Copa del Rey 10, KNVB Beker 6, DFB Pokal 4, Coppa "
        "Italia 1). MAANDAGcap 40, NIETS AFGEKAPT; datarijkdom 5,0 tot 7,0. Alle negen duels "
        "stonden op de daglijst van de rundag zelf en alle negen zijn playable. NUL duels op NONE "
        "en NUL omrekeningen: alle achttien ploegen staan in de stand van 2025/2026, dus alle "
        "negen duels zijn FULL. 114 selecties doorgerekend, 2 met alle poorten open over twee "
        "duels; poort 5 ving er 77 weg (68%), poort 8 zes, poort 7 een heel duel (Besiktas - "
        "Galatasaray, de affiche) en poort 9 een selectie. MAX_SHORTLIST is 2 op MAANDAG; precies "
        "TWEE selecties haalden alles, dus de lijstlengte bindt op de millimeter en kost niets. "
        "BEIDE regels hebben bet_beide = True. DE TWEE REGELS STAAN OP TEGENGESTELDE KANTEN VAN DE "
        "DOELPUNTENAS (BTTS 'nee' en Over 2.5), voor het eerst in vijf dagen - zie "
        "goalbias_selectie, de correctie van vandaag: de Over-kant staat niet meer significant "
        "scheef.",
}
hist = H.get("last_run_run_a_history") or []
H["last_run_run_a_history"] = (hist + [{"date": "2026-11-30", "bets": 2, "matches": 9,
                                        "note": "9 duels in 6 competities, twee bets op "
                                                "tegengestelde kanten van de doelpuntenas; de "
                                                "Over-kant van de selectie is terug onder de twee "
                                                "standaardfouten, dus de bevinding van 29 november "
                                                "houdt geen stand, en vier bekers speelden vandaag "
                                                "wel maar staan buiten de runlijst (21 duels)"}])[-8:]
H["updated"] = now
json.dump(H, open("data/source-health.json", "w"), ensure_ascii=False, indent=1)
print("\ndata/source-health.json bijgewerkt;", len(S), "bronnen.")
