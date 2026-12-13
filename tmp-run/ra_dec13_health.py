"""Stage 3 slot — `data/source-health.json` bijwerken met wat DEZE run gemeten heeft."""
import json
from datetime import datetime, timezone

P = "data/source-health.json"
h = json.load(open(P))
S = h["sources"]
NU = datetime.now(timezone.utc).isoformat()
D = "2026-12-13"


def zet(naam, status, detail, **extra):
    s = S.setdefault(naam, {})
    s["status"] = status
    s["last_checked"] = D
    oud = s.get("detail")
    if isinstance(oud, dict):
        s["detail_eerdere_vorm"] = oud
        oud = None
    s["detail"] = (str(oud) + " || " + detail) if oud else detail
    s.update(extra)


zet("the_odds_api", "ok",
    "13 dec (run A): api_check.py meldt 38 actieve voetbalcompetities en 30 van de 34 sportkeys "
    "van de repo actief. Quota 9218 over, 10.782 gebruikt deze maand. /events voor 16 "
    "competities kostte 0 credits en gaf 41 duels in het inzetvenster; 11 bulk-aanroepen "
    "(h2h+spreads+totals) kostten 33 credits en 18 slotkoers-aanroepen 168. NIET ACTIEF vandaag: "
    "Allsvenskan, DFB Pokal, Danish Superliga, Serie A (BRA) - alle vier buiten hun seizoen of "
    "buiten de runlijst, geen storing. Geen sleutel afgewezen.",
    role="odds")

zet("fotmob", "http_401_twaalfde_meting",
    "13 dec (run A): opnieuw HTTP 401, zelf gemeten op twee routes via de repo-module - "
    "fotmob.fetch_fixtures(2026-12-12) en fetch_league_stats(47, '2026/2027'). Onveranderd "
    "sinds 2 dec. Geen xG, geen context, geen uitslagen, geen fixtures.",
    role="xG, splits, fixtures, context, uitslagen")

zet("footballdata_couk", "ok_maar_LOOPT_ACHTER_5_tot_9_dec",
    "13 dec (run A): werkt, maar loopt per competitie vijf tot negen dagen achter en kon daarom "
    "GEEN van de negentien openstaande schaduwrijen van 12 dec afwikkelen. Laatste datum per "
    "competitie: 5 dec (League One, League Two), 6 dec (PL, Bundesliga, Ligue 1, Eredivisie), "
    "7 dec (Super Lig, La Liga, Primeira Liga, Serie A, Griekenland), 9 dec (Championship, "
    "Serie B). Gisteren wikkelde deze bron de rijen van 9 dec nog wel af; het gat loopt dus mee "
    "met de weekenddagen. Levert verder onveranderd de schoten waarop de meetstand rekent, voor "
    "elf van de twaalf competities met wedstrijden - niet voor Polen.",
    role="uitslagen, schoten, splits")

zet("espn_site_api", "ok_VANDAAG_VOOR_HET_EERST_GEBRUIKT_als_uitslagbron",
    "13 dec (run A): van gemeten-maar-ongebruikt naar werkelijk gebruikt, en het was de ENIGE "
    "bron die de uitslagen van 12 dec gaf - Fotmob geeft 401 en football-data.co.uk liep achter. "
    "site.api.espn.com/apis/site/v2/sports/soccer/{code}/scoreboard?dates=20261212 over 33 "
    "competitiecodes: 30 antwoordden met samen 93 duels, por.2 en pol.1 geven HTTP 400 (die "
    "codes bestaan niet in deze vorm) en den.1 gaf 0 duels (Denemarken speelde niet). Alle "
    "negentien openstaande rijen eenduidig gekoppeld, zwakste koppelscore 0,667 (FC Cologne - RB "
    "Leipzig), alle negentien op status FT. Nul credits. Niet per competitie gezocht maar over "
    "een index van alle codes, omdat het competitielabel van een meetrij van de sportkey van The "
    "Odds API komt en voor vier duels niet de werkelijke divisie is. Ongedocumenteerd en zonder "
    "contract: dit is geen bron om op te leunen, wel een werkende derde route.",
    role="uitslagen (nieuw), fixtures, boxscore")

zet("betexplorer", "ok_en_41_van_41_bevestigd",
    "13 dec (run A): alle 16 competitiepagina's gevuld (6 tot 26 rijen). Tweede dag op rij dat "
    "BetExplorer en The Odds API /events exact dezelfde daglijst geven: 41 van 41 duels door "
    "beide bronnen bevestigd en geen duel dat de een heeft en de ander niet. Dat lukte na zeven "
    "handmatige naamkoppelingen, waarvan drie nieuw (Brighton / Brighton and Hove Albion, Royale "
    "Union SG / Union Saint-Gilloise, Vitoria Guimaraes / Vitoria SC). Zonder die drie leek het "
    "op 28 duels die /events miste; na fuzzy nameting waren het nul.",
    role="1X2-marktgemiddelde, tweede fixturebron")

