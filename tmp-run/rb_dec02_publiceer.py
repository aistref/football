"""Stage 6 — Run B 2 dec 2026. Vastleggen in data/run-state/.

Nul bets: er is geen xG-bron (Fotmob HTTP 401), dus elke wedstrijd staat op data_tier NONE en
er is geen enkele markt ingekocht om een kansschatting tegen af te zetten. Dit script schrijft
de veertien duels met de reden erbij weg, zodat progress.py verify groen staat en report.py de
dekkingsrapportage en de lege standen van §5 kan renderen.
"""
import json
from datetime import date, datetime, timezone
from scripts import ranking
from scripts.progress import load_or_start, mark, save

DAY = date(2026, 12, 2)
rl = json.load(open("tmp-run/rb_dec02_runlist.json"))
s3 = json.load(open("tmp-run/rb_dec02_stage3.json"))
per_comp, RUNLIST = rl["per_comp"], rl["runlist"]
fdcov = s3["fdcov"]

TIER_REASON = (
    "geen xG-bron: Fotmob HTTP 401 (x-mas-rejected: missing) op elk /api/data/-pad, Understat "
    "geeft geen JSON, xgscore levert nul regels, API_FOOTBALL_KEY met opzet afwezig (besluit "
    "27 sep 2026). Zonder xG kan model.analyze_match niet draaien en is poort 5 (beide methodes "
    "dezelfde kant op) structureel niet te halen."
)
MARKT_REDEN = ("niet opgevraagd — geen kansbron, dus geen selectie om door te rekenen "
               "(§2: data_tier NONE -> geen bet)")
MARKTEN = ("1X2", "DC", "DNB", "AH", "OU", "BTTS")

state = load_or_start("b", DAY)
state["parameters"] = {
    "MAX_DEEP_ANALYSES": ranking.max_deep_analyses(DAY),
    "MAX_SHORTLIST": ranking.max_shortlist(DAY),
    "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
    "MAX_LIGHT_IN_SHORTLIST": 2, "MIN_ODDS": 1.30, "MAX_ODDS": 6.00,
    "dagsoort": DAY.strftime("%A"),
}
state["bronstoring"] = {
    "kern": "Fotmob levert niet meer: HTTP 401 met x-mas-rejected: missing",
    "sinds": "door Run A gemeten op 2026-12-02 02:06 UTC; door Run B opnieuw gemeten op 03:0x UTC — onveranderd",
    "paden_getest": ["/api/data/matches?date=20261202", "/api/data/leagues?id=<33 id's via idcheck.py>", "/api/matches (HTTP 404)"],
    "homepage": "HTTP 200 (315.787 bytes) — het is de API die dichtgaat, niet de site",
    "gevolg": TIER_REASON,
    "niet_omzeild": "conform §3 Stage 3 'Niet doen' is er geen headless browser, challenge-solver of proxy ingezet.",
    "fixtures_deze_run": "The Odds API /events (0 credits) voor de twaalf competities met sportkey; BetExplorer /fixtures/ voor de vijf zonder",
    "uitslagen_deze_run": "niet nodig — ledger.py open en shadow.py open gaven beide nul open regels (Run A heeft vanmorgen alles afgewikkeld via /scores)",
}
state["fallback_footballdata"] = {
    "status": "leeft",
    "bron": "football-data.co.uk",
    "dekt_van_de_runlijst": f"{sum(1 for c in fdcov.values() if c['status'] == 'ok')} van {len(RUNLIST)}",
    "dekt_van_vandaag": f"{sum(len(per_comp[n]) for n in s3['fd_dekt'])} van {sum(len(per_comp[n]) for n in s3['actief'])} duels",
    "let_op": ("de twee competities die vandaag gedekt zijn (MLS en Série A BRA) komen uit de "
               "new/-bestanden en hebben GEEN schoten — alleen uitslagen. Dat is de dunste "
               "invoer van de drie soorten die deze bron levert."),
    "per_competitie": fdcov,
}

comps = {}
for naam in RUNLIST:
    rows = per_comp.get(naam, [])
    if not rows:
        comps[naam] = {"status": "GEEN WEDSTRIJD", "matches": []}
        continue
    ms = []
    for r in rows:
        ms.append({
            "competition": naam,
            "match": f"{r['home']} – {r['away']}",
            "home": r["home"], "away": r["away"],
            "kickoff_utc": r.get("kickoff_utc"),
            "kickoff_nl": (r.get("kickoff_nl") or "").split(" ")[-1] or r.get("when"),
            "kickoff_label": r.get("kickoff_nl") or r.get("when"),
            "tier": "NONE", "markets": 0, "bet": False, "all_candidates": [],
            "markets_checked": {m: MARKT_REDEN for m in MARKTEN},
            "tier_reason": TIER_REASON,
            "odds_1x2_marktgemiddelde": r.get("odds_1x2_avg"),
            "fixture_bron": rl["bron"][naam],
            "fallback": fdcov.get(naam),
        })
    comps[naam] = {"status": "BUITEN DATADEKKING", "matches": ms}

state["competitions"] = comps
state["selectie_5b"] = {
    "kandidaten": 0, "boven_drempel": 0, "gepubliceerd": 0,
    "reden": ("nul doorgerekende selecties — zie bronstoring. De lijstlengte bindt vandaag niet: "
              "er is geen rangorde om af te kappen."),
}
state["credits"] = {
    "markten_gekocht": {"geen": "geen enkele oddsmarkt voor de analyse ingekocht — er was geen kansschatting om ertegen af te zetten"},
    "uitgegeven": 0,
    "waaraan": "/events voor de fixtures kost 0 credits (x-requests-last: 0 bij alle twaalf aanroepen); geen /scores nodig want er stond niets open",
    "over": 19967, "plafond_bereikt": False,
}
for naam in RUNLIST:
    mark(state, naam, comps[naam])
save(state)
tot = sum(len(c["matches"]) for c in comps.values())
print("run-state geschreven:", tot, "duels ·",
      sum(1 for c in comps.values() if c["status"] == "BUITEN DATADEKKING"), "competities met duels ·",
      sum(1 for c in comps.values() if c["status"] == "GEEN WEDSTRIJD"), "zonder")
print("MAX_DEEP_ANALYSES:", state["parameters"]["MAX_DEEP_ANALYSES"],
      "· MAX_SHORTLIST:", state["parameters"]["MAX_SHORTLIST"],
      "· afgekapt:", max(0, tot - state["parameters"]["MAX_DEEP_ANALYSES"]))
