"""Stage 6 — data/source-health.json bijwerken met wat deze run gemeten heeft."""
import json
from collections import OrderedDict

P = "data/source-health.json"
d = json.load(open(P))
S = d["sources"]

def zet(naam, status, detail, checked="2027-01-01", **extra):
    oud = S.get(naam)
    nieuw = {"status": status, "last_checked": checked, "detail": detail, **extra}
    if oud and isinstance(oud, dict):
        for k in ("role", "oorzaak_gemeten"):
            if k in oud and k not in nieuw:
                nieuw[k] = oud[k]
        eerder = list(oud.pop("_eerder", []))
        kern = {k: v for k, v in oud.items() if k in ("status", "last_checked", "detail")}
        if kern:
            eerder.insert(0, kern)
        nieuw["_eerder"] = eerder[:4]
    S[naam] = nieuw

d["last_run"] = "2027-01-01T03:30:00+01:00"

zet("the_odds_api", "ok",
    "1 jan (run A): api_check.py OK, 30 actieve voetbalcompetities. MAANDTEGOED TERUGGEZET NAAR "
    "20.000 per 1 januari, precies zoals par. 3 Meetstand punt 5 en 7 voorspelden; stand bij het "
    "sluiten van december was 5.794. 27 van de 36 sportkeys van de repo actief. Negen niet-actieve, "
    "waarvan vier op de Run A-runlijst (Copa del Rey, Coppa Italia, Danish Superliga, Ekstraklasa) "
    "en die vier liggen alle vier werkelijk stil: /events geeft er nul toekomstige events op. "
    "De gratis /events-route over 22 sportkeys gaf 13 events in het inzetvenster en bevestigde "
    "daarmee de ESPN-daglijst exact. Twee bulk-aanroepen (h2h+spreads+totals, regio eu) voor "
    "Premier League en Championship: 6 credits, stand 19.994.")

zet("espn", "ok_dertien_duels_eerste_echte_speeldag_sinds_30_dec",
    "1 jan (run A): daglijsten van 1 en 2 jan over 22 Run A-codes. DERTIEN duels in het "
    "inzetvenster [08:00 NL 1 jan, 08:00 NL 2 jan): twaalf Championship (eng.2) en een Premier "
    "League (eng.1). Dat is de nieuwjaarsronde, de eerste dag met duels sinds 30 december. "
    "pol.1 geeft onveranderd HTTP 400; geen code geraden (espn.py, rem 1). Vijf competities gaven "
    "wel events maar geen in het venster (Serie A, La Liga, Ligue 1, Scottish Premiership, "
    "Primeira Liga spelen 2 januari) en dat is de positieve controle op dezelfde route.")

zet("fotmob", "http_403_eenendertigste_dag_niet_opnieuw_gemeten",
    "1 jan (run A): NIET opnieuw gemeten. idcheck.py gaf op 31 december over alle 33 id's dezelfde "
    "HTTP 403 op /api/data/leagues en er is niets aan de route veranderd; een eenendertigste "
    "identieke meting kost tijd en levert niets. Het gevolg is onveranderd: geen xG, geen context, "
    "geen marktvorm, geen voorbeschouwingsblok (par. 6b-5i). Par. 3 Meetstand vangt het op en de "
    "schoten-xG-methode werkte vandaag op alle dertien duels.")

zet("understat", "niet_gemeten_een_van_de_vijf_comps_met_een_duel",
    "1 jan (run A): niet geprobeerd. Van de vijf competities die deze bron dekt had alleen de "
    "Premier League een duel in het venster, en dat ene duel, dus de bron had hooguit een "
    "veertiende van de dag kunnen dekken. De meetstand rekent op schoten van football-data.co.uk "
    "en die waren er voor beide competities.")

