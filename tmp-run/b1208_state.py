"""Run B 8 dec 2026 — data/run-state/2026-12-08-run-b.json opbouwen."""
import json, os, sys
from datetime import date
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from scripts import model, meetstand, ranking
from scripts.progress import load_or_start, mark, save

HERE = os.path.dirname(__file__)
DAY = date(2026,12,8)
win = json.load(open(f"{HERE}/b1208_window.json"))
probs = {f"{r['home']}|{r['away']}": r for r in json.load(open(f"{HERE}/b1208_probs.json"))}
sel = json.load(open(f"{HERE}/b1208_select.json"))
rows = json.load(open(f"{HERE}/b1208_shadowrows.json"))

RUNLIST = list(win.keys())
EERSTVOLGEND = {
 'Czech First League (CZE)': '12.12. 15:00', 'Greek Super League (GRE)': '12.12. 16:00',
 'Eliteserien (NOR)': '13.12. 17:00', 'Allsvenskan (SWE)': 'seizoen afgelopen (laatste duels 29.11)',
 'Croatian HNL (CRO)': '12.12. 15:00', 'Hungarian NB I (HUN)': '12.12. 14:30',
 'Romanian SuperLiga (ROU)': '11.12. 19:00', 'Segunda División (ESP)': '11.12. 20:30',
 '2. Bundesliga (GER)': '11.12. 18:30', 'Swiss Super League (SUI)': '12.12. 18:00',
 'Austrian Bundesliga (AUT)': 'winterstop — eerstvolgende 23.01.2027 17:00',
 'English League One (ENG)': '10.12. 21:00', 'English League Two (ENG)': '12.12. 13:30',
 'MLS (USA)': '13.12. 00:30 NL (hoort bij de run van 12 dec, §3 Stage 1)',
 'Série A (BRA)': 'seizoen afgelopen (laatste duels 03.12)',
}
KO_UTC = {"2026-12-08T12:30:00+01:00":"2026-12-08T11:30:00Z",
          "2026-12-08T15:00:00+01:00":"2026-12-08T14:00:00Z",
          "2026-12-08T17:15:00+01:00":"2026-12-08T16:15:00Z",
          "2026-12-08T19:30:00+01:00":"2026-12-08T18:30:00Z",
          "2026-12-08T18:45:00+01:00":"2026-12-08T17:45:00Z"}
BX_1X2 = {m['home']+'|'+m['away']: m['odds'] for c in win for m in win[c]['bx']}

def devig(odds):
    if not odds: return None
    inv = [1/o for o in odds]
    tot = sum(inv)
    return [round(i/tot, 5) for i in inv]

