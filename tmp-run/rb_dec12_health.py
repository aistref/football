"""Stage 3 slot — `data/source-health.json` bijwerken met wat DEZE run gemeten heeft."""
import json
from datetime import datetime, timezone

P = "data/source-health.json"
h = json.load(open(P))
S = h["sources"]
NU = datetime.now(timezone.utc).isoformat()
D = "2026-12-12"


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
    "12 dec (run B): api_check.py meldt 40 actieve voetbalcompetities en 30 van de 34 sportkeys "
    "van de repo actief. Quota 9236 over, 10.764 gebruikt deze maand. /events voor 12 van de 17 "
    "competities van de runlijst kostte 0 credits en gaf 46 duels in het inzetvenster; 6 "
    "bulk-aanroepen (h2h+spreads+totals) kostten 18 credits. VIJF competities van deze runlijst "
    "hebben geen sportkey (CZE, CRO, HUN, ROU, KKD) - daar is BetExplorer de enige bron, "
    "onveranderd sinds augustus en geen storing. NIET ACTIEF vandaag: Allsvenskan en Serie A "
    "(BRA) (beide buiten hun kalenderjaarseizoen), DFB Pokal en Danish Superliga (niet op deze "
    "runlijst).",
    role="odds")

zet("fotmob", "http_401_twaalfde_dag",
    "12 dec (run B): twaalfde dag op rij HTTP 401, zelf gemeten op twee routes - idcheck.py "
    "(alle 33 competitie-id's) en shadow.py open (api/data/matches). Ongewijzigd. Geen xG, geen "
    "context, geen uitslagen, geen fixtures.",
    role="xG, splits, fixtures, context, uitslagen")

zet("idcheck_onder_fotmob_401", "EXIT_1_maar_de_oorzaak_is_de_bronstoring_en_geen_fout_id",
    "12 dec (run B): `idcheck.py` geeft afsluitcode 1 met '33 van de 33 id's levert geen "
    "bruikbare stand' en elke regel is 'FotmobError: HTTP 401'. §run-b.md noemt afsluitcode 1 "
    "een blokkade die vooraan in de notificatie hoort, en dat is daar geschreven voor het geval "
    "waarvoor de controle is gemaakt: EEN competitie die stil uit de runlijst verdwijnt door een "
    "fout id (Serie B stond op 56 in plaats van 86 en dat kostte tien duels). Hier vallen ALLE "
    "33 om, met dezelfde HTTP-code, en dat is de bekende bronstoring en geen nieuw fout id. "
    "Zolang Fotmob 401 geeft kan deze controle per definitie niets zeggen; hij wordt elke run "
    "gedraaid zodat de eerste run na het herstel hem wel kan lezen.",
    role="controle §run-b.md")

zet("footballdata_couk", "ok_zes_van_zeventien_competities_met_schoten",
    "12 dec (run B): de bron is de enige kansinput onder de meetstand en dekt deze runlijst maar "
    "gedeeltelijk. Schoten (de invoer van meetstand.xg_proxy_probs) zitten alleen in de "
    "mmz4281-divisies, en van de zeventien competities van Run B zijn dat er ZES: Greek Super "
    "League (G1), Segunda Division (SP2), Serie B (I2), 2. Bundesliga (D2), English League One "
    "(E2) en English League Two (E3) - samen 39 van de 57 duels van vandaag. Vier competities "
    "zitten in een EXTRA bestand zonder schotenkolommen (Eliteserien, Allsvenskan, Swiss Super "
    "League, Austrian Bundesliga, Romanian SuperLiga, MLS, Serie A BRA): daar werkt alleen de "
    "splitsmethode, en die selecteert onder de meetstand niet. Vier competities dekt de bron "
    "helemaal niet (CZE, CRO, HUN, KKD) - §3 Meetstand punt 2 noemt die met naam.",
    role="prob (schoten alleen in de mmz4281-divisies)")

zet("betexplorer", "ok_en_ELF_DUELS_DIE_ALLEEN_HIER_STAAN",
    "12 dec (run B): alle 17 competitieslugs gaven 200. Waar The Odds API /events een competitie "
    "dekt, zijn de twee bronnen het VOLLEDIG eens (46 van 46). Maar BetExplorer draagt vandaag "
    "ELF duels die /events niet kan hebben, omdat vijf competities van deze runlijst geen "
    "sportkey hebben: Czech First League 3, Croatian HNL 2, Hungarian NB I 3, Romanian SuperLiga "
    "3 (en KKD speelde niet). Dat is geen naamverschil maar het hele bestaansrecht van een "
    "tweede fixturebron (§3 Stage 1), en het bracht de dagomvang van 46 naar 57.",
    role="odds + fixtures")

