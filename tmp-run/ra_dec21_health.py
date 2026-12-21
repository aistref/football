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
    s["last_checked"] = "2026-12-21"
    if rol:
        s["role"] = rol
    oud = s.get("detail")
    if isinstance(oud, dict):
        oud = oud.get("_eerder") or json.dumps(oud, ensure_ascii=False)
    s["detail"] = (f"{oud} || 21 dec (run A): {detail}" if oud else f"21 dec (run A): {detail}")


zet("fotmob", "http_403_twintigste_dag",
    "rechtstreeks gemeten op fetch_fixtures(2026-12-20): 'FotmobError: HTTP 403 op "
    "https://www.fotmob.com/api/data/matches?date=20261220'. Twintigste dag op rij. Gevolg voor "
    "deze run: geen xG, geen context (poort 7 niet meetbaar), geen marktvorm, geen "
    "voorbeschouwingsblok (par. 6b-5i) en geen uitslagen; settling.DayIndex viel voor alle twaalf "
    "open regels terug op scripts/espn.py.")
zet("the_odds_api", "ok",
    "api_check.py: 28 actieve voetbalcompetities, 24 van de 36 sportkeys van de repo actief "
    "vandaag, quota 6.443 over / 13.557 gebruikt deze maand bij de start van de run. NIET actief "
    "o.a. Copa del Rey, Coppa Italia, Ekstraklasa, Danish Superliga, MLS, 2. Bundesliga en de "
    "Conference League. Vier bulk-aanroepen (h2h+spreads+totals, regio eu) à 3 credits = 12; "
    "/events over 21 sportkeys kostte 0; 33 credits voor drie slotkoersen van picks en 86 voor "
    "zes schaduwrijen. Pinnacle en Unibet NL noteerden alle vijf de duels, dus de vertaler was "
    "nergens nodig. Stand na afloop: 6.312.")
zet("espn_site_api", "ok_maar_enige_uitslagbron",
    "zesde dag als uitslagbron en sinds 18 dec de PRIMAIRE in settling.DayIndex. Alle drie de "
    "picks en alle negen de schaduwrijen van 20 dec gekoppeld en afgewikkeld, alle twaalf op FT. "
    "Nul credits. LET OP: voor de TWEEDE dag op rij was er geen onafhankelijke tweede "
    "uitslagbron — football-data.co.uk loopt tot en met 13/14 dec en BetExplorer heeft geen "
    "uitslagroute. Zie bronstoring.tweede_uitslagbron_ontbreekt in "
    "data/run-state/2026-12-21-run-a.json.",
    rol="uitslagen + fixtures, PRIMAIRE bron voor settling.DayIndex sinds 18 dec")
zet("betexplorer", "ok",
    "alle vijf de duels van vandaag bevestigd als tweede fixturebron (3 exact op teamnames.norm, "
    "1 via is_abbreviation, 1 via aftraptijd plus naamgelijkenis) en geen duel dat The Odds API "
    "/events niet ook had. Marktgemiddelde 1X2 voor het kalibratieblok van par. 6e. GEMETEN "
    "BEPERKING ongewijzigd: de fixturepagina toont uitsluitend KOMENDE duels, dus deze bron is "
    "geen uitslagbron en kan de ESPN-afwikkeling niet controleren.",
    rol="odds + fixtures (geen uitslagen)")
zet("footballdata_couk", "ok_maar_zes_dagen_achter",
    "alle vier de spelende competities staan in de mmz4281-divisies MET schotenkolommen (E0, "
    "SP1, P1, T1), dus de meetstand rekende 5 van 5 duels door — derde volledige dag op rij. "
    "GEMETEN BEPERKING: de reeks loopt tot en met 13 december (SP1/E0 tot en met 14 december), "
    "nagemeten op alle negen competities van de afwikkeling van 20 december met nul duels van die "
    "dag. Zes dagen achter, een dag meer dan gisteren, dus de bron trekt deze week nog niet bij.")
zet("understat", "foutpagina_geen_json",
    "UnderstatError op getLeagueData/EPL/2026: geen JSON, 26.719 bytes foutpagina. Onveranderd "
    "sinds 9 dec.")
zet("prijsjacht", "ok_dag_6_nul_signalen",
    "5 duels met prijzen, Pinnacle op alle 5, Unibet NL op alle 5, vertaler nergens nodig. NUL "
    "signalen boven de lat van 2,0% — de eerste nulronde sinds het spoor op 16 dec begon (1, 1, "
    "4, 6, 0). Unibet NL staat op alle vijf de duels ONDER eerlijk: hoogste EV -0,37% (Chelsea - "
    "Aston Villa, Aston Villa wint @ 3,45), laagste -6,72%. De verdeling loopt vloeiend aflopend "
    "zonder gat, dus er was geen selectie die er nét langs ging. Nul bets, nul schaduwrijen uit "
    "dit spoor. Slotkoersen van de drie bets van 20 dec: alle drie ok en alle drie POSITIEF "
    "(+5,8%, +8,7%, +10,7%); de reeks staat op 11 van de 30 die regel 18 vraagt, op +7,9% "
    "(t = +2,87).",
    rol="meetstand, tweede spoor (par. 3) + echte bets sinds 17 dec")
zet("verify_tweede_uitslagbron", "controlestap_gerepareerd",
    "De controlestap van 20 dec (tmp-run/ra_dec20_verify.py) vergeleek `m.date` — de RUWE "
    "football-data-tekst DD/MM/YYYY — met een `date`-object en kon daardoor nooit een duel "
    "vinden, ook niet als de bron het wel had. tmp-run/ra_dec21_verify.py parset de datum eerst "
    "met meetstand._parse_fd_date en vraagt season_matches met dag+1 op, want die functie geeft "
    "alleen duels VOOR de meegegeven dag. De uitkomst verandert vandaag niet (de bron loopt echt "
    "zes dagen achter), maar de controle doet nu wat hij beweert.")

d["last_run_run_a"] = {
    "datum": "2026-12-21", "bets": 0, "duels_in_het_venster": 5, "doorgerekend": 5,
    "meetrijen": 2, "prijsjachtsignalen": 0,
    "bevinding": "Nul bets: prijsjacht gaf voor het eerst sinds 16 dec geen enkel signaal boven "
                 "de lat van 2,0%, op een maandag met vijf duels. Tweede bevinding, en de "
                 "scherpste van de dag: de splitsmethode spreekt ALLE VIER de selecties tegen die "
                 "de meetlat van 12,0 pp halen, bij Rio Ave - Benfica met -41,06 tegen +15,17 pp. "
                 "Over alle 61 selecties zijn de twee methodes het in 30 gevallen eens, maar bij "
                 "de sterkste nul keer; onder het gewone regime had poort 5 beide meetrijen "
                 "geblokkeerd. Derde: de drie prijsjachtbets van 20 dec sloten alle drie boven de "
                 "slotkoers (+5,8%, +8,7%, +10,7%), waarvan er één won.",
    "artifact": "https://claude.ai/artifact/CgKrXeWoXhN4gZR8eVbBXq",
    "dagrapport_markdown": "https://github.com/aistref/football/blob/main/runs/2026-12-21-run-a.dagrapport.md",
}
json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
print("bijgewerkt:", p)
