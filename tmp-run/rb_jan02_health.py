"""Stage 6 — data/source-health.json bijwerken met wat Run B van 2 jan 2027 heeft gemeten.
Vereniging, niet overschrijven: oude waarnemingen gaan naar `detail_history` waar dat al zo staat."""
import json, sys
sys.path.insert(0, "/home/user/football")

P = "data/source-health.json"
d = json.load(open(P))
S = d["sources"]
DAG = "2027-01-02"


def zet(naam, status, note=None, **detail):
    e = S.setdefault(naam, {})
    e["status"] = status
    e["last_checked"] = DAG
    if note:
        e["note"] = note
    if detail:
        hist = e.setdefault("detail_history", [])
        if e.get("detail"):
            hist.append(e["detail"])
        e["detail"] = {"datum": DAG, "run": "B", **detail}


zet("fotmob", "http_403_drieendertigste_dag_33_van_33_ids",
    detail_run_b_2_jan_2027=("idcheck.py: 33 van de 33 id's geeft HTTP 403 op /api/data/leagues, "
                             "voor 2025/2026 en 2025. Afsluitcode 1, maar de oorzaak is de "
                             "bronstoring en geen fout id."))
zet("the_odds_api", "ok",
    detail_run_b_2_jan_2027=("api_check: 30 actieve competities, 26 van 36 repo-sportkeys actief. "
                             "3 bulk-aanroepen (h2h+spreads+totals, eu) = 9 credits; stand 19.922. "
                             "De /events-route (12 sportkeys, 0 credits) bevestigde alle negen duels "
                             "en gaf voor elke stille competitie een hervattingsdatum."))
zet("footballdata_couk", "ok_negen_van_negen_met_schoten",
    detail_run_b_2_jan_2027=("Segunda Division (SP2), English League One (E2) en English League Two "
                             "(E3): alle drie met schoten. Negen van negen duels kregen een "
                             "schoten-xG-kans en een splitskans, na de naamkoppeling hieronder."))
zet("espn_site_api", "ok_vijftien_van_zeventien_codes",
    detail_run_b_2_jan_2027=("negen duels in het venster over vijftien werkende codes; cro.1 en "
                             "hun.1 geven voor de vijfde dag HTTP 400."))
zet("betexplorer", "ok_vijf_van_vijf_paginas_leven",
    detail_run_b_2_jan_2027=("de vijf competities zonder sportkey: alle vijf HTTP 200 met samen 176 "
                             "gedateerde cellen en nul op de rundag."))
zet("pinnacle_vergelijking", "ok_negen_van_negen",
    detail_run_b_2_jan_2027=("marge 3,38% tot 4,58%. Gemiddelde maximale afwijking van de "
                             "schoten-xG tegenover de de-vigde Pinnacle-1X2: 6,52 pp over negen "
                             "duels. Grootste: Stockport County - Burton Albion, +15,44 pp, waar "
                             "het model de favoriet 59,4% geeft tegen 74,8% bij Pinnacle."))
zet("understat", "niet_gemeten_geen_comp_van_deze_runlijst")
zet("api_football", "niet_gezet", note="Besluit van de gebruiker, 27 sep 2026. Geen actiepunt.")

zet("teamnames_reserveteams_segunda", "ALIASSEN_TOEGEVOEGD_sociedad_b_en_celta_b",
    detail_run_b_2_jan_2027=("Eibar - Real Sociedad II viel eerst uit de meting met 'ploeg niet "
                             "gevonden'. football-data.co.uk schrijft het tweede elftal als "
                             "'Sociedad B'; difflib komt op 0,692 tegen de grens van 0,75 in "
                             "meetstand.resolve. Vier aliassen toegevoegd (beide richtingen) voor "
                             "Sociedad B en Celta B. Daarna negen van negen duels met een kans, "
                             "tegen acht van negen ervoor. Celta B is meegenomen zonder dat hij een "
                             "duel kostte: zelfde vorm, zelfde competitie, dit seizoen."))
zet("betexplorer_fixtures_nul_rijen_zonder_odds", "GEMETEN_de_nul_komt_van_de_parser_niet_van_de_bron",
    detail_run_b_2_jan_2027=("fetch_league_fixtures gaf nul RIJEN voor CZE, CRO en HUN terwijl die "
                             "pagina's leven (161/157/155 kB, HTTP 200, met 49/20/30 gedateerde "
                             "cellen). Die functie geeft rijen met 1X2-odds terug en deze drie "
                             "hervatten pas op 19 en 30 januari. De datumcellen zijn rechtstreeks "
                             "gelezen (tmp-run/rb_jan02_bx2.py) en geven hetzelfde antwoord. Telt, "
                             "want voor CRO en HUN is BetExplorer de ENIGE werkende bron."))
