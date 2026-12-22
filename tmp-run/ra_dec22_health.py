"""Stage 3 slot — data/source-health.json bijwerken met wat DEZE run gemeten heeft (par. 3)."""
import json
from datetime import datetime, timezone

p = "data/source-health.json"
d = json.load(open(p))
d["last_run"] = datetime.now(timezone.utc).isoformat()
S = d["sources"]


def zet(naam, status, detail, rol=None):
    s = S.setdefault(naam, {})
    s["status"] = status
    s["last_checked"] = "2026-12-22"
    if rol:
        s["role"] = rol
    oud = s.get("detail")
    if isinstance(oud, dict):
        oud = oud.get("_eerder") or json.dumps(oud, ensure_ascii=False)
    s["detail"] = (f"{oud} || 22 dec (run A): {detail}" if oud else f"22 dec (run A): {detail}")


zet("fotmob", "http_403_eenentwintigste_dag",
    "rechtstreeks gemeten op fetch_fixtures(2026-12-21): 'FotmobError: HTTP 403 op "
    "https://www.fotmob.com/api/data/matches?date=20261221'. Eenentwintigste dag op rij. Gevolg "
    "voor deze run: geen xG, geen context (poort 7 niet meetbaar), geen marktvorm, geen "
    "voorbeschouwingsblok (par. 6b-5i) en geen uitslagen; settling.DayIndex viel voor beide open "
    "schaduwrijen terug op scripts/espn.py.")
zet("the_odds_api", "ok",
    "api_check.py: 26 actieve voetbalcompetities, 24 van de 36 sportkeys van de repo actief "
    "vandaag, quota 6.306 over / 13.694 gebruikt deze maand bij de start van de run. NIET actief "
    "o.a. Super Lig, Copa del Rey, Coppa Italia, Ekstraklasa, Danish Superliga, Eliteserien, MLS, "
    "2. Bundesliga en de Conference League. Een bulk-aanroep (h2h+spreads+totals, regio eu) a 3 "
    "credits voor de enige competitie met duels; /events over 21 sportkeys kostte 0; 42 credits "
    "voor twee slotkoersen van schaduwrijen en 0 voor picks (er stond niets open). Pinnacle en "
    "Unibet NL noteerden beide duels. Stand na afloop: 6.261.")
zet("espn_site_api", "ok",
    "zevende dag als uitslagbron en sinds 18 dec de PRIMAIRE in settling.DayIndex. Beide "
    "openstaande schaduwrijen van 21 dec gekoppeld en afgewikkeld, allebei op FT, nul credits. "
    "ANDERS DAN 20 EN 21 DEC: er is vandaag WEL een onafhankelijke tweede uitslagbron — "
    "football-data.co.uk is bijgetrokken en bevestigt beide standen exact (0-1 en 2-5). De "
    "waarschuwing bronstoring.tweede_uitslagbron_ontbreekt geldt deze run niet.",
    rol="uitslagen + fixtures, PRIMAIRE bron voor settling.DayIndex sinds 18 dec")
zet("betexplorer", "ok",
    "beide duels van vandaag bevestigd als tweede fixturebron, allebei via aftraptijd plus "
    "naamgelijkenis 1,00 ('Academico Viseu' tegen 'Academico de Viseu', 'Sporting CP' tegen "
    "'Sporting Lisbon'), en geen duel dat The Odds API /events niet ook had. Marktgemiddelde 1X2 "
    "voor het kalibratieblok van par. 6e. GEMETEN BEPERKING ongewijzigd: de fixturepagina toont "
    "uitsluitend KOMENDE duels, dus deze bron is geen uitslagbron.",
    rol="odds + fixtures (geen uitslagen)")
