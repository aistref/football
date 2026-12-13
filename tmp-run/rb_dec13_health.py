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
    "13 dec (run B): api_check.py meldt 38 actieve voetbalcompetities en 30 van de 34 sportkeys "
    "van de repo actief. Quota 9017 over, 10.983 gebruikt deze maand. /events voor 12 van de 17 "
    "competities van de runlijst kostte 0 credits en gaf 30 duels in het inzetvenster; 4 "
    "bulk-aanroepen (h2h+spreads+totals) kostten 12 credits. VIJF competities van deze runlijst "
    "hebben geen sportkey (CZE, CRO, HUN, ROU, KKD) - daar is BetExplorer de enige bron, "
    "onveranderd sinds augustus en geen storing. NIET ACTIEF vandaag: Allsvenskan en Serie A "
    "(BRA) (beide buiten hun kalenderjaarseizoen), DFB Pokal en Danish Superliga (niet op deze "
    "runlijst).",
    role="odds")

zet("fotmob", "http_401_dertiende_dag",
    "13 dec (run B): dertiende dag op rij HTTP 401, zelf gemeten op drie routes - api_check.py, "
    "idcheck.py (alle 33 competitie-id's, beide seizoensnotaties) en shadow.py open "
    "(api/data/matches voor 12 en 13 dec). Ongewijzigd. Geen xG, geen context, geen uitslagen, "
    "geen fixtures.",
    role="xG, splits, fixtures, context, uitslagen")

zet("idcheck_onder_fotmob_401", "EXIT_1_maar_de_oorzaak_is_de_bronstoring_en_geen_fout_id",
    "13 dec (run B): onveranderd. Afsluitcode 1 met '33 van de 33 id's levert geen bruikbare "
    "stand', en elke regel is 'FotmobError: HTTP 401'. De regel in §run-b.md die afsluitcode 1 "
    "een blokkade noemt, is geschreven voor EEN competitie die stil uit de runlijst verdwijnt "
    "door een fout id. Hier vallen alle 33 om met dezelfde HTTP-code: de bekende bronstoring, "
    "geen nieuw fout id. De controle draait elke run zodat de eerste run na het herstel hem wel "
    "kan lezen.",
    role="controle §run-b.md")

zet("footballdata_couk", "ok_vier_van_de_zeventien_competities_speelden_vandaag_met_schoten",
    "13 dec (run B): de bron is de enige kansinput onder de meetstand. Schoten (de invoer van "
    "meetstand.xg_proxy_probs) zitten alleen in de mmz4281-divisies; van de zeventien "
    "competities van Run B zijn dat er ZES (G1, SP2, I2, D2, E2, E3), en daarvan speelden er "
    "vandaag VIER: Greek Super League 3, Segunda Division 5, Serie B 5 en 2. Bundesliga 3 = 16 "
    "van de 39 duels. English League One en Two hadden geen duel in het venster. Acht competities "
    "zitten in een extra bestand zonder schotenkolommen (vandaag: Eliteserien 8, Swiss Super "
    "League 3, Austrian Bundesliga 3, Romanian SuperLiga 2 = 16 duels): daar werkt alleen de "
    "splitsmethode, en die selecteert onder de meetstand niet. Zeven duels in drie competities "
    "dekt de bron helemaal niet (CZE 3, CRO 2, HUN 2) - §3 Meetstand punt 2 noemt die met naam.",
    role="prob (schoten alleen in de mmz4281-divisies)")

zet("betexplorer", "ok_en_NEGEN_DUELS_DIE_ALLEEN_HIER_STAAN",
    "13 dec (run B): alle 17 competitieslugs gaven 200. Waar The Odds API /events een competitie "
    "dekt, zijn de twee bronnen het volledig eens (30 van 30), en alle 39 duels zijn aan een "
    "BetExplorer-rij met 1X2-marktgemiddelde gekoppeld. BetExplorer draagt vandaag NEGEN duels "
    "die /events niet kan hebben, omdat vijf competities van deze runlijst geen sportkey hebben: "
    "Czech First League 3, Croatian HNL 2, Hungarian NB I 2, Romanian SuperLiga 2 (KKD speelde "
    "niet). Dat bracht de dagomvang van 30 naar 39.",
    role="odds + fixtures")

