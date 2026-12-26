"""Stage 6 — `data/coverage.json` bijwerken met de dekkingsmeting van Run B, 26 dec 2026."""
import json

p = "data/coverage.json"
d = json.load(open(p))
d["updated"] = "2026-12-26"
log = d.setdefault("_runb_meetstand_log", [])
log.append({
    "datum": "2026-12-26",
    "run": "B",
    "note": "Tweede Kerstdag. 25 duels in het inzetvenster over DRIE competities: English League "
            "One 12, English League Two 12 en Serie B 1. Alle drie zijn mmz4281-divisies bij "
            "football-data.co.uk (E2, E3, I2) en hebben dus schoten, dus 25 van de 25 duels zijn "
            "op de schoten-xG-methode doorgerekend en 25 ook op de splitsmethode. Geen enkel duel "
            "viel weg op 'geen schoten' of op een naamkoppeling. De dekkingsmeting per competitie "
            "is onveranderd: zes van de zeventien hebben schoten (E2, E3, I2, D2, SP2, GRE/G1); "
            "CRO en HUN hebben geen competition_spec, SUI en ROU alleen een extra-bestand zonder "
            "schoten. De veertien stille competities hebben alle veertien een hervattingsdatum "
            "met ploegnamen, gelezen op de BetExplorer-fixturetabel of de pagina eronder; de acht "
            "met nul fixturerijen gaven dezelfde datums als op 24 dec. idcheck.py over alle 33 "
            "fotmob_id's: HTTP 403 op alle 33, vijfentwintigste dag; geen id is stil uit de "
            "runlijst verdwenen.",
    "sportkeys_ontbreken": ["Czech First League (CZE)", "Croatian HNL (CRO)",
                            "Hungarian NB I (HUN)", "Romanian SuperLiga (ROU)",
                            "Keuken Kampioen Divisie (NED)"],
    "espn_codes_zonder_daglijst": {"cro.1": "HTTP 400, onveranderd sinds 22 dec",
                                   "hun.1": "HTTP 400, bestaat niet bij ESPN (bekend gat)"},
    "hervattingsdatums": {
        "Segunda División (ESP)": "2027-01-02", "Keuken Kampioen Divisie (NED)": "2027-01-08",
        "Greek Super League (GRE)": "2027-01-09", "Romanian SuperLiga (ROU)": "2027-01-15",
        "2. Bundesliga (GER)": "2027-01-15", "Swiss Super League (SUI)": "2027-01-16",
        "Croatian HNL (CRO)": "2027-01-19", "Austrian Bundesliga (AUT)": "2027-01-22",
        "Série A (BRA)": "2027-01-27", "Czech First League (CZE)": "2027-01-30",
        "Hungarian NB I (HUN)": "2027-01-30", "MLS (USA)": "2027-02-20",
        "Eliteserien (NOR)": "2027-03-13", "Allsvenskan (SWE)": "2027-04-04",
    },
})
json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
print("coverage.json bijgewerkt; _runb_meetstand_log heeft nu", len(log), "regels")
