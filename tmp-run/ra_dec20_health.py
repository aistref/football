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
    s["last_checked"] = "2026-12-20"
    if rol:
        s["role"] = rol
    oud = s.get("detail")
    if isinstance(oud, dict):
        oud = oud.get("_eerder") or json.dumps(oud, ensure_ascii=False)
    s["detail"] = (f"{oud} || 20 dec (run A): {detail}" if oud else f"20 dec (run A): {detail}")


zet("fotmob", "http_403_negentiende_dag",
    "opnieuw gemeten via settling.DayIndex: 'FotmobError: HTTP 403 op "
    "api/data/matches?date=20261219'. Negentiende dag op rij. Gevolg voor deze run: geen xG, geen "
    "context (poort 7 niet meetbaar), geen marktvorm, geen voorbeschouwingsblok (par. 6b-5i) en "
    "geen uitslagen; settling.DayIndex viel voor alle veertien open regels terug op scripts/espn.py.")
zet("the_odds_api", "ok",
    "api_check.py: 30 actieve voetbalcompetities, 25 van de 36 sportkeys van de repo actief "
    "vandaag, quota 6.636 over / 13.364 gebruikt deze maand. NIET actief o.a. Copa del Rey, Coppa "
    "Italia, FA Cup, Ekstraklasa, Danish Superliga, MLS en de Conference League. Negen "
    "bulk-aanroepen (h2h+spreads+totals, regio eu) à 3 credits = 27; /events over 21 sportkeys "
    "kostte 0; 33 credits voor drie slotkoersen van picks en 97 voor zeven schaduwrijen. "
    "Pinnacle en Unibet NL noteerden alle 34 duels, dus de vertaler was nergens nodig.")
zet("espn_site_api", "ok_maar_enige_uitslagbron",
    "vijfde dag als uitslagbron en sinds 18 dec de PRIMAIRE in settling.DayIndex. Alle veertien "
    "open regels van 19 dec gekoppeld en afgewikkeld, alle veertien op FT. Nul credits. LET OP: "
    "daarmee is er deze run GEEN onafhankelijke tweede uitslagbron geweest — football-data.co.uk "
    "loopt tot en met 14 dec en BetExplorer heeft geen uitslagroute. Zie "
    "bronstoring.tweede_uitslagbron_ontbreekt in data/run-state/2026-12-20-run-a.json.",
    rol="uitslagen + fixtures, PRIMAIRE bron voor settling.DayIndex sinds 18 dec")
zet("betexplorer", "ok",
    "alle 34 duels van vandaag bevestigd als tweede fixturebron (10 exact op teamnames.norm, 5 via "
    "is_abbreviation, 19 via aftraptijd plus naamgelijkenis) en geen duel dat The Odds API /events "
    "niet ook had. Marktgemiddelde 1X2 voor het kalibratieblok van par. 6e. GEMETEN BEPERKING: de "
    "fixturepagina toont uitsluitend KOMENDE duels, dus deze bron is geen uitslagbron en kan de "
    "ESPN-afwikkeling niet controleren.",
    rol="odds + fixtures (geen uitslagen)")
zet("footballdata_couk", "ok_maar_vijf_dagen_achter",
    "alle negen spelende competities staan in de mmz4281-divisies MET schotenkolommen (E0, I1, "
    "SP1, D1, N1, P1, B1, T1, SC0), dus de meetstand rekende 34 van 34 duels door — tweede "
    "volledige dag op rij. GEMETEN BEPERKING: de reeks loopt tot en met 14 december (nagemeten op "
    "PL, Eredivisie, Championship en Serie A: nul duels op 19 dec), dus deze bron kon de uitslagen "
    "van gisteren niet bevestigen. Trekt normaal begin van de week bij.")
zet("understat", "foutpagina_geen_json",
    "getLeagueData geeft geen bruikbare JSON. Onveranderd sinds 9 dec.")
zet("prijsjacht", "ok_dag_5_zes_signalen_drie_bets",
    "34 duels met prijzen, Pinnacle op alle 34, Unibet NL op alle 34, vertaler nergens nodig. ZES "
    "signalen boven de lat van 2,0% — de ruimste oogst sinds 16 dec (1, 1, 4, 6). Drie worden een "
    "bet: NEC Nijmegen - ADO Den Haag X @5,30 (+4,62%), Go Ahead Eagles - Ajax 1 @5,50 (+4,23%) en "
    "Sunderland - Crystal Palace X @3,55 (+3,54%). BETS_PER_RUN (3) bond voor de tweede keer; de "
    "overige drie (Celta - Atletico, Union Berlin - Hoffenheim, Arsenal - Man United) gaan als "
    "schaduwrij met meten=true mee. Alle zes zijn een 1X2: Unibet NL levert bij The Odds API "
    "alleen h2h en totals, en op de totals-kant haalde niets de lat.",
    rol="meetstand, tweede spoor (par. 3) + echte bets sinds 17 dec")

d["last_run_run_a"] = {
    "datum": "2026-12-20", "bets": 3, "duels_in_het_venster": 34, "doorgerekend": 34,
    "meetrijen": 6, "prijsjachtsignalen": 6,
    "bevinding": "De drie meetrijen die voor een slotkoers zijn gemarkeerd, zijn ook de drie "
                 "grootste afwijkingen tegenover de de-vigde Pinnacle-kans (Rangers - Hearts "
                 "-22,33 pp, Feyenoord - Twente -16,03, PSV - Zwolle -15,20). Dat volgt uit de "
                 "rangschikking zelf, maar het is de waarneming waar par. 1g voor waarschuwt. "
                 "Tweede bevinding: sinds 18 dec is ESPN zowel de primaire als de ENIGE "
                 "uitslagbron, want football-data.co.uk loopt vijf dagen achter en BetExplorer "
                 "heeft geen uitslagroute.",
    "artifact": "https://claude.ai/artifact/X97gu8QtDqJha3R4z963QU",
    "dagrapport_markdown": "https://github.com/aistref/football/blob/main/runs/2026-12-20-run-a.dagrapport.md",
}
json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
print("bijgewerkt:", p)
