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
        # Een paar bronnen dragen een dict in `detail` (oudere vorm). Niet weggooien: bewaren
        # onder een eigen sleutel en de doorlopende tekst ernaast beginnen (§Stage -2: beide
        # waarnemingen naast elkaar, niet een laten winnen).
        s["detail_eerdere_vorm"] = oud
        oud = None
    s["detail"] = (str(oud) + " || " + detail) if oud else detail
    s.update(extra)

zet("the_odds_api", "ok",
    "12 dec (run A): api_check.py meldt 40 actieve voetbalcompetities en 30 van de 34 sportkeys "
    "van de repo actief. Quota 9270 over, 10.730 gebruikt deze maand. /events voor 16 competities "
    "kostte 0 credits en gaf 50 duels in het inzetvenster; 11 bulk-aanroepen (h2h+spreads+totals) "
    "kostten 33 credits. NIET ACTIEF vandaag: Allsvenskan, DFB Pokal, Danish Superliga, Série A "
    "(BRA) - alle vier buiten hun seizoen of buiten de runlijst, geen storing.",
    role="odds")

zet("fotmob", "http_401_elfde_dag", 
    "12 dec (run A): elfde dag op rij HTTP 401, opnieuw gemeten via shadow.py open "
    "(api/data/matches?date=20261212 en date=20261209). Ongewijzigd. Geen xG, geen context, "
    "geen uitslagen, geen fixtures.",
    role="xG, splits, fixtures, context, uitslagen")

zet("footballdata_couk", "ok_en_BIJGETROKKEN_tot_9_dec",
    "12 dec (run A): de bron die op 9 dec nog op 6 dec stond is bijgetrokken tot en met 9 dec. "
    "Dat is deze run drie keer gebruikt en het heeft nul credits gekost: (1) de openstaande "
    "meetstandrij Andorra CF - Mallorca van 9 dec afgewikkeld op 1-0 uit SP2; (2) 102 van de 147 "
    "openstaande kalibratiewaarnemingen gevuld waar `calibration.py settle` er 0 kon vullen "
    "(dat script leest via settling.DayIndex -> Fotmob -> 401); (3) 2028 eindstanden "
    "weggeschreven in data/run-state/, waarmee het marge- en doelpuntenlogboek na tien dagen "
    "weer leest. Schoten zitten alleen in de mmz4281-divisies: Ekstraklasa (POL) heeft ze niet.",
    role="prob (uitslagen; schoten alleen in de mmz4281-divisies)")

zet("betexplorer", "ok_en_de_twee_fixturebronnen_zijn_het_VOLLEDIG_eens",
    "12 dec (run A): alle 16 competitieslugs gaven 200. Eerste dag onder de meetstand waarop "
    "BetExplorer en The Odds API /events exact dezelfde 50 duels geven - 50 van 50 gekoppeld, "
    "geen duel dat de een heeft en de ander niet. Dat lukte wel pas na vier nieuwe ploegaliassen "
    "(SV Zulte-Waregem/Waregem, Standard Liege/St. Liege, Erzurum BB/Erzurumspor, "
    "Kasimpasa SK/Kasimpasa); zonder die vier las een naamverschil als een dekkingsgat.",
    role="odds + fixtures")

zet("margelogboek", "WEER_LEESBAAR_na_tien_dagen_op_nul",
    "12 dec (run A): opgelost, en niet door de bron maar door de weggeschreven stand. "
    "margins.py stats/goalbias en gridfit.py measure stonden sinds 2 dec op NUL ('2834 "
    "wedstrijd(en) zonder bruikbare eindstand overgeslagen') omdat ze de eindstand elke run "
    "opnieuw via Fotmob ophaalden. _persist_scores (2 dec) kon niets wegschrijven zolang de "
    "bron niets gaf. Deze run heeft 2028 van de 2834 eindstanden uit football-data.co.uk in "
    "data/run-state/ gezet (alleen aanvullend, nooit overschrijvend, op datum + difflib op BEIDE "
    "ploegnamen met een unieke-beste-eis). Stand nu: 2028 duels in de reeks, 806 niet gekoppeld "
    "(486 competities die de bron niet dekt, 320 niet eenduidig). margins.py selftest: 6 van 6 ok.",
    role="meting §6b-5f/5g")

zet("meetstand", "RUIMSTE_DAG_tot_nu_toe_twaalf_meetrijen",
    "12 dec (run A, zesde dag): 50 duels in het venster, 47 doorgerekend, 608 selecties in de "
    "koersband, 28 boven de lat van 12,0 pp in 12 duels. Regel 4 houdt daar 12 meetrijen van "
    "over; de 5 hoogste zijn gemarkeerd voor een slotkoers. Voorgaande dagen gaven 0, 1, 1 en 0 "
    "rijen - het verschil is de dagomvang (50 duels tegen 8 tot 17), niet een andere lat. "
    "De meetreeks staat na de afwikkeling van vandaag op 3 afgewikkelde rijen (2 gewonnen).",
    role="meetreeks §3")

zet("meetstand_methodes_oneens", "zeven_van_de_twaalf_meetrijen_TEGENGESTELD",
    "12 dec (run A): van de twaalf meetrijen staat de splitsmethode er op ZEVEN tegengesteld "
    "(negatieve edge waar de schoten-xG-methode +12 tot +20 pp ziet) en op vijf dezelfde kant "
    "op. Poort 5 zou dus zeven van de twaalf hebben tegengehouden. Eerste getal van enige "
    "omvang over hoe vaak de twee methodes het onder de meetstand oneens zijn; de backtest van "
    "6 dec zegt dat de splitsmethode geen informatie draagt, dus dit is geen reden de lat te "
    "verzetten.",
    role="meting onder §3 Meetstand punt 2")