zet("footballdata_couk", "ok_dertien_van_dertien_met_schoten",
    "1 jan (run A): E0 (Premier League) en E1 (Championship) opgehaald. Alle DERTIEN duels kregen "
    "zowel een schoten-xG-kans als een splitskans; nul duels met 'geen schoten'. De reeksen lopen "
    "t/m 29 december: Millwall 24 duels, Wolves 24, Leeds 18, Everton 18. Ook gebruikt voor de "
    "feiten in de voorbeschouwing van par. 6h, want Fotmob levert die niet.")

zet("betexplorer", "niet_aangeroepen_twee_complete_bronnen_volstonden",
    "1 jan (run A): niet aangeroepen. De ESPN site-API en The Odds API /events gaven allebei "
    "dezelfde dertien duels, op aftrap en naam, zonder dat de een er een had die de ander miste. "
    "Twee complete bronnen op een speeldag van dertien duels maakt een derde overbodig; BetExplorer "
    "is de terugvalroute voor competities zonder sportkey en die speelden vandaag niet.")

zet("meetstand", "EERSTE_DAG_MET_GELD_een_meetrij_en_die_is_een_bet",
    "1 jan (run A): dag 26, en de eerste dag waarop meetstand.GELD_VANAF bindt (besluit van de "
    "gebruiker, 30 dec 2026). Dertien duels, 171 selecties in de koersband, TWEE boven de lat van "
    "12,0 pp en allebei op hetzelfde duel (Millwall - Wolverhampton Wanderers). Regel 4 laat er een "
    "door op de hoogste selection_score: AH Millwall +0.25 @2,1172 (Matchbook) op +12,29 pp, eigen "
    "kans 59,5%. Die rij is via to_picks een ECHTE BET geworden met strategie 'analyse' en EUR 1 "
    "inzet; er blijft nul schaduwrij over, want een selectie staat nooit in beide bestanden. "
    "MAX_METEN_PER_RUN (3) bindt dus niet. De vraag van punt 8 is NIET opnieuw gesteld: par. 3 "
    "'Vanaf 1 januari 2027' beantwoordt hem met zoveel woorden.")

zet("meetstand_papieren_reeks", "GESLOTEN_op_42_rijen_groeit_niet_verder",
    "1 jan (run A): de papieren reeks van 7 t/m 31 december staat onveranderd op 42 gemarkeerde "
    "schaduwrijen met een slotkoers, CLV -1,2% (t = -1,26), slotodd verslagen in 38,1%. Er kwam "
    "vandaag geen rij bij en er komt er geen meer bij: nieuwe meetrijen gaan vanaf vandaag als "
    "analysebet naar picks.jsonl en hun slotkoers komt via closing.py capture ZONDER --shadow in de "
    "gewone reeks terecht. De backtest van 6 dec voorspelde -1,4% en de reeks sluit daar binnen een "
    "kwart procentpunt op; dat blijft het bevestigingsgeval.")

zet("prijsjacht", "EEN_SIGNAAL_van_dertien_duels_krappe_dag",
    "1 jan (run A): dag 17, zestiende dag met echte bets. Dertien duels met prijzen, Pinnacle op "
    "alle dertien en Unibet NL ook (h2h en totals), dus de vertaler was nergens nodig. EEN signaal "
    "boven de lat van 2,0%: Leeds United - Everton, 1X2 Everton wint @5,00 bij Unibet NL, eerlijke "
    "Pinnacle-prijs 4,90 (20,42% de-vigd), EV +2,10%. Dat is de bet. BETS_PER_RUN (3) bindt niet. "
    "Krappe dag: elf van de dertien duels staan onder nul, laagste Derby - Blackburn op -7,21%, "
    "beste niet-signaal Wrexham - Bolton Under 2.5 op +0,91%. INZET VANAF VANDAAG EUR 1 per bet "
    "(was EUR 5); verliesgrens -50 eenheden is dus -EUR 50.")