zet("stage_min_2_ondiepe_kloon", "ONDIEP_tweede_dag_op_rij_en_na_unshallow_nul_takken",
    detail_run_b_2_jan_2027=("--is-shallow-repository gaf true, .git/shallow telde twee regels en "
                             "de wortel van main stond als (grafted) op 17ce0b3. Voor het "
                             "unshallowen: 110 van 111 takken met 27 tot 884 'eigen' commits en 52 "
                             "commits op main. Na git fetch --unshallow: 0 van 111, 953 commits, "
                             "wortel a2ed560 van 8 augustus. Doe het unshallowen onvoorwaardelijk "
                             "en voor de telling; 31 dec was de kloon NIET ondiep, 1 en 2 jan wel."))
zet("stage_min_2_branchaudit", "111_TAKKEN_NUL_TE_MERGEN_inhoud_schoon",
    detail_run_b_2_jan_2027=("alle vijf logboeken per record over 111 takken: picks (659), "
                             "context-log (2876), calibration (11.520) en coverage (535) VOLLEDIG. "
                             "shadow mist vier rijen en die zijn MET OPZET niet aangevuld: de vier "
                             "dubbeltellingen van 3 okt die op 7 nov zijn verwijderd; main draagt ze "
                             "onder de -p8-0-suffix. source-health mist 203 bladpaden, allemaal "
                             "verouderde veldnamen uit een oktoberschema (sources.*.checked/notes/"
                             "role/detail_history) - de takversie is ouder en armer. "
                             "meta.py integriteit meldt geen enkele dubbele rij."))
zet("meetstand", "DAG_27_een_meetrij_en_die_is_een_bet",
    detail_run_b_2_jan_2027=("negen duels, 109 selecties in de koersband, EEN boven de lat van 12,0 "
                             "pp: Burton Albion +1.5 @2,0388 (Matchbook, na 2% commissie) op "
                             "+15,91 pp. MAX_METEN_PER_RUN bindt niet; geen schaduwrij over."))
zet("meetrij_tegen_pinnacle", "SAMENVAL_de_enige_meetrij_is_de_grootste_afwijking_van_de_dag",
    detail_run_b_2_jan_2027=("Stockport County - Burton Albion is met +15,44 pp de grootste "
                             "afwijking van Pinnacle van de negen duels, en de afwijking wijst de "
                             "kant op waar par. 6e de methode scheef meet: model 59,4% tegen "
                             "Pinnacle 74,8% op de thuiszege, en de bet staat op een handicap aan de "
                             "zwakkere kant. Run A zag vanochtend hetzelfde op al zijn acht "
                             "meetrijen. Geen reden om de bet tegen te houden (poort 8 hoort met "
                             "opzet niet bij de vier regels), wel om hem als High risico te lezen."))
zet("kalibratie_arm_schoten_xg", "LOOPT_VERDER_VAN_NUL_plus_2_71_min_5_52",
    detail_run_b_2_jan_2027=("over 11.568 uitkomsten staat de meetstandarm op +2,71 pp op longshots "
                             "en -5,52 pp op favorieten, tegen +2,49 / -5,11 op 28 dec en +2,69 / "
                             "-5,49 bij Run A van vanochtend. De scheefste arm van alle vier. De 27 "
                             "rijen van vandaag zijn 27 van 11.568: geen grond om iets te verzetten "
                             "(par. 6d, par. 1g)."))
zet("prijsjacht", "TWEE_SIGNALEN_van_negen_duels_allebei_Segunda_allebei_1X2",
    detail_run_b_2_jan_2027=("40 Unibet NL-uitkomsten met een eerlijke prijs ernaast over acht van "
                             "de negen duels (Eibar - Real Sociedad II heeft geen Unibet NL). Twee "
                             "boven de lat van 2,0%: gelijkspel Granada - Almeria @3,30 (+6,57%) en "
                             "Sabadell uit bij Girona @4,50 (+5,35%). Allebei een bet; BETS_PER_RUN "
                             "bindt niet. De derde staat op +0,76%, de laagste op -20,76%. In de "
                             "twee Engelse divisies komt geen enkele prijs boven eerlijk."))
zet("prijsjacht_stand", "PLUS_1_40u_over_twintig_en_20_van_de_30_slotkoersen",
    detail_run_b_2_jan_2027=("prijsjacht: 25 picks, 5 open, 20 afgewikkeld, +1,40u (+7,0%). CLV over "
                             "20 slotkoersen +2,3% (t = +0,99). Nog onder de 30 van regel 18, dus de "
                             "stop-en-doorgaanvraag komt nog niet. Verliesgrens -50 eenheden niet in "
                             "zicht. Analyse: 6 picks, 4 open, 1 void, 1 gewonnen (+1,12u)."))
zet("meetstand_papieren_reeks", "GESLOTEN_42_rijen_groeit_niet",
    detail_run_b_2_jan_2027=("schaduwreeks 48 gemarkeerde rijen, -1,8% (t = -1,64); schoten_xg 42 "
                             "rijen op -1,2%. Gesloten per 1 januari; wat erbij komt gaat via "
                             "picks.jsonl."))