zet("teamnames_football_data", "VIER_ALIASSEN_BIJ_en_dat_kostte_vier_duels",
    "13 dec (run A): vier ploegnamen koppelden niet aan de football-data.co.uk-tabel, en onder "
    "de meetstand is dat de enige kansbron - dus geen kans, geen prijs en geen regel, met de "
    "melding 'ploeg niet gevonden' die niet te onderscheiden is van een competitie die de bron "
    "niet dekt. Atletico Madrid tegen 'Ath Madrid' (afkorting), Vitoria SC tegen 'Guimaraes' "
    "(elke bron een andere helft van de clubnaam), Union Saint-Gilloise tegen 'St. Gilloise' en "
    "Basaksehir tegen 'Buyuksehyr' (naam van voor de omdoping). Alle vier in beide richtingen "
    "aan teamnames.ALIASES toegevoegd. Na de aanvulling 38 van de 41 duels door de "
    "schoten-xG-methode in plaats van 34, en 41 van 41 door de splitsmethode in plaats van 37. "
    "Zesde keer dit najaar dat deze stille faalvorm iets kost.",
    role="naamkoppeling")

zet("meetstand", "ZEVEN_MEETRIJEN_en_ZES_op_een_kant_die_poort_8_zou_blokkeren",
    "13 dec (run A, zevende dag): 41 duels in het venster, 38 doorgerekend, 522 selecties in de "
    "koersband, 15 boven de lat van 12,0 pp in 7 duels, dus zeven meetrijen; de vijf hoogste "
    "gemarkeerd voor een slotkoers. Niets in picks.jsonl. Schaduwlogboek telt nu 29 "
    "meetstandrijen (0 op 7 dec, 2 op 8 dec, 1 op 9 dec, geen run op 10-11 dec, 19 op 12 dec, 7 "
    "vandaag); 22 afgewikkeld op 50,0% en +9,1%, onder de dertig van par. 6d en dus niet te "
    "lezen.",
    role="regime sinds 7 dec 2026")

zet("meetstand_poort_8_naast_de_lat", "ZES_VAN_ZEVEN_zouden_zijn_geblokkeerd",
    "13 dec (run A): de bevinding van vandaag. sides.check op het 1X2-marktgemiddelde zet zes "
    "van de zeven meetrijen op een underdog-kant ONDER UNDERDOG_FLOOR (0,35), en drie daarvan "
    "onder de zeven procent: Osasuna +2.5 bij Real Madrid (5,2%), Estrela +2.25 bij Porto "
    "(5,8%), Telstar +2.5 bij PSV (6,3%), Coventry of gelijk (24,5%), Werder of gelijk (25,9%) "
    "en Nacional bij Casa Pia (28,9%). De zevende is Fenerbahce - Trabzonspor, een "
    "doelpuntenmarkt zonder kant. Gisteren drie van zeven; over beide dagen negen van negentien. "
    "DRIE onafhankelijke metingen wijzen dezelfde kant op: (1) elk van de zes wijkt 10 tot 20 pp "
    "van Pinnacle af en alle zes in dezelfde richting (de sterkere ploeg te weinig kans), (2) de "
    "schoten-xG-arm van het kalibratielogboek staat op +2,09 pp op longshots en -4,38 pp op "
    "favorieten over 477 waarnemingen, (3) van de negentien rijen van gisteren stonden er "
    "dertien op de mindere kant en die gaven vijf winnaars (38%) tegen vier uit zes voor de rest. "
    "NIET de oorzaak: de vormfout van par. 6f, want 'favoriet wint met 3 of meer' staat op "
    "+0,0 pp over 499 duels met een duidelijke favoriet. Niets aangepast - par. 3 Meetstand punt "
    "4 en par. 1e verbieden dat.",
    role="meting, geen poort")

zet("margelogboek", "LEESBAAR_en_de_margefout_van_6f_is_NIET_MEER_MEETBAAR",
    "13 dec (run A): 2028 duels met een eindstand van de 2834 met een lambdapaar. Geen enkele "
    "cel boven twee standaardfouten, en 'favoriet wint met 3 of meer' staat op +0,0 pp "
    "(voorspeld 23,8% / werkelijk 23,8%) over 499 duels met lambda-ratio >= 1.8. Op --since "
    "2026-09-20 (375 duels met favoriet) -0,3 pp. De fout waarop par. 6f de underdog-handicap "
    "verklaarde, is op de Fotmob-xG-lambdas dus niet meer aan te wijzen. Dat is van belang voor "
    "de bevinding van vandaag: het patroon komt niet uit het scoregrid maar uit de "
    "schoten-xG-benadering, een andere populatie.",
    role="controle op de vorm van de uitslag")

