"""Stage 6 — Run A 2 dec 2026. Vastleggen in data/run-state/.

NUL BETS, en de reden is een bronstoring en geen uitkomst van de analyse: er is vandaag GEEN
xG-bron (Fotmob 401, Understat geen JSON, xgscore nul regels, API_FOOTBALL_KEY met opzet
afwezig), en zonder xG kan `model.analyze_match` niet draaien. Poort 5 van §1 eist dat BEIDE
methodes de markt dezelfde kant op verslaan; met één methode is die poort structureel niet te
halen. Er is daarom geen enkele selectie doorgerekend en geen enkele kandidaat geboekt.

Wat er wel is gemeten staat per competitie in `fallback`: football-data.co.uk leeft, dekt 13 van
de 16 competities van deze runlijst en heeft schoten + schoten op doel over het lopende seizoen.
"""
import json
from datetime import date, datetime, timezone
from scripts import cups
from scripts.progress import load_or_start, mark, save
from scripts.ranking import max_deep_analyses, max_shortlist

DAY = date(2026, 12, 2)
rl = json.load(open("tmp-run/ra_dec02_runlist.json"))
s3 = json.load(open("tmp-run/ra_dec02_stage3.json"))
mee, buiten, per_comp = rl["mee"], rl["buiten"], rl["per_comp"]
fdcov = s3["fdcov"]

GEEN_XG = ("geen xG-bron: Fotmob HTTP 401 (x-mas-rejected: missing) op elk /api/data/-pad, "
           "Understat geeft geen JSON, xgscore levert nul regels, API_FOOTBALL_KEY met opzet "
           "afwezig (besluit 27 sep 2026). Zonder xG kan model.analyze_match niet draaien en is "
           "poort 5 (beide methodes dezelfde kant op) structureel niet te halen.")

state = load_or_start("a", DAY)
state["parameters"] = {
    "MAX_DEEP_ANALYSES": max_deep_analyses(DAY),
    "MAX_SHORTLIST": max_shortlist(DAY),
    "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
    "MAX_LIGHT_IN_SHORTLIST": 2, "MIN_ODDS": 1.30, "MAX_ODDS": 6.00,
    "dagsoort": DAY.strftime("%A"),
}
state["bronstoring"] = {
    "kern": "Fotmob levert niet meer: HTTP 401 met x-mas-rejected: missing",
    "sinds": "gemeten 2026-12-02 02:06 UTC; de run van 1 dec haalde Fotmob nog wel binnen",
    "paden_getest": ["/api/data/matches", "/api/data/leagues", "/api/data/matchDetails (via idcheck)"],
    "homepage": "HTTP 200 — het is de API die dichtgaat, niet de site",
    "gevolg": GEEN_XG,
    "niet_omzeild": "conform §3 'Niet doen' is er geen poging gedaan om de tokencontrole te "
                    "omzeilen; een alternatieve host natrekken is door de omgeving geweigerd.",
    "fixtures_deze_run": "The Odds API /events (0 credits) in plaats van fotmob.fetch_fixtures",
    "uitslagen_deze_run": "The Odds API /scores (2 credits per competitie, 10 in totaal)",
}
state["fallback_footballdata"] = {
    "status": "leeft", "bron": "football-data.co.uk",
    "dekt_van_de_runlijst": f"{sum(1 for n in mee if fdcov[n]['status'] == 'ok')} van {len(mee)}",
    "per_competitie": fdcov,
    "waarom_geen_bet": "levert uitslagen, schoten en schoten op doel — categorie-1-input onder "
                       "§4 — maar GEEN xG. Daarmee is alleen de splitsmethode te voeden, en "
                       "poort 5 eist twee methodes.",
}

comps = {}
for naam in mee:
    ms = per_comp.get(naam, [])
    if not ms:
        comps[naam] = {"status": "GEEN WEDSTRIJD", "matches": []}
        continue
    rows = []
    for m in ms:
        rows.append({
            "competition": naam, "match": f"{m['home']} – {m['away']}",
            "home": m["home"], "away": m["away"],
            "kickoff_utc": m["kickoff_utc"], "kickoff_nl": m["kickoff_nl"][-5:],
            "tier": "NONE", "markets": 0, "bet": False, "all_candidates": [],
            "markets_checked": {k: "niet opgevraagd — geen kansbron, dus geen selectie om door "
                                   "te rekenen (§2: data_tier NONE -> geen bet)"
                                for k in ("1X2", "DC", "DNB", "AH", "OU", "BTTS")},
            "tier_reason": GEEN_XG,
            "fallback": fdcov.get(naam, {}),
        })
    comps[naam] = {"status": "BUITEN DATADEKKING", "matches": rows,
                   "reason": GEEN_XG}
for naam in buiten:
    comps[naam] = {"status": "BUITEN DE RUNLIJST", "matches": [],
                   "reason": cups.reason(naam, DAY)}
state["competitions"] = comps
state["selectie_5b"] = {
    "kandidaten": 0, "boven_drempel": 0, "gepubliceerd": 0,
    "reden": "nul doorgerekende selecties — zie bronstoring. De lijstlengte bindt vandaag niet: "
             "er is geen rangorde om af te kappen.",
}
state["credits"] = {
    "markten_gekocht": {"geen": "er is geen enkele oddsmarkt voor de analyse ingekocht, omdat "
                                "er geen kansschatting tegenover te zetten was"},
    "uitgegeven": 10, "waaraan": "/scores voor Stage 0 (5 competities x 2 credits)",
    "over": 19967, "plafond_bereikt": False,
}
for naam, blok in comps.items():
    mark(state, naam, blok)
save(state)
print("run-state weggeschreven:", f"data/run-state/{DAY}-run-a.json")
print("competities:", len(comps), "· duels:", sum(len(c['matches']) for c in comps.values()))
for n, c in comps.items():
    if c["matches"]:
        print(f"  {n:28s} {c['status']} ({len(c['matches'])})")