zet("betexplorer_today_is_de_kalenderdag_niet_het_inzetvenster", "REM_TOEGEVOEGD_13_dec_2026",
    "13 dec (run B): de terugvalroute die BetExplorer-fixtures bijschrijft voor competities "
    "zonder sportkey filterde op het label 'Today', en dat is de KALENDERDAG terwijl het "
    "inzetvenster van 08:00 NL tot 08:00 NL loopt (§3 Stage 1, runwindow). Gevolg vandaag: "
    "Vancouver Whitecaps - St. Louis City (MLS, 'Today 03:00', bij The Odds API "
    "2026-12-13T02:15Z = 03:15 NL) kwam in de daglijst van 13 december terecht, terwijl Run B "
    "van 12 december dat duel al in zijn venster had en in zijn rapport heeft staan. Zonder rem "
    "staat hetzelfde duel in twee runrapporten; dat is de spiegel van de fout van 24 september "
    "2026, toen een MLS-duel buiten elke run viel. De rem (aftrap voor 08:00 NL = van de run van "
    "gisteren) zit nu in de merge-stap en meldt elke overgeslagen rij met naam.",
    role="fixtures §3 Stage 1")

zet("teamnames_sporting_gijon", "ALIAS_TOEGEVOEGD_sporting_gijon_naar_sp_gijon",
    "13 dec (run B): 'Sporting Gijon' uit de daglijst van The Odds API koppelde niet aan 'Sp "
    "Gijon' in de football-data-tabel van de Segunda Division. {sporting, gijon} tegen {sp, "
    "gijon} is in geen van beide richtingen een deelverzameling, is_abbreviation eist een "
    "voorvoegsel op woordniveau, en difflib blijft op 0,727 tegen de grens van 0,75 in "
    "meetstand.resolve. Gevolg zonder alias: SD Eibar - Sporting Gijon viel uit de meting met "
    "'ploeg niet gevonden', en dat is onder de meetstand niet te onderscheiden van een "
    "competitie die de bron werkelijk niet dekt - terwijl Segunda Division juist wel schoten "
    "heeft. Met de alias werden het 16 doorgerekende duels in plaats van 15.",
    role="koppeling daglijst -> football-data-stand")

zet("meetstand", "DRIE_MEETRIJEN",
    "13 dec (run B, zevende dag): 39 duels in het venster, 16 doorgerekend, 199 selecties in de "
    "koersband, 5 boven de lat van 12,0 pp in 3 duels. Regel 4 houdt daar 3 meetrijen van over; "
    "alle drie passen binnen MAX_METEN_PER_RUN (5) en zijn gemarkeerd voor een slotkoers. Run B "
    "gaf op 7, 8, 9 en 12 dec 0, 1, 1 en 7 rijen (10 en 11 dec niet gedraaid); het verschil met "
    "gisteren is de dagomvang (16 doorgerekende duels tegen 39) en niet de lat. De meetreeks "
    "staat na vandaag op 22 afgewikkelde rijen (11 gewonnen, +9,1%) en 10 open rijen, waarvan 7 "
    "van Run A van vandaag.",
    role="meetreeks §3")

zet("pinnacle_vergelijking", "DE_LAT_SELECTEERT_DE_GROOTSTE_ONEENIGHEID_drie_van_drie_boven_13_pp",
    "13 dec (run B): over alle 16 doorgerekende duels ligt de schoten-xG-methode bij 9 van de 16 "
    "binnen 6 pp van Pinnacle's de-vigde thuiskans, en de mediane GROOTSTE afwijking over de drie "
    "1X2-uitkomsten is 8,2 pp. Maar de drie duels die de lat halen liggen alle drie bij de "
    "uitersten: 17,4 pp (Cremonese - Carrarese), 16,1 pp (Mallorca - Burgos) en 13,9 pp (VfL "
    "Osnabruck - St. Pauli) - de top drie van de hele dag, in die orde. Dat is dezelfde vorm als "
    "de waarschuwing van §1g (de grootste geclaimde edge is de grootste modelfout), nu "
    "rechtstreeks tegen de scherpste bookmaker in plaats van tegen uitkomsten. Twee dagen eerder "
    "vond Run B een meetrij op 6,7 pp; vandaag is er geen enkele onder 13. Tien rijen over twee "
    "runs; §3 Meetstand punt 8 eist er ~30. Geen besluit aan verbonden.",
    role="stap 2 van Stage 5 (§3) — vergelijking, geen kansbron")