zet("betexplorer_derde_naamruimte", "DRIE_EXPLICIETE_PAREN_nodig_voor_het_kalibratieblok",
    "12 dec (run B): BetExplorer hanteert een DERDE naamruimte, naast die van The Odds API (de "
    "daglijst) en football-data.co.uk (de stand). `teamnames.ALIASES` gaat van de daglijst naar "
    "de stand en helpt daar dus niet. Zonder tussenkomst koppelden 50 van de 57 duels aan een "
    "1X2-marktgemiddelde; met een per-KANT losgetoetste terugval (woordverzameling OF difflib, "
    "want 'Aris' tegen 'Aris Thessaloniki' is een deelverzameling met ratio 0,38 en 'Iraklis "
    "1908' tegen 'Iraklis FC' een spelling met ratio 0,73) werden het 52, en met drie expliciete "
    "paren (Celta Fortuna/Celta Vigo B, Rapid Wien/SK Rapid, Milton Keynes Dons/MK Dons) 55. De "
    "twee die overblijven zijn de MLS-duels: BetExplorer heeft vandaag geen MLS-rij. Dit raakt de "
    "BET niet - die gaat op de beste prijs uit de bulk - maar wel het KALIBRATIEBLOK van §6e, en "
    "een stil gemiste waarneming is precies de faalvorm waar §6b-5c voor waarschuwt.",
    role="meting §6e")

zet("meetstand", "ZEVEN_MEETRIJEN_ruimste_dag_van_run_B",
    "12 dec (run B, zesde dag): 57 duels in het venster, 39 doorgerekend, 509 selecties in de "
    "koersband, 11 boven de lat van 12,0 pp in 7 duels. Regel 4 houdt daar 7 meetrijen van over; "
    "de 5 hoogste zijn gemarkeerd voor een slotkoers. Run B gaf op 7, 8 en 9 dec 0, 1 en 1 rij, "
    "dus dit is ook voor Run B de ruimste dag - het verschil is de dagomvang en niet een andere "
    "lat. De meetreeks staat na vandaag op 3 afgewikkelde rijen (2 gewonnen) en 19 open rijen, "
    "waarvan 12 van Run A van vandaag.",
    role="meetreeks §3")

zet("pinnacle_vergelijking", "RUN_B_VINDT_EEN_ANDER_BEELD_DAN_RUN_A_een_meetrij_binnen_7_pp",
    "12 dec (run B): dit is de bevinding van de dag en ze staat naast die van Run A in plaats van "
    "erop. Over alle 39 doorgerekende duels ligt de schoten-xG-methode bij 18 van de 39 binnen "
    "6 pp van Pinnacle's de-vigde thuiskans - vergelijkbaar met de 23 van 47 bij Run A. Van de "
    "ZEVEN duels die de lat halen is de mediane grootste afwijking 13,3 pp, met een maximum van "
    "17,3 pp (Stevenage - Stockport: eigen 35,1% thuis tegen Pinnacle 21,0%). Maar er is er EEN "
    "die binnen 7 pp blijft: Bradford City - Wimbledon op 6,7 pp, en dat is precies de rij die "
    "GEEN kant speelt maar een Under. Bij Run A lag geen van de twaalf binnen 12 pp. Dezelfde "
    "methode, dezelfde lat, een ander beeld - en de voor de hand liggende verklaring is dat de "
    "lat op een DOELPUNTENmarkt iets anders selecteert dan op een kant. Twee dagen, negentien "
    "rijen; §3 Meetstand punt 8 eist er ~30. Geen besluit aan verbonden.",
    role="stap 2 van Stage 5 (§3) — vergelijking, geen kansbron")

zet("meetstand_methodes_oneens", "RUN_B_ZES_VAN_ZEVEN_EENS_het_spiegelbeeld_van_run_A",
    "12 dec (run B): van de zeven meetrijen wijst de splitsmethode er op ZES dezelfde kant op "
    "(+5,41 tot +35,09 pp) en staat ze er op EEN net tegengesteld (Bradford City - Wimbledon, "
    "Under 2.75, -0,22 pp). Poort 5 zou dus EEN van de zeven rijen hebben tegengehouden, waar "
    "hij bij Run A dezelfde dag ZEVEN van de twaalf zou hebben geblokkeerd. Dat is een scherp "
    "verschil tussen twee runlijsten op dezelfde dag en met dezelfde code; het eerste wat je "
    "eraan kunt zien is dat Run B op lagere divisies zit waar de twee methodes uit dezelfde "
    "football-data-tabel komen. Noteren, niet handelen (§6d).",
    role="meting onder §3 Meetstand punt 2")