zet("footballdata_couk", "ok_bijgetrokken",
    "Primeira Liga staat in de mmz4281-divisie P1 MET schotenkolommen, dus de meetstand rekende 2 "
    "van 2 duels door - vierde volledige dag op rij. EN DE BEPERKING VAN DE VORIGE DAGEN IS WEG: "
    "de bron liep op 21 dec nog tot en met 13/14 december en heeft in een etmaal acht dagen "
    "ingehaald. De duels van 21 december staan er nu wel in en de bron bevestigt beide "
    "afwikkelingen exact (Trabzonspor - Kocaelispor 0-1, Rio Ave - Benfica 2-5, identiek aan "
    "ESPN). Daarmee is er voor het eerst sinds 19 dec weer een onafhankelijke tweede uitslagbron.")
zet("understat", "foutpagina_geen_json",
    "UnderstatError op getLeagueData/EPL/2026: geen JSON, 26.719 bytes foutpagina. Onveranderd "
    "sinds 9 dec.")
zet("prijsjacht", "ok_dag_7_nul_signalen",
    "2 duels met prijzen, Pinnacle op beide, Unibet NL op beide. NUL signalen boven de lat van "
    "2,0% - de TWEEDE nulronde op rij (1, 1, 4, 6, 0, 0). Unibet NL voert op deze twee duels "
    "alleen h2h en totals, samen zes selecties, en staat op alle zes ONDER eerlijk: hoogste EV "
    "-3,79% (Braga - Academico de Viseu, Under 2.5 @ 2,16), laagste -14,42%. De verdeling loopt "
    "vloeiend aflopend zonder gat, dus er was geen selectie die er net langs ging. De vertaler "
    "droeg twee van de zes vergelijkingen (de totals bij Braga, waar Pinnacle op een andere "
    "hoofdlijn sluit) en nul gelogde getallen. Nul bets, nul schaduwrijen uit dit spoor. Twee "
    "duels is de kleinste dag sinds het spoor begon; met zes selecties is nul geen bevinding over "
    "Unibet maar over de kerstkalender.",
    rol="meetstand, tweede spoor (par. 3) + echte bets sinds 17 dec")
zet("verify_tweede_uitslagbron", "treffer",
    "Dezelfde controlestap als op 21 dec (met meetstand._parse_fd_date en season_matches op dag+1) "
    "geeft vandaag WEL een treffer op beide regels. Twee dagen zonder tweede uitslagbron zijn "
    "daarmee voorbij. De stap blijft per run draaien zolang settling.DayIndex op EEN bron leunt.")

d["last_run_run_a"] = {
    "datum": "2026-12-22", "bets": 0, "duels_in_het_venster": 2, "doorgerekend": 2,
    "meetrijen": 1, "prijsjachtsignalen": 0,
    "bevinding": "Nul bets op de kleinste rundag van de maand: twee duels, allebei in de Primeira "
                 "Liga. Prijsjacht gaf voor de tweede dag op rij geen signaal boven de lat; "
                 "Unibet NL voert op deze duels maar zes selecties en staat op alle zes onder "
                 "eerlijk. Belangrijkste bevinding: de tweede uitslagbron is terug - "
                 "football-data.co.uk heeft acht dagen ingehaald en bevestigt beide "
                 "afwikkelingen van 21 dec exact. Tweede bevinding: de schoten-xG-methode zet de "
                 "favoriet in beide duels fors te laag (9,91 en 13,21 pp onder Pinnacle op de "
                 "thuiskans), en dat verklaart dat beide kandidatenlijsten door "
                 "underdoghandicaps worden aangevoerd. Derde: de splitsmethode spreekt de enige "
                 "meetrij opnieuw tegen (+13,80 tegen -24,50 pp), de derde dag op rij - terwijl "
                 "bij het andere duel de twee methodes het over alle zes positieve selecties eens "
                 "zijn en daar niets de lat haalt. En: de orphan-lezing van de vorige drie weken "
                 "was een artefact van de ondiepe kloon; na --unshallow telt main 899 commits en "
                 "zit elke tak van de 111 erin.",
}
json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
print("bijgewerkt:", p)
