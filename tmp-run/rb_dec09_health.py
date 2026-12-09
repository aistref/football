"""Stage 3 — data/source-health.json bijwerken met wat DEZE run gemeten heeft (§6b-3).
Vereniging, niet overschrijven: de meting van Run A van vandaag blijft in `detail` staan en
die van Run B komt ernaast (§3 Stage -2, conflictregel voor source-health.json).
"""
import json
from datetime import datetime, timezone

P = "data/source-health.json"
d = json.load(open(P))
S = d["sources"]
NU = datetime.now(timezone.utc).isoformat()

SLEUTEL = "run_b_9_dec_2026"

def add_detail(naam, note, **extra):
    """Vereniging, nooit overschrijven: elke run krijgt zijn eigen sleutel in `detail`.
    De bestaande vorm is per bron anders (dict, list of str) en dat blijft zo — een oude
    str-vorm gaat als `_eerder` mee in de dict in plaats van weg."""
    e = S.setdefault(naam, {"status": "ok", "detail": {}})
    det = e.get("detail")
    if isinstance(det, str):
        det = {"_eerder": det}
    elif isinstance(det, list):
        det = {"_eerder": det}
    elif det is None:
        det = {}
    det[SLEUTEL] = {"run": "B", "datum": "2026-12-09", "note": note, **extra}
    e["detail"] = det
    e["last_checked"] = "2026-12-09"

S["fotmob"]["status"] = "http_401_achtste_dag_vandaag_opnieuw_gemeten_door_run_b"
add_detail("fotmob",
    "Run B heeft het ZELF opnieuw gemeten en niet van Run A overgenomen: "
    "api/data/matches?date=20261209, api/data/matches?date=20261210 en "
    "api/data/leagues?id=86&season=2025/2026 geven alle drie HTTP 401. Daarnaast is "
    "scripts/idcheck.py gedraaid zoals prompts/run-b.md eist: 33 van de 33 fotmob_id's geeft "
    "401, afsluitcode 1. Die afsluitcode komt deze run VOLLEDIG uit de 401 en niet uit een fout "
    "id — alle 33 falen op dezelfde HTTP-status in plaats van er een op een lege stand. De "
    "zeventien id's van de Run B-runlijst zijn wel tegen data/coverage.json gelegd en kloppen "
    "alle zeventien (Serie B = 86, niet 56). Achtste dag.")
add_detail("the_odds_api",
    "OK. 12 /events-aanroepen voor 0 credits (x-requests-last 0) en 2 bulk-aanroepen "
    "(h2h+spreads+totals) à 3 credits. 9270 over, 10730 gebruikt deze maand. Geen sleutel "
    "afgewezen. Coppa Italia staat vandaag weer als actieve sportkey (gisteren niet); dat is "
    "Run A's lijst. Vier niet-actieve keys over, waarvan twee op deze runlijst: Allsvenskan en "
    "Série A (BRA), beide met een afgelopen kalenderjaarseizoen. VIJF competities van de "
    "Run B-runlijst hebben geen sportkey: CZE, CRO, HUN, ROU en de Keuken Kampioen Divisie.")
add_detail("betexplorer",
    "OK — 17 competitieslugs opgevraagd, 15 antwoordden met een niet-lege lijst en twee met een "
    "lege (Allsvenskan en Série A, beide seizoen afgelopen; onafhankelijk bevestigd door de "
    "niet-actieve sportkey). Nul onparsebare tijdlabels op 136 rijen, met de helper "
    "betexplorer.kickoff_nl van 8 dec. Deze run was BetExplorer uitsluitend de tweede bron en "
    "niet de enige: hij bevestigde 8 van de 8 duels uit /events, alle acht op EXACT dezelfde "
    "aftraptijd, en voegde er geen toe. De vijf competities zonder sportkey hadden vandaag niets "
    "in het venster.")