comps = {}
for comp in RUNLIST:
    w = win[comp]
    duels = w['bx'] or w['events']
    if not duels:
        comps[comp] = {"status": "GEEN WEDSTRIJD", "matches": [],
            "note": f"geen duel in het inzetvenster; eerstvolgende {EERSTVOLGEND[comp]}. "
                    f"BetExplorer gaf {w['bx_total']} komende duel(en)"
                    + (f", The Odds API /events {w['ev_total']}" if w['sport_key'] else " (geen sportkey bij The Odds API)")}
        continue
    ms = []
    for m in sorted(duels, key=lambda x: x['kickoff_nl']):
        h, a = m['home'], m['away']
        key = f"{h}|{a}"
        rec = probs.get(key)
        mm = {"competition": comp, "match": f"{h} – {a}", "home": h, "away": a,
              "kickoff_utc": KO_UTC[m['kickoff_nl']], "kickoff_nl": m['kickoff_nl'][11:16],
              "fixture_bron": ("The Odds API /events + BetExplorer" if w['events'] and w['bx']
                               else "BetExplorer (geen sportkey bij The Odds API)"),
              "bet": False, "playable": True, "source_day": "2026-12-08"}
        if rec and rec.get('xg'):
            cand = [r for r in sel['selecties'] if r['match'] == f"{h} – {a}"]
            pw = sel['per_wedstrijd'][f"{h} – {a}"]
            mm.update({
              "tier": "LIGHT", "meetstand_methode": "schoten-xG",
              "lambdas": {"schoten_xg": [rec['xg']['lam_h'], rec['xg']['lam_a']],
                          "splits_gelogd": [rec['split']['lam_h'], rec['split']['lam_a']] if rec.get('split') else None},
              "p_1x2_schoten_xg": [rec['xg']['p_home'], rec['xg']['p_draw'], rec['xg']['p_away']],
              "p_split_1x2": [rec['split']['p_home'], rec['split']['p_draw'], rec['split']['p_away']] if rec.get('split') else None,
              "markets_checked": pw['markets_checked'],
              "odds_1x2": BX_1X2.get(key),
              "odds_1x2_bron": "BetExplorer — marktgemiddelde; beste prijs per selectie uit The Odds API",
              "all_candidates": [{
                 "market": c['market_base'], "selection": c['selection'],
                 "odds": round(c['odds'],4), "odds_raw": c['raw_odds'],
                 "odds_source": f"The Odds API — beste prijs {c['book']}",
                 "my_prob": round(c['my_prob'],5), "implied": round(c['implied'],5),
                 "edge_pp": c['edge_pp'], "edge_xg": c['edge_pp'],
                 "edge_split": c['edge_split'],
                 "p_split": None if c['p_split'] is None else round(c['p_split'],5),
                 "score": round(model.selection_score(c['edge_pp'], c['my_prob'], "LIGHT"),4),
                 "failed_gate": None if c['edge_pp'] >= meetstand.LAT_PP else "meetstand_lat",
                 "poorten": {"odds": True, "tweede_methode": None, "context": None,
                             "robuustheid": None, "meetstand_lat": c['edge_pp'] >= meetstand.LAT_PP},
                 "herijking_toegepast": False,
              } for c in sorted(cand, key=lambda x: -x['edge_pp'])],
              "calibration": {
                  "market": devig(BX_1X2.get(key)),
                  "p_xg_schoten": [rec['xg']['p_home'], rec['xg']['p_draw'], rec['xg']['p_away']],
                  "p_split": ([rec['split']['p_home'], rec['split']['p_draw'], rec['split']['p_away']]
                              if rec.get('split') else None),
                  "bron_markt": "BetExplorer-marktgemiddelde, de-vigd (§6e)",
                  "let_op": ("p_xg ONTBREEKT met opzet: Fotmob geeft 401, dus de gewone xG-methode is deze "
                             "run niet gedraaid. p_xg_schoten is de meetstandmethode en een andere populatie.")},
              "lambdas_meetstand": {"schoten_xg": [rec['xg']['lam_h'], rec['xg']['lam_a']],
                  "splits_gelogd": ([rec['split']['lam_h'], rec['split']['lam_a']] if rec.get('split') else None),
                  "p_over_2_5_schoten_xg": rec['xg']['p_over25'],
                  "p_btts_schoten_xg": rec['xg']['p_btts']},
              "voorbeschouwing": None,
              "marktvorm": {"status": "niet beschikbaar",
                  "reden": "marketform leest de uitslagenreeks uit de Fotmob-competitierespons; die geeft 401"},
              "datarijkdom": {"status": "niet berekend",
                  "reden": "leunt volledig op Fotmob (selectiecontinuïteit, opstelling, uitvallers, vorm) — HTTP 401"},
              "context": {"status": "niet opgehaald", "reden": "Fotmob 401 — poort 7 niet meetbaar (meetstand)"},
              "niveau": {"route": "niet van toepassing",
                  "reden": "de meetstand rekent niet met league_level: xg_proxy_probs blendt het lopende seizoen zelf met het vorige (K = model.CREDIBILITY_K) en gebruikt het doelpuntgemiddelde van football-data.co.uk als noemer"},
            })
        else:
            mm.update({"tier": "NONE", "meetstand_methode": None,
                "meetstand": "geen schoten",
                "reden": (rec['xg_why'] if rec else "niet doorgerekend"),
                "split_reden": (rec['split_why'] if rec else None),
                "markets_checked": {},
                "odds_1x2": BX_1X2.get(key),
                "odds_1x2_bron": "BetExplorer — marktgemiddelde (geen sportkey bij The Odds API)"})
        ms.append(mm)
    done = [m for m in ms if m['tier'] != 'NONE']
    comps[comp] = {"status": "GEANALYSEERD" if done else "BUITEN DATADEKKING",
                   "matches": ms,
                   "note": (f"{len(ms)} duel(s), meetstand op schoten-xG (football-data I2), 0 bets"
                            if done else
                            f"{len(ms)} duel(s). football-data.co.uk dekt deze competitie niet "
                            f"(footballdata.NOT_COVERED) en Fotmob geeft 401 — geen kansinput, "
                            f"niet doorgerekend en geen prijzen ingekocht")}

state = load_or_start('b', DAY)
state['competitions'] = comps
state['parameters'] = {
  "MAX_DEEP_ANALYSES": ranking.max_deep_analyses(DAY),
  "MAX_SHORTLIST": ranking.max_shortlist(DAY),
  "EDGE_THRESHOLD_FULL": 8.0, "EDGE_THRESHOLD_LIGHT": 16.0,
  "MIN_ODDS": 1.30, "MAX_ODDS": 6.00, "dagsoort": "dinsdag",
  "meetstand_LAT_PP": meetstand.LAT_PP,
  "meetstand_MAX_METEN_PER_RUN": meetstand.MAX_METEN_PER_RUN,
  "opmerking": "MAX_SHORTLIST en de twee drempels staan hier voor de volledigheid; de meetstand publiceert niets en selecteert op meetstand_LAT_PP."}