zet("prijsjacht_stand", "PLUS_2_40u_over_negentien_en_19_van_de_30_slotkoersen",
    "1 jan (run A): 20 prijsjachtpicks waarvan 1 open; 6 gewonnen, 13 verloren, stand +2,40 "
    "eenheden. De slotkoersreeks staat op 19 van de 30 die regel 18 vraagt: CLV +2,5% (t = +1,05), "
    "slotodd verslagen in 52,6%. De stop-of-doorgaregel bindt dus nog niet en is niet vooraf "
    "gelezen. De verliesgrens van -50 eenheden is ver weg.")

zet("prijsjacht_en_analyse_zelfde_kant", "EERSTE_KEER_DEZELFDE_KANT_Leeds_Everton",
    "1 jan (run A): de twee sporen wijzen voor het eerst op hetzelfde duel DEZELFDE kant op, en dat "
    "is het omgekeerde van 27 december. Prijsjacht koopt Everton omdat Unibet NL 5,00 geeft tegen "
    "een margevrije Pinnacle-prijs van 4,90. Het analysespoor komt daar onafhankelijk op uit: de "
    "schoten-xG-methode geeft Everton 30,6% tegen 20,4% van de de-vigde Pinnacle-prijs, en zet DC "
    "Everton of gelijkspel op +11,41 pp. WAARNEMING, GEEN REEKS: de edge haalde de lat van 12,0 pp "
    "niet, de splitsmethode zegt bij dit duel precies het tegenovergestelde (-27,14 pp, die geeft "
    "Leeds 79,5% thuis), en par. 6d vraagt ~30 gevallen. Geen parameter verzet.")

zet("meetstand_methodes_oneens", "VIER_VAN_DE_VIJF_KRAPSTE_AFVALLERS_oneens",
    "1 jan (run A): de vier krapste selecties onder de lat staan op duels waar de twee methodes "
    "elkaar tegenspreken. Bristol City - West Ham: 1X2 Bristol City +11,89 pp xG tegen -15,69 "
    "splits, en AH Bristol City +0.75 +11,15 tegen -36,08 (de splitsmethode geeft West Ham 89,9%). "
    "Leeds - Everton: DC Everton +11,41 tegen -27,14. De ENIGE selectie die de lat haalde is er een "
    "waar ze het eens zijn: Millwall +0.25 op +12,29 xG en +10,51 splits. Poort 5 zou die drie "
    "hebben tegengehouden maar staat onder de meetstand op niet meetbaar; de lat deed het werk bij "
    "toeval en niet omdat ze daarop is gezet.")

zet("stage_min_2_afgeknotte_geschiedenis", "AFGEKNOTTE_HISTORIE_OP_MAIN_de_takteling_meet_iets_anders",
    "1 jan (run A): GEEN ondiepe kloon (--is-shallow-repository -> false), en toch telden 110 van de "
    "113 takken tussen 27 en 884 'eigen' commits. De oorzaak is een andere dan de ondiepe kloon "
    "waarvoor par. 3 Stage -2 is geschreven: main draagt sinds 21 december een AFGEKNOTTE "
    "geschiedenis. git rev-list --count HEAD geeft 52 commits met wortel d69f8b3 van 21 dec 2026, "
    "terwijl alle oudere takken teruggaan op a2ed560 van 8 aug; git merge-base is voor die takken "
    "LEEG, dus er is geen gemeenschappelijke voorouder en de telling meet een niet-verwante "
    "geschiedenis. INHOUDSCONTROLE IS HET ANTWOORD en die is schoon: 0 van 650 pick-id's ontbreekt "
    "op main, 0 van 11.367 kalibratierijen, en main staat tegen de nieuwste tak met eigen commits "
    "(stoic-davinci-be1yr4, 19 dec) op +397.479 regels. De twee bestanden die main niet heeft "
    "(data/odds-fallback.json, scripts/oddspapi.py) zijn in augustus afgeschreven en staan ook niet "
    "meer op de tak van 19 december. NIETS GEMERGED, niets hersteld. Let op voor de volgende run: "
    "een --unshallow laat deze telling NIET naar nul zakken.")

