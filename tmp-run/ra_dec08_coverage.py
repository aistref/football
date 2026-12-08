"""`data/coverage.json` bijwerken met wat deze run over de dekking heeft gemeten (§3 Stage 3).
Eén logregel per run in `_runa_meetstand_log`, naast de bestaande van Run B, en de twee
competities die vandaag echt zijn aangeraakt krijgen hun `notes` aangevuld.
"""
import json
from datetime import datetime, timezone

P = "data/coverage.json"
c = json.load(open(P))
NOW = datetime.now(timezone.utc).isoformat()

c.setdefault("_runa_meetstand_log", []).append({
    "datum": "2026-12-08",
    "run": "A",
    "note": "Van de zestien competities op de Run A-runlijst (zes bekers staan in de eerste "
            "seizoenshelft buiten de lijst) speelden er vandaag TWEE: de Championship (8 duels) "
            "en de UEFA Champions League (9 duels). De Championship heeft schoten bij "
            "football-data.co.uk (E1) en is volledig doorgerekend. De Champions League is onder "
            "de meetstand NIET door te rekenen en dat is een structurele grens, geen storing: "
            "football-data.co.uk dekt uitsluitend nationale competities, dus er is geen "
            "competitiegemiddelde om op te normaliseren en geen `interleague`-omrekening mogelijk "
            "zonder Fotmob (die 401 geeft). Van de drie UEFA-toernooien op deze runlijst geldt "
            "dat alle drie; zolang Fotmob dicht is, valt élke Europese speelronde buiten de "
            "meting. Vandaag is dat 9 van de 17 duels van de dag.",
    "doorgerekend": ["Championship (ENG)"],
    "buiten_datadekking": ["UEFA Champions League"],
})

ch = c["competitions"].get("Championship (ENG)")
if ch is not None:
    ch["notes"] = (ch.get("notes") or "") + (
        "Run A 8 dec 2026 (MEETSTAND): 8 duel(s) in het venster, alle acht doorgerekend op de "
        "schoten-xG-methode van football-data.co.uk (E1, main-bestand, mét schoten) en alle acht "
        "op tier LIGHT — schoten en splits komen uit hetzelfde bestand en zijn dus geen twee "
        "ONAFHANKELIJKE inputs (§4). 115 selecties in de koersband, vier boven de meetlat van "
        "12,0 pp en alle vier in Queens Park Rangers – Wolverhampton Wanderers. GEEN BETS (de "
        "meetstand publiceert niets); één meetrij naar het schaduwlogboek. ")
    ch["last_checked"] = "2026-12-08"

ucl = c["competitions"].get("UEFA Champions League")
if ucl is not None:
    ucl["notes"] = (ucl.get("notes") or "") + (
        "Run A 8 dec 2026 (MEETSTAND): 9 duel(s) in het venster, door The Odds API /events én "
        "BetExplorer bevestigd, en alle negen BUITEN DATADEKKING. Reden: de meetstand rekent met "
        "football-data.co.uk en die bron dekt geen kruis-grenstoernooi, dus `meetstand."
        "xg_proxy_probs` geeft 'geen schoten bij football-data.co.uk voor deze competitie' en "
        "`split_probs` 'competitie niet gedekt'. De route van §4 'Kruis-grens' (scripts/"
        "interleague.py) heeft de Fotmob-standen van het laatst afgeronde seizoen nodig en die "
        "geeft 401. Er zijn daarom geen prijzen ingekocht voor deze negen duels. Dit is de eerste "
        "Europese speelronde onder de meetstand en ze legt de grens bloot: zolang Fotmob dicht "
        "is, valt élk Europees duel buiten de meting. ")
    ucl["last_checked"] = "2026-12-08"

c["updated"] = NOW
json.dump(c, open(P, "w"), indent=1, ensure_ascii=False)
print("bijgewerkt:", P)
