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
    s["last_checked"] = "2026-12-18"
    if rol:
        s["role"] = rol
    oud = s.get("detail")
    if isinstance(oud, dict):
        oud = oud.get("_eerder") or json.dumps(oud, ensure_ascii=False)
    s["detail"] = (f"{oud} || 18 dec (run A): {detail}" if oud else f"18 dec (run A): {detail}")


zet("fotmob", "http_403_zeventiende_dag",
    "opnieuw gemeten op de daglijst van vandaag: HTTP 403 op api/data/matches?date=20261218. "
    "Zeventiende dag op rij. Gevolg voor deze run: geen xG, geen context (poort 7 niet meetbaar), "
    "geen marktvorm, geen voorbeschouwingsblok (par. 6b-5i) en geen uitslagen. Dat laatste is sinds "
    "vandaag niet langer fataal voor de logboeken: settling.DayIndex valt terug op scripts/espn.py.")
zet("the_odds_api", "ok",
    "api_check.py: 30 actieve voetbalcompetities, 25 van de 36 sportkeys van de repo actief vandaag, "
    "quota 6.844 over / 13.156 gebruikt deze maand. NIET actief o.a. Copa del Rey, Coppa Italia, FA "
    "Cup, Ekstraklasa, Danish Superliga en de Conference League (die laatste speelde gisteren zijn "
    "laatste ronde). Zes bulk-aanroepen (h2h+spreads+totals, regio eu) à 3 credits = 18; /events over "
    "21 sportkeys kostte 0; 31 credits voor drie slotkoersen van picks en 21 voor twee schaduwrijen.")
zet("espn_site_api", "ok_en_vanaf_vandaag_in_settling_DayIndex",
    "derde dag op rij als uitslagbron (24 duels over 18 codes voor 17 dec; twee van de vijf "
    "openstaande rijen moesten met de hand worden gekoppeld, op 'Pafos FC' tegen 'Pafos' en "
    "\"Inter Club d'Escaldes\" tegen \"Inter D'Escaldes\"). EN VANAF VANDAAG IN DE KETEN: "
    "scripts/espn.py levert een daglijst in de vorm van fotmob.fetch_fixtures en settling.DayIndex "
    "valt erop terug zodra Fotmob gooit. Dat wikkelde in één run 405 rijen in calibration.jsonl af "
    "(504 open -> 99), 23 in context-log.jsonl (29 open -> 6) en schreef 574 eindstanden weg in "
    "data/run-state/ voor margins.py. Nul credits. Dagcache in data/cache/espn/ (gitignored); "
    "pol.1 en por.2 geven HTTP 400 en staan niet in espn.COMPETITIES.",
    rol="uitslagen + fixtures, terugval voor settling.DayIndex")
zet("betexplorer", "ok",
    "alle acht duels van vandaag bevestigd (zes exact, twee via meetstand.resolve), en geen duel dat "
    "The Odds API /events niet ook had. Marktgemiddelde 1X2 voor het kalibratieblok van par. 6e.",
    rol="odds + fixtures")
zet("footballdata_couk", "ok_en_vandaag_volledig",
    "alle zes spelende competities staan in de mmz4281-divisies MET schotenkolommen (I1, D1, E1, N1, "
    "B1, T1), dus de meetstand rekende 8 van 8 duels door — de eerste volledige dag sinds 13 dec. "
    "Dat ligt aan de kalender en niet aan de bron: gisteren waren vier van de vijf spelende "
    "competities een toernooi dat deze bron niet kent. Eén naamkoppeling ontbrak nog ('Amed SK' "
    "tegen 'Amedspor'); die alias staat nu in teamnames.ALIASES.")
zet("understat", "foutpagina_geen_json",
    "getLeagueData/EPL/2026 geeft 26.719 bytes zonder bruikbare JSON. Onveranderd sinds 9 dec.")
zet("prijsjacht", "ok_dag_3_een_signaal_een_bet",
    "acht duels met prijzen, Pinnacle op alle acht, Unibet NL op alle acht, vertaler nergens nodig "
    "(elke beste Unibet-selectie staat op een markt en lijn die Pinnacle zelf noteert). EEN signaal: "
    "SC Telstar - Willem II, 2 @ 4,70, +6,94% boven eerlijk — de hoogste EV sinds 16 dec. Dat is een "
    "bet van één eenheid; BETS_PER_RUN bond niet. De tweede staat op +1,32% en dus onder de lat, dus "
    "er gaat vandaag ook geen prijsjachtrij als schaduw mee.",
    rol="meetstand, tweede spoor (par. 3) + echte bets sinds 17 dec")

d["last_run_run_a"] = {
    "datum": "2026-12-18", "bets": 1, "duels_in_het_venster": 8, "doorgerekend": 8,
    "meetrijen": 2, "prijsjachtsignalen": 1,
    "bevinding": "settling.DayIndex heeft een tweede uitslagenroute (scripts/espn.py); "
                 "calibration.jsonl van 504 naar 99 open rijen, context-log van 29 naar 6, "
                 "574 eindstanden weggeschreven voor margins.py. recalibrate.fitted_through "
                 "blijft op 2026-12-01 staan: onder de meetstand is er geen p_xg en dus geen "
                 "p_mean, en dat gat gaat pas dicht als Fotmob terugkomt.",
    "artifact": "https://claude.ai/artifact/T3Ff6Dk4ApgRTFLcMmFb7G",
}
json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
print("bijgewerkt:", p)