zet("pinnacle_vergelijking", "ALLE_TWAALF_MEETRIJEN_12_TOT_20_PP_VAN_PINNACLE",
    "12 dec (run A): dit is de bevinding van de dag. Over alle 47 doorgerekende duels ligt de "
    "schoten-xG-methode bij 23 van de 47 binnen 6 pp van Pinnacle's de-vigde 1X2. Maar van de "
    "TWAALF duels die de lat van 12,0 pp halen ligt er GEEN ENKELE binnen 12 pp: mediaan "
    "15,0 pp, maximaal 20,5 pp (Fulham - Brentford: eigen 50,4% thuis tegen Pinnacle 29,9%). "
    "De lat selecteert dus mechanisch de duels waar de methode het hardst van de scherpste boek "
    "afwijkt, en dat is precies het mechanisme waarmee de backtest van 6 dec voor deze methode "
    "een CLV rond -1,4% voorspelt. Geen besluit aan verbonden (§3 Meetstand punt 8 eist ~30 "
    "gemarkeerde rijen; het zijn er 8).",
    role="stap 2 van Stage 5 (§3) — vergelijking, geen kansbron")

zet("herijking_fitted_through", "STRUCTUREEL_achter_onder_de_meetstand_geen_liggengebleven_stap",
    "12 dec (run A): gediagnosticeerd en het is iets anders dan het lijkt. meta.py integriteit "
    "meldt 'herijking is gefit t/m 2026-12-01 terwijl de laatste rundag 2026-12-09 is - "
    "calibration.py settle is blijven liggen'. Die laatste conclusie is ONJUIST onder de "
    "meetstand. Deze run heeft 102 waarnemingen afgewikkeld en fitted_through bleef op "
    "2026-12-01 staan, want recalibrate._uit_kalibratielogboek eist het veld `p_mean` en de "
    "meetstandrijen hebben dat niet: er draait maar EEN methode, dus er is geen gewogen "
    "gemiddelde van twee. De 501 rijen zonder p_mean zijn precies de meetstanddagen plus de "
    "eerdere eenmethode-dagen. Zolang de meetstand loopt kan dit getal dus niet vooruit, en de "
    "FOUT-regel van meta.py is in dit regime een valse melding.",
    role="meting §6b-5c")

zet("kalibratie_afwikkeling_zonder_fotmob", "GRATIS_via_football_data_in_plaats_van_credits",
    "12 dec (run A): op 2 dec zijn de open kalibratiewaarnemingen gevuld uit het /scores-endpoint "
    "van The Odds API, wat credits kost. Vandaag is dat gratis gedaan uit football-data.co.uk: "
    "102 van de 147 gevuld in drie slagen (exact + is_abbreviation, dan difflib op datum met een "
    "unieke-beste-eis, dan vijf expliciete aliassen voor korte Engelse namen als QPR en Preston). "
    "45 blijven open: 15 FA Cup en 15 Keuken Kampioen Divisie (bron dekt die niet), plus 15 "
    "losse. Dat is 0,4% van 10.251 en een begrensd gat.",
    role="meting §6b-5c")

zet("runs_10_en_11_dec", "NIET_GEDRAAID_vier_ontbrekende_runs",
    "12 dec (run A): meta.py integriteit meldt FOUT voor Run A en Run B op 10 EN 11 december - "
    "geen voortgangsbestand, dus die vier runs zijn niet gedraaid of hebben niets vastgelegd. "
    "Het laatste runrapport in de repo is van 9 dec. Dat is twee hele dagen stilte, en onder de "
    "regel van §7 (elke run precies een notificatie) is uitgebleven stilte zelf het signaal. "
    "Deze run kan de oorzaak niet vaststellen - de containers van die dagen bestaan niet meer - "
    "en kan de gemiste dagen ook niet inhalen: de koersen van 10 en 11 dec zijn weg en een "
    "slotkoers op een duel dat al is gespeeld bestaat niet. Gevolg voor de meetreeks: twee dagen "
    "aan gemarkeerde rijen die er nooit zullen zijn. Gemeld in de notificatie.",
    role="scheduler")

h["last_run"] = NU
h["last_run_run_a"] = {
    "datum": D, "regime": "meetstand (§3), zesde dag",
    "duels_in_het_venster": 50, "doorgerekend": 47, "niet_doorgerekend": 3,
    "niet_doorgerekend_reden": "de drie Ekstraklasa-duels: football-data.co.uk geeft voor Polen "
                               "geen schoten en Fotmob geeft voor de elfde dag 401",
    "selecties": 608, "bets": 0,
    "schaduwrijen": 12, "gemarkeerd_voor_slotkoers": 5,
    "hoogste_edge_pp": 20.61,
    "credits": {"uitgegeven": 34, "over": 9236, "plafond": 243},
    "bevinding": "alle twaalf meetrijen liggen 12 tot 20 pp van Pinnacle's de-vigde kans "
                 "(mediaan 15,0), terwijl de methode over alle 47 duels bij 23 binnen 6 pp "
                 "blijft - de lat van 12,0 pp selecteert mechanisch de duels waar de methode "
                 "het hardst van de markt afwijkt. En het marge- en doelpuntenlogboek leest na "
                 "tien dagen weer: 2028 eindstanden uit football-data.co.uk weggeschreven.",
}
json.dump(h, open(P, "w"), indent=1, ensure_ascii=False)
print("bijgewerkt:", P, "-", len(S), "bronnen")
