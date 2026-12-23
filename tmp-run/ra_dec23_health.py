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
    s["last_checked"] = "2026-12-23"
    if rol:
        s["role"] = rol
    oud = s.get("detail")
    if isinstance(oud, dict):
        oud = oud.get("_eerder") or json.dumps(oud, ensure_ascii=False)
    s["detail"] = (f"{oud} || 23 dec (run A): {detail}" if oud else f"23 dec (run A): {detail}")


zet("fotmob", "http_403_tweeentwintigste_dag",
    "rechtstreeks gemeten op fetch_fixtures(2026-12-23): 'FotmobError: HTTP 403 op "
    "https://www.fotmob.com/api/data/matches?date=20261223'. Tweeentwintigste dag op rij. Gevolg "
    "voor deze run is deze keer NIHIL: er staat geen enkel duel van de runlijst in het "
    "inzetvenster, dus er viel niets door te rekenen waarvoor xG of context nodig was. "
    "settling.DayIndex viel voor de ene open schaduwrij terug op scripts/espn.py.")
zet("the_odds_api", "ok",
    "api_check.py: 25 actieve voetbalcompetities, 24 van de 36 sportkeys van de repo actief "
    "vandaag, quota 6.258 over / 13.742 gebruikt deze maand bij de start van de run. NIET actief "
    "o.a. Super Lig, Copa del Rey, Coppa Italia, Ekstraklasa, Danish Superliga, Eliteserien, MLS, "
    "2. Bundesliga en de Conference League. GEEN bulk-aanroep voor odds deze run: /events over 21 "
    "sportkeys gaf nul duels in het inzetvenster, dus er waren geen prijzen te kopen (0 credits). "
    "Wel 2 credits voor /scores op de Primeira Liga (tweede uitslagbron, zie hieronder) en 21 "
    "credits voor de slotkoers van de ene gemarkeerde schaduwrij van 22 dec. Stand na afloop: "
    "6.235.")
zet("espn_site_api", "ok",
    "achtste dag als uitslagbron en sinds 18 dec de PRIMAIRE in settling.DayIndex. De ene "
    "openstaande schaduwrij van 22 dec gekoppeld en afgewikkeld (Sporting CP - Estoril 3-1, FT), "
    "nul credits. Ook gebruikt als derde fixturecontrole: de daglijst van 23 dec geeft drie duels "
    "(sco.2 twee, gre.1 een) en geen daarvan staat op de runlijst van Run A; 24 dec is leeg.",
    rol="uitslagen + fixtures, PRIMAIRE bron voor settling.DayIndex sinds 18 dec")
zet("betexplorer", "ok",
    "als tweede fixturebron over alle 22 competities van de runlijst nagelopen: 212 komende "
    "duels, waarvan NUL met een tijdlabel van vandaag. Volledig eens met The Odds API /events, "
    "dus geen duel dat de een wel en de ander niet heeft. GEMETEN BEPERKING ongewijzigd: de "
    "fixturepagina toont uitsluitend KOMENDE duels, dus deze bron is geen uitslagbron.",
    rol="odds + fixtures (geen uitslagen)")
zet("footballdata_couk", "ok_loopt_een_dag_achter",
    "per hoofddivisie nagelopen: E0 en SP1 en P1 en T1 staan t/m 21 dec, I1 en D1 en N1 en B1 en "
    "SC0 t/m 20 dec, E1 t/m 19 dec, F1 t/m 13 dec. GEMETEN GEVOLG VOOR DE AFWIKKELING: de bron "
    "kan de duels van 22 dec nog NIET bevestigen - Sporting CP - Estoril staat er niet in. Anders "
    "dan gisteren is dit dus geen bruikbare tweede uitslagbron voor de afwikkeling van deze run; "
    "die rol is vandaag door The Odds API /scores vervuld. Voor de meetstand maakte het niet uit: "
    "er waren nul duels door te rekenen.")
zet("oddsapi_scores", "ok_nieuw_als_tweede_uitslagbron",
    "VOOR HET EERST GEBRUIKT als onafhankelijke tweede uitslagbron bij de afwikkeling. "
    "/sports/soccer_portugal_primeira_liga/scores/?daysFrom=1 kost 2 credits en bevestigt Sporting "
    "Lisbon - Estoril 3-1 exact, identiek aan ESPN. Waarom dit ertoe doet: football-data.co.uk "
    "loopt een dag achter en kan een afwikkeling van gisteren daarom structureel niet bevestigen, "
    "terwijl deze route dat wel kan, per competitie, voor 2 credits. Daarmee is settling.DayIndex "
    "vandaag niet op een bron blijven leunen.",
    rol="uitslagen, tweede route naast ESPN (2 credits per competitiedag)")
zet("understat", "foutpagina_geen_json",
    "UnderstatError op getLeagueData/EPL/2026: geen JSON, 26.719 bytes foutpagina. Onveranderd "
    "sinds 9 dec. Raakte deze run niets: nul duels in het venster.")
zet("prijsjacht", "ok_dag_8_geen_kalender",
    "NUL duels in het inzetvenster, dus nul prijzen, nul vergelijkingen en nul signalen. Dit is "
    "de DERDE nulronde op rij (1, 1, 4, 6, 0, 0, 0), maar hij is van een andere soort dan de twee "
    "ervoor: op 21 en 22 dec stonden er wel duels met Unibet-prijzen tegenover de eerlijke prijs "
    "en haalde geen enkele selectie de lat van 2,0%; vandaag was er niets te vergelijken. Lees "
    "deze dag dus NIET als een waarneming over Unibet NL. Stand van de echte bets onveranderd: 11 "
    "sinds 17 dec, +2,30 eenheden (+EUR 11,50), CLV +7,9% over 11 (t=+2,87).",
    rol="meetstand, tweede spoor (par. 3) + echte bets sinds 17 dec")
zet("verify_tweede_uitslagbron", "treffer_via_andere_route",
    "De controlestap gaf op football-data.co.uk GEEN treffer (de bron loopt een dag achter en "
    "heeft 22 dec nog niet), maar wel op The Odds API /scores. De afwikkeling van deze run staat "
    "daarmee op twee onafhankelijke bronnen. De stap blijft per run draaien zolang "
    "settling.DayIndex op een bron leunt.")

d["last_run_run_a"] = {
    "datum": "2026-12-23", "bets": 0, "duels_in_het_venster": 0, "doorgerekend": 0,
    "meetrijen": 0, "prijsjachtsignalen": 0,
    "bevinding": "Nul duels in het inzetvenster: de kerststop. Alle 22 competities van de "
                 "runlijst liggen stil en drie onafhankelijke bronnen zeggen dat - The Odds API "
                 "/events, BetExplorer en de ESPN-daglijst. De eerstvolgende duels van deze "
                 "runlijst zijn op 26 december (Premier League, Championship, Belgian Pro League "
                 "en Scottish Premiership); 24 en 25 december zijn ook leeg. Nul bets is hier "
                 "geen uitkomst van de poorten maar van de kalender, en dat is iets anders: er is "
                 "vandaag geen enkele waarneming over de methode bij gekomen. Wat er wel is "
                 "gemeten: football-data.co.uk loopt een dag achter en kon de afwikkeling van "
                 "gisteren niet bevestigen, waarna The Odds API /scores voor 2 credits als "
                 "tweede uitslagbron is ingezet - een route die deze repo nog niet gebruikte. De "
                 "ene schaduwrij van 22 dec (Estoril +2) is een push geworden op 3-1 en kreeg een "
                 "slotkoers van +0,2% CLV.",
}
json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
print("bijgewerkt:", p)