zet("stage_min_2_branchaudit", "113_TAKKEN_NUL_TE_MERGEN_inhoud_schoon",
    "1 jan (run A): 113 takken plus main; git fetch origin haalde er 19 nieuwe binnen. Op de inhoud "
    "nagelegd in plaats van op de graaf (punt 2): nul pick-id's, nul kalibratierijen en nul "
    "schaduwrijen op een tak die main niet heeft. Zie stage_min_2_afgeknotte_geschiedenis voor "
    "waarom de graaftelling hier misleidt.")

zet("herijking_fitted_through", "STRUCTUREEL_achter_onveranderd_2026_12_01",
    "1 jan (run A): recalibrate.load_fit().fitted_through staat op 2026-12-01, onveranderd. "
    "calibration.py settle is gedraaid en wikkelde 42 waarnemingen af (11.259 van 11.367 compleet, "
    "108 open); collect voegde er 39 toe over dertien wedstrijden, totaal 11.406. Dat "
    "fitted_through achterloopt is sinds 28 dec vastgelegd als STRUCTUREEL zolang de meetstand "
    "draait: de herijking van par. 1g hoort bij het oude modelspoor, dat niets publiceert, en raakt "
    "my_prob van de schoten-xG-methode niet. LET OP: de eerste settle-aanroep van deze run is door "
    "een timeout van 600 s afgebroken (exit 143) nadat hij die 42 al had weggeschreven; een tweede "
    "aanroep zonder tijdslimiet vond er nul bij. Draai settle voortaan zonder korte timeout.")

zet("cups_grens", "KALENDERGRENS_GAAT_IN_en_zegt_hetzelfde_als_EARLY_START",
    "1 jan (run A): de kalendergrens van par. 'tweede seizoenshelft' (1 jan t/m 30 juni) gaat "
    "vandaag in. cups.filter_runlist geeft NUL competities buiten de lijst, dus alle 22 staan erop. "
    "Feitelijk verandert dat niets: cups.EARLY_START liet de zes bekers sinds 16 december al "
    "meedoen. Het is de eerste dag waarop de gewone regel en de uitzondering hetzelfde zeggen, en "
    "volgend seizoen is de grens weer de enige regel. Geen van de zes speelde in het venster; dat "
    "is GEEN WEDSTRIJD en niet BUITEN DE RUNLIJST.")

zet("prosecheck", "schoon_na_een_correctie_op_lengte",
    "1 jan (run A): prosecheck.py --date 2027-01-01 --run a draait vanaf vandaag op de nieuwe norm "
    "van par. 6h (check_nieuw, NIEUW_BINDS_FROM = 2027-01-01). Eerste meting gaf een melding: de "
    "voorbeschouwing stond op 224 woorden tegen een plafond van 220. Na het inkorten tot 210 woorden "
    "is hij schoon. LET OP bij het schrijven: NIEUW_VERBODEN bevat ook de gedachtestreep, en een "
    "wedstrijdnaam met een kastlijntje ertussen valt daaronder. Schrijf in de prosetekst dus "
    "'Millwall tegen Wolverhampton' en niet de naam met een streepje.")

zet("scheduler", "RUN_A_GEDRAAID_op_1_jan",
    "1 jan (run A): de geplande taak is om 03:07 CET afgegaan en de run is volledig afgerond. Twee "
    "bets, alle stappen van Stage 0 t/m 6 gedaan.")

zet("inzet_een_euro", "BINDT_VANAF_VANDAAG_voor_beide_sporen",
    "1 jan (run A): prijsjacht.eenheid_euro(2027-01-01) geeft 1,0 en meetstand.GELD_VANAF staat op "
    "2027-01-01. Beide bets van deze run staan op EUR 1. Bets uit 2026 houden in het logboek hun "
    "EUR 5 en het dagrapport rekent ze om; de verliesgrens van 50 eenheden is vanaf nu EUR 50 in "
    "plaats van EUR 250.")

json.dump(d, open(P, "w"), indent=1, ensure_ascii=False)
print(f"source-health.json bijgewerkt: {len(S)} bronnen")