zet("margelogboeken_zonder_fotmob", "LETTERLIJK_IDENTIEK_aan_1_jan_vierde_dag_op_rij",
    detail_run_b_2_jan_2027=("margins.py stats en goalbias geven exact dezelfde 2602 wedstrijden van "
                             "25 aug t/m 1 dec 2026 met dezelfde cijfers tot op de decimaal, nu vier "
                             "dagen op rij. Ze lezen de lambdas van de gewone xG-methode en die "
                             "heeft sinds 2 dec geen invoer. 232 wedstrijden overgeslagen zonder "
                             "bruikbare eindstand. Beide scripts hebben meer dan 600 seconden nodig "
                             "doordat ze op de Fotmob-403 blijven wachten; margins.py stats liep op "
                             "de eerste poging in een limiet van 600 s en calibration.py settle in "
                             "een van 900 s. Geef ze ruimer de tijd."))
zet("herijking_fitted_through", "STRUCTUREEL_achter_onveranderd_2026_12_01",
    detail_run_b_2_jan_2027=("load_fit(): 9564 gevallen t/m 2026-12-01, a = 1,0288, b = 0,0186. "
                             "calibration.py settle is gedraaid en wikkelde 0 van de 219 open rijen "
                             "af: hij haalt zijn uitslagen via Fotmob."))
zet("contextlogboek_dekking", "helling_tweede_keer_op_de_grens_t_min_1_97",
    detail_run_b_2_jan_2027=("0 nieuwe wedstrijden (geen contextblok zonder Fotmob); logboek op "
                             "2876, waarvan 2870 afgewikkeld. Model t = -1,97 (helling -11,2 pp per "
                             "eenheid), markt t = -1,62. Zelfde stand als gisteren."))
zet("scheduler", "RUN_B_GEDRAAID_op_2_jan",
    detail_run_b_2_jan_2027="gestart 03:07 UTC / 04:07 NL, geen hervatting (resumed_count 0).")
zet("run_state_artifactlink", "VASTGELEGD_voor_run_b",
    detail_run_b_2_jan_2027=("https://claude.ai/artifact/6fyWWbpfKCPxk32PvhNDxG staat in "
                             "data/run-state/2027-01-02-run-b.json onder `artifact`."))
zet("prosecheck", "schoon_na_vier_inkortingen",
    detail_run_b_2_jan_2027=("de voorbeschouwing stond eerst op 269 woorden (max 220), todo 1 op 76 "
                             "(max 50) en twee bevindingen net boven de 60. Na inkorten meldt het "
                             "script 'alles binnen de norm'."))

d["last_run_run_b"] = {
    "datum": DAG, "run": "B", "bets": 3,
    "duels_in_venster": 9, "doorgerekend": 9,
    "meetrijen": 1, "gemarkeerd": 0, "analysebets": 1,
    "prijsjachtsignalen": 2, "prijsbets": 2,
    "credits": {"uitgegeven": 9, "verspild": 0, "over": 19922},
    "samenvatting": ("Negen duels in het inzetvenster (Segunda Division 4, League One 3, League Two "
                     "2), alle negen doorgerekend op schoten-xG. Een analysebet (Burton Albion +1.5 "
                     "@2,0388 netto bij Matchbook, +15,91 pp) en twee prijsbets (gelijkspel Granada "
                     "- Almeria @3,30 en Sabadell uit bij Girona @4,50). Inzet EUR 1 per bet."),
    "bronnen_eens": ("ESPN 9 van 9 over vijftien werkende codes, The Odds API /events 9 van 9 over "
                     "twaalf sportkeys, BetExplorer nul op de rundag over de vijf zonder sportkey. "
                     "Geen duel dat de ander mist. cro.1 en hun.1 geven bij ESPN HTTP 400, dus daar "
                     "is BetExplorer de enige bron."),
    "branch": ("De kloon was ONDIEP; na --unshallow telden 0 van de 111 takken eigen commits en is "
               "alle inhoud per record nagelopen. HEAD stond gelijk aan origin/main; gepusht naar "
               "main volgens par. 6a."),
    "afgewikkeld": ("niets — de zes openstaande picks en vijf schaduwrijen zijn van Run A van "
                    "vanochtend en trappen vanmiddag en vanavond pas af. 0 slotkoersen vast te "
                    "leggen."),
    "bevinding": ("Twee dingen. Eerst: een tweede elftal viel bijna stil uit de meting. Eibar - Real "
                  "Sociedad II kwam niet door de naamkoppeling omdat football-data.co.uk dat elftal "
                  "'Sociedad B' noemt (difflib 0,692 tegen de grens van 0,75); na vier aliassen "
                  "rekenen negen van negen duels door in plaats van acht. Celta B is meegenomen "
                  "voordat hij een duel kostte. Tweede: de enige selectie die de meetlat haalt staat "
                  "op de wedstrijd met de grootste afwijking van Pinnacle van de dag (+15,44 pp) en "
                  "aan de zwakkere kant van een duidelijke favoriet - precies de vorm die het "
                  "kalibratielogboek op de meetstandarm meet (+2,71 pp op longshots, -5,52 pp op "
                  "favorieten over 11.568 uitkomsten). Dezelfde samenval als bij Run A vanochtend."),
}
d["updated"] = DAG
json.dump(d, open(P, "w"), indent=1, ensure_ascii=False)
print("source-health.json bijgewerkt;", len(S), "bronnen")
