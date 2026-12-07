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

def add_detail(naam, note, **extra):
    e = S.setdefault(naam, {"status": "ok", "detail": []})
    det = e.setdefault("detail", [])
    if isinstance(det, str):
        det = [det]; e["detail"] = det
    det.append({"run": "B", "datum": "2026-12-07", "note": note, **extra})
    e["last_checked"] = "2026-12-07"

S["fotmob"]["status"] = "http_401_tiende_dag_vandaag_opnieuw_gemeten_door_run_b"
add_detail("fotmob",
    "Run B heeft het ZELF opnieuw gemeten en niet van Run A overgenomen: "
    "api/data/matches?date=20261207 en api/data/leagues?id=86&season=2026/2027 geven beide "
    "HTTP 401. Daarnaast is scripts/idcheck.py gedraaid zoals prompts/run-b.md eist: 33 van de "
    "33 fotmob_id's geeft 401, afsluitcode 1. Die afsluitcode komt deze run VOLLEDIG uit de "
    "401 en niet uit een fout id — alle 33 falen op dezelfde HTTP-status in plaats van er een "
    "op een lege stand. De id's van de Run B-runlijst zijn wel tegen data/coverage.json gelegd "
    "en kloppen (Serie B = 86, 2. Bundesliga = 146, Austrian = 38, Allsvenskan = 67).")
add_detail("the_odds_api",
    "OK. 17 /events-aanroepen voor 0 credits (x-requests-last 0) en 2 bulk-aanroepen "
    "(h2h+spreads+totals) à 3 credits. 9327 over, 10673 gebruikt deze maand. Geen sleutel "
    "afgewezen. VIJF competities van de Run B-runlijst hebben geen sportkey: CZE, CRO, HUN, "
    "ROU en de Keuken Kampioen Divisie — daar is BetExplorer de enige fixturebron.")
add_detail("betexplorer",
    "OK en deze run de belangrijkste bron van de dag: 17 competitieslugs opgevraagd, alle 17 "
    "antwoordden. BetExplorer leverde ZEVEN duels die The Odds API /events niet had (1 CRO, "
    "2 ROU, 4 KKD) — precies de vijf competities zonder sportkey. Zonder deze bron hadden die "
    "zeven stil als GEEN WEDSTRIJD in het rapport gestaan. Tijdzonecontrole: de labels van "
    "BetExplorer vallen exact samen met de UTC-stempels van /events (Burgos–Cadiz 'Today "
    "16:15' tegen 15:15Z = 16:15 NL), dus de labels staan in CET en de zeven aftraptijden uit "
    "deze bron zijn goed gelezen.")
add_detail("footballdata_couk",
    "OK, en de grens van de meetstand is opnieuw zichtbaar: van de vijf competities met een "
    "duel vandaag hebben er TWEE schoten (GRE/G1 en Segunda Division/SP2), heeft ROU alleen "
    "een extra-bestand zonder schoten, en zijn CRO en de Keuken Kampioen Divisie helemaal niet "
    "gedekt (footballdata.NOT_COVERED). Drie van de tien duels konden daardoor worden "
    "doorgerekend.")
add_detail("teamnames",
    "GAT GEVONDEN EN GEREPAREERD. meetstand.resolve koppelde 'Panetolikos Agrinio' en "
    "'Atromitos Athens' (de namen van The Odds API) niet aan 'Panetolikos' en 'Atromitos' (de "
    "namen bij football-data.co.uk): de difflib-verhouding is 0,733 tegen een grens van 0,75. "
    "Het Griekse duel kwam daardoor eerst als 'ploeg niet gevonden' uit de meetstand, en dat is "
    "onder deze storing niet te onderscheiden van een competitie die de bron werkelijk niet "
    "dekt. meetstand.resolve heeft nu een stap voor 'naam plus plaatsnaam', met vier gevallen in "
    "de selftest. Zelfde stille faalvorm als footballdata.NAME_ALIASES (2 dec) en het Serie B-id.",
    bevinding=True)
add_detail("understat",
    "niet opnieuw geprobeerd deze run; stand van 2 dec (onderhoudspagina) ongewijzigd "
    "overgenomen. Understat dekt geen enkele competitie van de Run B-runlijst, dus hij is hier "
    "geen kansbron en het opvragen zou geen gat dichten.")

d["last_run_run_b"] = {
    "run": "B", "date": "2026-12-07",
    "matches_in_window": 10, "analysed": 3, "truncated": 0, "bets": 0,
    "qualified_not_published": 0,
    "credits": "6 uitgegeven: 2 bulk-aanroepen (h2h+spreads+totals) a 3 credits voor de twee "
               "competities die de meetstand kon doorrekenen. De 17 /events-aanroepen voor de "
               "fixtures kostten 0. 9327 over.",
    "note": "MEETSTAND, tweede dag (par. 3). Niets in picks.jsonl, niets in shadow.jsonl, niets "
            "gemarkeerd voor een slotkoers. 10 duels in het inzetvenster, 3 doorgerekend op de "
            "schoten-xG-methode, 41 selecties in de koersband. Hoogste edge van de dag "
            "+11,04 pp (Panetolikos +0,25 @1,97 bij Pinnacle) tegen een lat van 12,0 pp: "
            "0,96 pp te kort. ZEVEN van de tien duels kwamen alleen van BetExplorer, omdat vijf "
            "competities van deze runlijst geen sportkey bij The Odds API hebben. Fotmob "
            "onveranderd 401, zelf gemeten. meetstand.resolve gerepareerd voor namen met een "
            "extra plaatsnaam.",
}
d["updated"] = NU
json.dump(d, open(P, "w"), indent=1, ensure_ascii=False)
print("bijgewerkt:", P)
print("fotmob status:", S["fotmob"]["status"])