add_detail("footballdata_couk",
    "OK, en voor het eerst sinds de meetstand begon kon ALLES worden doorgerekend: beide "
    "competities met een duel vandaag hebben schoten (Segunda División/SP2 en Serie B/I2), dus "
    "8 van de 8 duels. Geen enkel duel op 'geen schoten' of 'niet gedekt'.")
add_detail("teamnames",
    "GAT GEVONDEN EN GEREPAREERD, en het kostte vandaag bijna twee van de acht duels. "
    "meetstand.resolve koppelde 'Hellas Verona' en 'US Catanzaro 1929' (de namen van The Odds "
    "API) niet aan 'Verona' en 'Catanzaro' (de namen bij football-data.co.uk): de stap van 7 dec "
    "eist dat de kortere naam een BEGIN of een EIND van de langere is, en hier staat het extra "
    "woord vóór de plaatsnaam. difflib bleef op 0,67 en 0,57 steken. Zonder reparatie waren die "
    "twee duels met 'ploeg niet gevonden' uit de meting gevallen, en dat is onder deze storing "
    "niet te onderscheiden van een competitie die de bron werkelijk niet dekt. meetstand.resolve "
    "vergelijkt nu de woordVERZAMELINGEN, met twee remmen (precies één passende ploeg, en de "
    "overlap moet een woord van vier tekens of langer bevatten, zodat 'Celta B' niet aan elke "
    "ploeg met 'celta' blijft hangen). Zes nieuwe gevallen in de selftest. Zelfde stille "
    "faalvorm als footballdata.NAME_ALIASES (2 dec), de Griekse namen (7 dec) en het Serie B-id.",
    bevinding=True)
add_detail("understat",
    "niet opnieuw geprobeerd deze run; stand van vandaag uit Run A (HTTP 200 met een "
    "foutpagina) ongewijzigd overgenomen. Understat dekt geen enkele competitie van de "
    "Run B-runlijst, dus hij is hier geen kansbron en het opvragen zou geen gat dichten.")
add_detail("pinnacle_via_odds_api",
    "OK — Pinnacle noteerde in beide competities prijzen en levert vier van de 91 beste "
    "koersen van de dag. Zijn 1X2 is onder de meetstand de toets van stap 2 (§3 Stage 5): op "
    "Andorra CF – Mallorca zet hij de thuisploeg op 37,7% margevrij, tegen 68,1% van de "
    "schoten-xG-methode op de Draw No Bet en 20,0% van de splitsmethode op de 1X2.")

d["last_run_run_b"] = {
    "run": "B", "date": "2026-12-09",
    "matches_in_window": 8, "analysed": 8, "truncated": 0, "bets": 0,
    "qualified_not_published": 0,
    "credits": "6 uitgegeven: 2 bulk-aanroepen (h2h+spreads+totals) à 3 credits voor de twee "
               "competities met een duel vandaag. De 12 /events-aanroepen voor de fixtures "
               "kostten 0. 9270 over.",
    "note": "MEETSTAND, derde Run B-dag (§3). Niets in picks.jsonl. 8 duels in het inzetvenster, "
            "ALLE ACHT doorgerekend op de schoten-xG-methode — de eerste volledige dag van de "
            "meetstand — en 91 selecties in de koersband. Drie selecties boven de lat van "
            "12,0 pp, alle drie in hetzelfde duel (Andorra CF – Mallorca); daarvan gaat er één "
            "als meetrij naar shadow.jsonl met meten=true: Draw No Bet Andorra CF @1,8722 bij "
            "Matchbook, +14,65 pp. De twee methodes zijn het maar op 40 van de 91 selecties eens "
            "over het teken (44% tegen 59% gisteren) en op twee duels op NUL van de selecties. "
            "Fotmob onveranderd 401, zelf gemeten. meetstand.resolve gerepareerd voor een extra "
            "woord vóór de plaatsnaam; zonder die reparatie waren 2 van de 8 duels stil uit de "
            "meting gevallen.",
}
d["updated"] = NU
json.dump(d, open(P, "w"), indent=1, ensure_ascii=False)
print("bijgewerkt:", P)
print("fotmob status:", S["fotmob"]["status"])