zet("meetstand_poort_8_naast_de_lat", "DRIE_VAN_ZEVEN_zouden_zijn_geblokkeerd",
    "12 dec (run B): poort 8 (underdog-kant onder UNDERDOG_FLOOR = 0,35) staat buiten de vier "
    "regels van de meetstand en bindt dus niet, maar hij is wel nagelopen op het "
    "1X2-marktgemiddelde van BetExplorer zoals §1a punt 2 voorschrijft. Hij zou DRIE van de zeven "
    "meetrijen hebben tegengehouden: Stevenage +0.75 (markt geeft Stevenage 21,0%), Burton Albion "
    "+0.75 (20,3%) en Barnsley of gelijkspel (28,9%). De andere vier staan open: Bradford (geen "
    "kant, Under), Kalamata (favorietenkant), Mantova (favorietenkant) en Tranmere (pick'em). Bij "
    "Run A speelden negen van de twaalf de mindere kant. De zeven rijen zijn daarmee ook een "
    "meting van wat die poort zou hebben gekost.",
    role="meting §1e naast de meetstand")

zet("herijking_fitted_through", "STRUCTUREEL_achter_onder_de_meetstand_bevestigd_door_run_B",
    "12 dec (run B): bevestigd en ongewijzigd. `calibration.py collect` voegde 117 waarnemingen "
    "toe (39 wedstrijden) en `settle` kon er 0 afwikkelen - de uitslagen van vandaag bestaan nog "
    "niet. `fitted_through` staat op 2026-12-01 en kan onder de meetstand niet vooruit, om de "
    "reden die Run A vandaag heeft gediagnosticeerd: recalibrate._uit_kalibratielogboek eist het "
    "veld `p_mean` en een eenmethode-rij heeft dat niet. De FOUT-regel van `meta.py integriteit` "
    "is in dit regime dus een valse melding. Niets aan veranderd.",
    role="meting §6b-5c")

zet("runs_10_en_11_dec", "NIET_GEDRAAID_vier_ontbrekende_runs_door_run_B_bevestigd",
    "12 dec (run B): `meta.py integriteit` meldt dezelfde vier FOUT-regels die Run A vandaag "
    "vooraan heeft gezet - geen voortgangsbestand voor Run A en Run B op 10 EN 11 december - plus "
    "vier oudere voor 5 en 6 december. Run B voegt daar niets nieuws aan toe en kan de dagen "
    "evenmin inhalen. Eenmaal gemeld door Run A; Run B noemt het feitelijk en opent zijn "
    "notificatie er niet opnieuw mee, want §7 wil per run een melding en niet per run dezelfde "
    "melding.",
    role="scheduler")

h["last_run"] = NU
h["last_run_run_b"] = {
    "datum": D, "regime": "meetstand (§3), zesde dag",
    "duels_in_het_venster": 57, "doorgerekend": 39, "niet_doorgerekend": 18,
    "niet_doorgerekend_reden": "football-data.co.uk geeft geen schoten voor elf duels in vier "
                               "competities die wel in een extra bestand staan (SUI 3, AUT 2, "
                               "MLS 2, ROU 3) en dekt acht duels in drie competities helemaal "
                               "niet (CZE 3, CRO 2, HUN 3)",
    "selecties": 509, "bets": 0,
    "schaduwrijen": 7, "gemarkeerd_voor_slotkoers": 5,
    "hoogste_edge_pp": 15.83,
    "credits": {"uitgegeven": 18, "over": 9218, "plafond": 242},
    "bevinding": "de zeven meetrijen liggen 6,7 tot 17,3 pp van Pinnacle's de-vigde kans "
                 "(mediaan 13,3) en EEN ervan blijft binnen 7 pp - de Under van Bradford City - "
                 "Wimbledon, de enige rij zonder kant. Run A vond dezelfde dag geen enkele rij "
                 "binnen 12 pp. En de splitsmethode is het bij Run B op zes van de zeven rijen "
                 "EENS met de selectiemethode, waar ze het bij Run A op zeven van de twaalf "
                 "oneens was.",
}
json.dump(h, open(P, "w"), indent=1, ensure_ascii=False)
print("bijgewerkt:", P, "-", len(S), "bronnen")