state['meetstand'] = {
  "actief": True, "sinds": "2026-12-07", "besluit": "gebruiker, 6 dec 2026 (§3 'Meetstand')",
  "methode_selecteert": "schoten-xG op football-data.co.uk (meetstand.xg_proxy_probs, uitweg c)",
  "methode_gelogd": "splitsmethode (meetstand.split_probs, uitweg b) — telt niet mee voor de selectie",
  "lat_pp": meetstand.LAT_PP, "in_picks_jsonl": 0,
  "schaduwrijen_geschreven": len(rows),
  "gemarkeerd_voor_slotkoers": sum(1 for r in rows if r['meten']),
  "rijen": [{"id": r['id'], "match": r['match'], "market": r['market'], "odds": r['odds'],
             "my_prob": r['my_prob'], "edge_pp": r['edge_pp'], "edge_split": r.get('edge_split'),
             "meten": r['meten']} for r in rows],
  "waarom": ("54 selecties in de koersband over 5 duels (alle vijf Serie B). Eén selectie staat boven "
             "de lat van 12,0 pp: Juve Stabia +0.75 @1,8624 op +12,97 pp. Regel 4 van de meetstand laat "
             "één rij per duel toe, dus die ene rij gaat naar het schaduwlogboek. Het is de eerste "
             "meetstandrij van Run B."),
  "poort_5": ("niet meetbaar (meetstand) — één methode, dus geen bevestiging door een tweede. LET OP: op de "
              "gemarkeerde rij geeft de splitsmethode −4,90 pp tegen +12,97 pp op de schoten-xG-methode, dus "
              "de twee wijzen hier TEGENGESTELD en poort 5 zou deze rij hebben tegengehouden."),
  "poort_7": "niet meetbaar (meetstand) — Fotmob geeft 401, dus geen contextblok",
  "poorten_6_8_9": "niet toegepast: de backtest van 6 dec waartegen deze reeks wordt gelegd selecteerde op dezelfde vier regels zonder die remmen."}
state['bronstoring'] = {
  "kern": "Fotmob geeft HTTP 401 — vandaag opnieuw gemeten, niet overgenomen",
  "sinds": "2026-12-02",
  "gemeten": {"api/data/matches?date=20261208": "HTTP 401",
              "api/data/leagues?id=86&season=2025/2026": "HTTP 401 (idcheck.py: 33 van 33 id's)"},
  "understat": "deze run niet geprobeerd — Understat dekt geen enkele competitie van de Run B-runlijst, dus het zou geen gat dichten",
  "gevolg": "geen xG, geen context, geen uitslagen, geen fixtures; §3 Meetstand is daarop het antwoord",
  "fixtures_deze_run": "BetExplorer (17 van 17 slugs) + The Odds API /events (0 credits) voor de 12 competities met een sportkey",
  "uitslagen_deze_run": "niet nodig — 0 open picks; 1 open schaduwrij (Run A van vandaag) die nog niet is afgetrapt",
  "idcheck": "33 van 33 id's op HTTP 401, afsluitcode 1. Dat is een werkend id bij een dode bron, niet een verhuisd id: alle 33 falen op dezelfde HTTP-status in plaats van één op een lege stand. De zeventien id's van de runlijst zijn tegen data/coverage.json gelegd en kloppen, Serie B inbegrepen (86, niet 56)."}
state['credits'] = {
  "markten_gekocht": {"h2h": 1, "spreads": 1, "totals": 1, "btts": 0,
                      "double_chance": "niet beschikbaar: Serie B biedt geen AH ±0.5-lijn, dus niet uit spreads af te leiden"},
  "uitgegeven": 3,
  "waaraan": "1 bulk-aanroep (h2h+spreads+totals) à 3 credits voor Serie B; /events kostte 0 credits",
  "over": 9321, "plafond": 186, "plafond_bereikt": False,
  "niet_gekocht": {"Keuken Kampioen Divisie (NED)": "geen sportkey bij The Odds API, en de meetstand rekent deze competitie niet door (niet gedekt door football-data.co.uk)"}}
state['selectie_5b'] = {
  "kandidaten": len(sel['selecties']), "boven_drempel": 0, "gepubliceerd": 0,
  "boven_de_meetlat": len(rows),
  "reden": "meetstand: §3 verbiedt publiceren. Eén selectie haalt de meetlat van 12,0 pp en gaat als één meetrij naar het schaduwlogboek."}
state['herijking'] = {
  "toegepast": False,
  "waarom": ("de fit van recalibrate.py is opgebouwd op de Fotmob-xG-methode plus splits. De meetstand rekent "
             "met een andere methode; die fit daarop toepassen zou een correctie uitbreiden naar een populatie "
             "waar de meting hem niet steunt (§1h, §4)."),
  "fitted_through": "2026-12-01",
  "fitted_through_opmerking": ("staat een week vóór vandaag omdat calibration.py settle sinds de Fotmob-storing "
             "geen uitslagen kan ophalen. Niet een overgeslagen stap (§6b-5c): settle is deze run gedraaid.")}
for comp in RUNLIST:
    mark(state, comp, comps[comp])
save(state)
print("run-state geschreven:", len(comps), "competities,",
      sum(len(c['matches']) for c in comps.values()), "duels")