zet("kalibratie_arm_schoten_xg", "477_waarnemingen_en_de_SCHEEFSTE_arm_op_Understat_na",
    "13 dec (run A): de arm stond op 9 dec op achttien waarnemingen en was onleesbaar; nu 477 "
    "over vijf dagen (7, 8, 9, 12 en 13 dec). Longshots +2,09 pp, middenmoot +0,05, favorieten "
    "-4,38 pp. Schever dan de gewone xG-methode (+1,70 / -3,39) en de splitsmethode (+1,66 / "
    "-3,62); alleen Understat (+3,11 / -6,02) staat schever. 477 is geen 3380, maar het is de "
    "eerste stand van deze arm met enige grond, en ze verklaart waarom de meetstand op de "
    "underdog-kant uitkomt.",
    role="diagnose van de meetstandmethode")

zet("herijking_fitted_through", "STRUCTUREEL_achter_derde_run_op_rij_bevestigd",
    "13 dec (run A): recalibrate.load_fit().fitted_through staat op 2026-12-01 tegen een vorige "
    "rundag van 12 dec. calibration.py settle is gedraaid en wikkelde 0 van de 303 openstaande "
    "waarnemingen af: de uitslagen van na 1 dec zijn via Fotmob niet te halen en "
    "football-data.co.uk loopt achter. Geen overgeslagen stap maar het gevolg van de meetstand "
    "plus de bronstoring, nu door drie runs op rij zo vastgesteld.",
    role="controlegetal par. 6b-5c")

zet("stage_min_2_branchaudit", "106_takken_main_is_superset_nul_te_mergen",
    "13 dec (run A): kloon kwam NIET ondiep binnen, dus geen vals alarm. HEAD gelijk aan "
    "origin/main. merge-base is voor alle 106 takken leeg omdat de geschiedenis van main op enig "
    "moment opnieuw is opgezet (54 commits); de commitgraaf zegt hier dus niets en er is per "
    "record op de inhoud vergeleken. picks (631), context-log (2876), calibration (10349) en "
    "coverage (535) VOLLEDIG. shadow mist 4 rijen: de bewust verwijderde dubbeltellingen van "
    "3 okt in de kale vorm, NIET aangevuld (par. 3 Stage -2 noemt ze met naam; nagerekend dat de "
    "bewaarde -p8-0-rij dezelfde koers, kans, edge en eindstand draagt en alleen in settled_at "
    "verschilt). source-health mist 67 bladpaden: 50 in de last_run-blokken die elke run worden "
    "overschreven, 8 van de dict-naar-string-migratie van `detail` waarvan de oude vorm onder "
    "detail_eerdere_vorm bewaard staat, en 9 voor sources.oddspapi (besluit 30 aug 2026). "
    "Niets verloren, niets te mergen, run staat op main.",
    role="controle")

zet("prosecheck", "EERSTE_RUN_ONDER_DE_NIEUWE_NORM_alles_binnen",
    "13 dec (run A): de norm van 12 dec bindt vanaf vandaag en is gehaald zonder knijpen. 1215 "
    "woorden van de 1400, nul em-dashes van de zes, nul vetgedrukte stukken van de acht, en "
    "elke sectie onder zijn eigen plafond. Twee tells gemeld (een 'precies'-stopwoord in "
    "settled_note en een nadruk-fragment in finding[2]), beide binnen de grens van een per "
    "sectie. Geen voorbeschouwingen, want nul bets - en dat is nu juist het geval waarin het "
    "script tot 12 dec niets meette.",
    role="hulpmiddel, geen poort")

h["updated"] = NU
h["last_run_run_a"] = {
    "run": "A", "date": D, "at": NU,
    "matches_in_window": 41, "analysed": 38,
    "truncated": 0,
    "qualified_not_published": 0,
    "samenvatting": (
        "Meetstand, zevende dag. 41 duels in het inzetvenster (41 van 41 bevestigd door beide "
        "fixturebronnen), 38 doorgerekend, 522 selecties in de koersband, 15 boven de lat van "
        "12,0 pp in 7 duels. Nul bets - de meetstand publiceert niets. Zeven meetrijen naar het "
        "schaduwlogboek, de vijf hoogste gemarkeerd voor een slotkoers. Negentien openstaande "
        "rijen van 12 dec afgewikkeld (9 gewonnen, 10 verloren, twee halve uitkomsten), waarvoor "
        "een derde uitslagbron nodig was. Vier aliassen toegevoegd die vier duels terughaalden. "
        "201 credits, 9.017 over."),
    "note": ("Bevinding: zes van de zeven meetrijen staan op een kant die poort 8 zou blokkeren, "
             "drie ervan onder zeven procent marktkans, en drie onafhankelijke metingen wijzen "
             "dezelfde kant op. Niets aangepast."),
    "sources_deze_run": {
        "the_odds_api": "ok", "fotmob": "HTTP 401 (twaalfde meting)",
        "betexplorer": "ok, 41 van 41 bevestigd",
        "footballdata_couk": "ok maar 5-9 dagen achter",
        "espn_site_api": "ok, vandaag voor het eerst als uitslagbron gebruikt",
        "pinnacle_via_odds_api": "ok, alle 38 duels",
        "understat": "niet opgevraagd (meetstand rekent niet met die methode)",
    },
}
json.dump(h, open(P, "w"), indent=1, ensure_ascii=False)
print("source-health.json bijgewerkt;", len(S), "bronnen")