zet("meetstand_methodes_oneens", "TWEE_VAN_DRIE_EENS",
    "13 dec (run B): van de drie meetrijen wijst de splitsmethode er op TWEE dezelfde kant op "
    "(Carrarese +0.25 op +19,57 pp, Osnabruck of gelijkspel op +5,19 pp) en staat ze er op EEN "
    "fors tegenover (Mallorca - Burgos CF, Burgos +0,75: -13,64 pp, terwijl de "
    "schoten-xG-methode daar +14,56 pp geeft). Poort 5 zou dus EEN van de drie rijen hebben "
    "tegengehouden, tegen een van zeven gisteren en zeven van twaalf bij Run A op 12 dec. "
    "Noteren, niet handelen (§6d).",
    role="meting onder §3 Meetstand punt 2")

zet("meetstand_poort_8_naast_de_lat", "DRIE_VAN_DRIE_zouden_zijn_geblokkeerd",
    "13 dec (run B): poort 8 (underdog-kant onder UNDERDOG_FLOOR = 0,35) staat buiten de vier "
    "regels van de meetstand en bindt dus niet, maar is nagelopen op het 1X2-marktgemiddelde van "
    "BetExplorer zoals §1a punt 2 voorschrijft. Hij zou ALLE DRIE de meetrijen hebben "
    "tegengehouden: Carrarese (de markt geeft die ploeg 26,7%), Burgos CF (17,1%) en VfL "
    "Osnabruck (27,5%). Run A vond vandaag zes van zeven, dus samen negen van de tien meetrijen "
    "van 13 december. Gisteren was dat voor Run B drie van zeven en voor Run A drie van zeven. "
    "Tien gevallen op een dag is geen reeks (§6d eist ~30) en er is geen parameter aangeraakt.",
    role="meting §1e naast de meetstand")

zet("herijking_fitted_through", "STRUCTUREEL_achter_onder_de_meetstand_ongewijzigd",
    "13 dec (run B): bevestigd en ongewijzigd. `calibration.py collect` voegde 48 waarnemingen "
    "toe (16 wedstrijden) en `settle` kon er 0 afwikkelen - de uitslagen van vandaag bestaan nog "
    "niet. `fitted_through` staat op 2026-12-01 en kan onder de meetstand niet vooruit, om de "
    "reden die Run A op 12 dec heeft gediagnosticeerd: recalibrate._uit_kalibratielogboek eist "
    "het veld `p_mean` en een eenmethode-rij heeft dat niet. De FOUT-regel van `meta.py "
    "integriteit` is in dit regime dus een valse melding. Niets aan veranderd.",
    role="meting §6b-5c")

h["last_run"] = NU
h["last_run_run_b"] = {
    "datum": D, "regime": "meetstand (§3), zevende dag",
    "duels_in_het_venster": 39, "doorgerekend": 16, "niet_doorgerekend": 23,
    "niet_doorgerekend_reden": "football-data.co.uk geeft geen schoten voor 16 duels in vier "
                               "competities die wel in een extra bestand staan (NOR 8, SUI 3, "
                               "AUT 3, ROU 2) en dekt 7 duels in drie competities helemaal niet "
                               "(CZE 3, CRO 2, HUN 2)",
    "selecties": 199, "bets": 0,
    "schaduwrijen": 3, "gemarkeerd_voor_slotkoers": 3,
    "hoogste_edge_pp": 16.27,
    "credits": {"uitgegeven": 12, "over": 9005, "plafond": 249},
    "bevinding": "de lat van 12,0 pp selecteert precies de drie duels waar de methode het verst "
                 "van Pinnacle af staat: 17,4, 16,1 en 13,9 pp, de top drie van de dag, terwijl "
                 "de mediaan over alle 16 duels op 8,2 pp ligt en 9 van de 16 binnen 6 pp van "
                 "Pinnacle's thuiskans blijven. Alle drie de rijen spelen bovendien een kant die "
                 "poort 8 zou blokkeren, en samen met de zes van zeven bij Run A zijn dat negen "
                 "van de tien meetrijen van vandaag.",
}
json.dump(h, open(P, "w"), indent=1, ensure_ascii=False)
print("bijgewerkt:", P, "-", len(S), "bronnen")
