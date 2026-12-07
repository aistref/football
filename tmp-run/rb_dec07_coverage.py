"""Stage 3 — data/coverage.json bijwerken met de dekking die DEZE run per competitie heeft
nagetrokken (prompts/run-b.md: "Trek het per competitie na in Stage 3 en leg de uitkomst vast
in data/coverage.json"). Onder de meetstand is de xG-dekking van Fotmob niet te meten (401);
wat WEL te meten is, is of football-data.co.uk schoten heeft, en dat bepaalt vandaag alles.
Aanvullen, nooit overschrijven — de Fotmob-dekking van 20 sep blijft onaangeroerd.
"""
import json
from datetime import datetime, timezone
from scripts import footballdata, oddsapi

P = "data/coverage.json"
d = json.load(open(P))
C = d["competitions"]

RUNB = ["Czech First League (CZE)", "Greek Super League (GRE)", "Eliteserien (NOR)",
        "Allsvenskan (SWE)", "Croatian HNL (CRO)", "Hungarian NB I (HUN)",
        "Romanian SuperLiga (ROU)", "Segunda División (ESP)", "Serie B (ITA)",
        "2. Bundesliga (GER)", "Swiss Super League (SUI)", "Austrian Bundesliga (AUT)",
        "Keuken Kampioen Divisie (NED)", "English League One (ENG)", "English League Two (ENG)",
        "MLS (USA)", "Série A (BRA)"]

SPEELT = {"Greek Super League (GRE)", "Croatian HNL (CRO)", "Romanian SuperLiga (ROU)",
          "Segunda División (ESP)", "Keuken Kampioen Divisie (NED)"}

for naam in RUNB:
    e = C.setdefault(naam, {})
    spec = footballdata.competition_spec(naam)
    sk = oddsapi.sport_key(naam)
    e["meetstand_7_dec_2026"] = {
        "footballdata_spec": list(spec) if spec else None,
        "schoten": bool(spec and spec[0] == "main"),
        "meetstandmethode": ("schoten-xG" if spec and spec[0] == "main"
                             else "geen schoten" if spec else "niet gedekt door football-data.co.uk"),
        "oddsapi_sportkey": sk,
        "fixturebron_vandaag": ("The Odds API /events + BetExplorer" if sk
                                else "BetExplorer (ENIGE bron — geen sportkey)"),
        "speelde_vandaag": naam in SPEELT,
        "fotmob_id_gecontroleerd_tegen_coverage": e.get("fotmob_id"),
        "fotmob_xg_meetbaar": False,
        "note": "Fotmob geeft HTTP 401 (zesde dag), dus de xG-dekking van 20 sep 2026 is deze "
                "run NIET hermeten en blijft onaangeroerd staan. Wat hier is nagetrokken is de "
                "dekking van football-data.co.uk, want die bepaalt onder de meetstand of een "
                "duel doorgerekend kan worden.",
    }

d["updated"] = datetime.now(timezone.utc).isoformat()
notes = d.setdefault("_runb_meetstand_log", [])
notes.append({
    "datum": "2026-12-07", "run": "B",
    "note": "Van de zeventien competities op de Run B-runlijst hebben er ZES schoten bij "
            "football-data.co.uk (GRE/G1, Segunda Division/SP2, Serie B/I2, 2. Bundesliga/D2, "
            "League One/E2, League Two/E3) en ELF niet: CZE, CRO, HUN en de Keuken Kampioen "
            "Divisie zijn helemaal niet gedekt, en NOR, SWE, AUT, SUI, ROU, MLS en Serie A (BRA) "
            "staan in de extra-bestanden, die alleen uitslagen hebben. Onder de meetstand is dat "
            "de harde grens van de runlijst: elf van de zeventien competities zijn niet door te "
            "rekenen zolang Fotmob 401 geeft. Vandaag speelden er vijf, waarvan twee met schoten.",
    "sportkeys_ontbreken": ["Czech First League (CZE)", "Croatian HNL (CRO)",
                            "Hungarian NB I (HUN)", "Romanian SuperLiga (ROU)",
                            "Keuken Kampioen Divisie (NED)"],
})
json.dump(d, open(P, "w"), indent=1, ensure_ascii=False)
print("bijgewerkt:", P)
for naam in RUNB:
    m = C[naam]["meetstand_7_dec_2026"]
    print(f"  {naam:32s} {m['meetstandmethode']:38s} sportkey={'ja' if m['oddsapi_sportkey'] else 'NEE'}")
