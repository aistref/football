"""Stage 5 stap 4 — vergelijking, edge en selectie. Run B 2 jan 2027, MEETSTAND (par. 3).

De vier regels van de meetstand, en niets erbij:
  1. edge op de schoten-xG-methode >= meetstand.LAT_PP (12,0 pp)
  2. koersband 1,30-6,00 op de prijs NA commissie (oddsapi.net_price)
  3. poort 5 en poort 7 krijgen het label 'niet meetbaar (meetstand)'
  4. hoogstens een rij per duel: de hoogste selection_score

Poort 6/8/9 staan hier NIET in, en dat is met opzet: de backtest van 6 dec (de reeks waartegen
deze meting wordt gelegd) selecteerde op precies deze vier regels. Een extra rem zou de live
reeks onvergelijkbaar maken met de -1,4% die daar voor deze methode is voorspeld.
"""
import json, sys
sys.path.insert(0, "/home/user/football")
from datetime import date, datetime, timezone
from scripts import meetstand, model, oddsapi, teamnames

DAY = date(2027, 1, 2)
MIN_ODDS, MAX_ODDS = 1.30, 6.00
TIER = "LIGHT"   # één bron (football-data.co.uk); schoten en splits zijn twee doorsnedes
                 # van dezelfde meting, dus geen twee ONAFHANKELIJKE inputs (par. 4).

probs = json.load(open("tmp-run/rb_jan02_probs.json"))
mt = {"koppeling": {}}   # Run B: beide competities van vandaag hebben een sportkey
odds_all = json.load(open("/home/user/football/tmp-run/rb_jan02_odds.json"))

BACKTEST_MARKTEN = {"1X2", "Over/Under"}   # wat de backtest van 6 dec werkelijk heeft gemeten


def find_event(events, home, away, kickoff_utc=None):
    """Het event van The Odds API bij een duel van de ESPN-daglijst.

    Drie trappen, en de derde is op 26 dec 2026 bijgekomen. ESPN en The Odds API schrijven dezelfde
    club anders, en op Tweede Kerstdag viel dat op zes van de negenentwintig duels tegelijk om:
    `Royal Charleroi SC`/`Charleroi`, `OH Leuven`/`Leuven`, `KVC Westerlo`/`Westerlo`,
    `Waasland-Beveren`/`SK Beveren`, `Union St.-Gilloise`/`Union Saint-Gilloise` en
    `Falkirk`/`Falkirk F.C.`. Met alleen trap 1 en 2 gaven die zes `GEEN EVENT` — en dat is precies
    de stille faalvorm waar par. 3 Stage 4 voor waarschuwt: het runrapport telt dan netjes
    drieentwintig doorgerekende duels en er staat nergens dat er zes zijn weggevallen op een
    schrijfwijze in plaats van op een ontbrekende prijs.

    Trap 3 ankert daarom op de AFTRAP in plaats van op de naam: binnen een competitie is
    (aftrapmoment, een herkenbare ploeg) genoeg, en het eist dat er precies EEN kandidaat
    overblijft. Die eis staat er om de fout van 20 dec niet terug te halen: toetsen op een enkele
    ploegnaam pakt bij twee duels van dezelfde club in een lijst het verkeerde event.
    """
    h, a = teamnames.norm(home), teamnames.norm(away)
    for ev in events:
        if teamnames.norm(ev.get("home_team", "")) == h and teamnames.norm(ev.get("away_team", "")) == a:
            return ev

    def lijkt(x, y):
        return (teamnames.norm(x) == teamnames.norm(y)
                or teamnames.is_abbreviation(x, y) or teamnames.is_abbreviation(y, x))

    for ev in events:
        if lijkt(home, ev.get("home_team", "")) and lijkt(away, ev.get("away_team", "")):
            return ev

    if kickoff_utc:
        import difflib

        def sim(x, y):
            return difflib.SequenceMatcher(None, teamnames.norm(x), teamnames.norm(y)).ratio()

        # ESPN schrijft de aftrap zonder seconden ("...T12:30Z"), The Odds API met
        # ("...T12:30:00Z"). Een vergelijking op de TEKST gaf daarom nul kandidaten en liet trap 3
        # stil niets doen; vergelijk dus op het geparste moment.
        from scripts.runwindow import parse_kickoff
        want = parse_kickoff(kickoff_utc)
        zelfde_aftrap = [ev for ev in events
                         if ev.get("commence_time") and parse_kickoff(ev["commence_time"]) == want]
        kandidaten = [ev for ev in zelfde_aftrap
                      if max(sim(home, ev.get("home_team", "")), sim(away, ev.get("away_team", ""))) >= 0.60]
        if len(kandidaten) == 1:
            return kandidaten[0]
    return None

alles, per_duel, markets_checked = [], {}, {}
for key, rec in probs.items():
    comp, match = key.split("|", 1)
    if not rec["xg_proxy"]:
        reden = rec.get("xg_proxy_reden") or "geen schoten-xG-kans"
        markets_checked[key] = {m: f"geen selectie om te prijzen — {reden}"
                                for m in ("1X2", "DC", "DNB", "AH", "OU", "BTTS")}
        continue
    basis = rec.get("basis") or comp
    px, _ = meetstand.xg_proxy_probs(basis, rec["home"], rec["away"], DAY)
    ps, _ = meetstand.split_probs(basis, rec["home"], rec["away"], DAY)
    grid = px.grid
    bucket = odds_all["events"].get(comp)
    bxrow = mt["koppeling"].get(key)
    if not bucket and bxrow:
        # Terugvalroute: geen event bij The Odds API, wel een BetExplorer-marktgemiddelde. Alleen
        # 1X2 is zo te prijzen; spreads en totals bestaan op die pagina niet. De koers is het
        # GEMIDDELDE over de getoonde boeken en niet de beste prijs, dus een edge hiertegen is
        # systematisch LAGER dan tegen de beste prijs (par. 1a, par. 5 'Odds').
        cands = []

        def add_bx(market_base, selection, raw, p_model, p_split=None):
            if not (MIN_ODDS <= raw <= MAX_ODDS):
                return
            edge = (p_model - 1 / raw) * 100
            cands.append({"market_base": market_base, "selection": selection, "line": None,
                          "odds_raw": round(raw, 4), "odds": round(raw, 4),
                          "book": f"BetExplorer-marktgemiddelde ({bxrow['books']} boeken, "
                                  f"bookmaker niet herleidbaar)",
                          "is_exchange": False,
                          "my_prob": round(p_model, 5), "edge_pp": round(edge, 2),
                          "p_split": None if p_split is None else round(p_split, 5),
                          "edge_split": None if p_split is None else round((p_split - 1 / raw) * 100, 2),
                          "score": round(model.selection_score(edge, p_model, TIER), 4),
                          "in_backtest_populatie": market_base in BACKTEST_MARKTEN})
        o = bxrow["odds"]
        for i, (lbl, pm, pspl) in enumerate(((f"1 ({rec['home']} wint)", px.home, ps.home if ps else None),
                                             ("X (gelijkspel)", px.draw, ps.draw if ps else None),
                                             (f"2 ({rec['away']} wint)", px.away, ps.away if ps else None))):
            add_bx("1X2", lbl, float(o[i]), pm, pspl)
        geen = ("niet beschikbaar — The Odds API heeft dit duel niet in /events en de "
                "BetExplorer-fixturepagina geeft alleen 1X2")
        mc = {"1X2": f"BetExplorer-marktgemiddelde over {bxrow['books']} boeken",
              "DC": geen, "DNB": geen, "AH": geen, "OU": geen, "BTTS": geen}
        markets_checked[key] = mc
        cands.sort(key=lambda c: -c["score"])
        boven = [c for c in cands if c["edge_pp"] >= meetstand.LAT_PP]
        per_duel[key] = {"competition": comp, "match": match, "home": rec["home"], "away": rec["away"],
                         "kickoff_utc": rec["kickoff_utc"], "kickoff_nl": rec["kickoff_nl"],
                         "n_selecties": len(cands), "beste": cands[0] if cands else None,
                         "boven_de_lat": boven, "alle": cands, "prijsbron": "betexplorer_1x2"}
        alles.extend([dict(c, match=match, competition=comp) for c in cands])
        print(f"\n{rec['kickoff_nl']}  {comp} · {match}  ({len(cands)} selecties, BetExplorer-1X2)")
        for c in cands:
            vlag = "  <= BOVEN DE LAT" if c["edge_pp"] >= meetstand.LAT_PP else ""
            print(f"    {c['market_base']:14s} {c['selection'][:34]:34s} @{c['odds']:.4f} "
                  f"kans {c['my_prob']*100:5.1f}%  edge {c['edge_pp']:+6.2f} pp  score {c['score']:6.3f}{vlag}")
        continue
    if not bucket:
        markets_checked[key] = {m: "geen prijzen ingekocht voor deze competitie" for m in ("1X2","DC","DNB","AH","OU","BTTS")}
        continue
    ev = find_event(bucket, rec["home"], rec["away"], rec.get("kickoff_utc"))
    if ev is None:
        markets_checked[key] = {m: "event niet in de bulk-respons" for m in ("1X2","DC","DNB","AH","OU","BTTS")}
        print(f"GEEN EVENT  {match}")
        continue

    cands, mc = [], {}

    def add(market_base, selection, raw, book, p_model, p_split=None, line=None):
        net = oddsapi.net_price(raw, book)
        if not (MIN_ODDS <= net <= MAX_ODDS):
            return
        edge = (p_model - 1 / net) * 100
        cands.append({"market_base": market_base, "selection": selection, "line": line,
                      "odds_raw": round(raw, 4), "odds": round(net, 4), "book": book,
                      "is_exchange": oddsapi.is_exchange(book),
                      "my_prob": round(p_model, 5), "edge_pp": round(edge, 2),
                      "p_split": None if p_split is None else round(p_split, 5),
                      "edge_split": None if p_split is None else round((p_split - 1 / net) * 100, 2),
                      "score": round(model.selection_score(edge, p_model, TIER), 4),
                      "in_backtest_populatie": market_base in BACKTEST_MARKTEN})

    # --- 1X2 (beste prijs uit de bulk, par. 1a) ---
    h2h = oddsapi.best_h2h(ev)
    if len(h2h) == 3:
        mc["1X2"] = f"{len(ev.get('bookmakers', []))} boeken"
        for side, lbl, pm, pspl in (("home", f"1 ({rec['home']} wint)", px.home, ps.home if ps else None),
                                    ("draw", "X (gelijkspel)", px.draw, ps.draw if ps else None),
                                    ("away", f"2 ({rec['away']} wint)", px.away, ps.away if ps else None)):
            raw, book = h2h[side]
            add("1X2", lbl, raw, book, pm, pspl)
    else:
        mc["1X2"] = "geen volledige h2h in de respons"

    # --- spreads: Asian Handicap + Draw No Bet (0.0) + Double Chance (+-0.5) ---
    spreads = oddsapi.best_by_line(ev, "spreads")
    mc["AH"] = f"{len({l for _, l in spreads})} lijn(en)" if spreads else "geen spreads bij The Odds API"
    mc["DNB"] = "uit de 0.0-lijn van spreads" if any(l == 0.0 for _, l in spreads) else "geen 0.0-lijn in spreads"
    mc["DC"] = "uit de +-0.5-lijn van spreads" if any(l in (0.5, -0.5) for _, l in spreads) else "geen +-0.5-lijn in spreads"
    for (name, line), (raw, book) in spreads.items():
        if line is None:
            continue
        side = "home" if teamnames.norm(name) == teamnames.norm(ev["home_team"]) else "away"
        who = rec["home"] if side == "home" else rec["away"]
        pm = model.asian_prob(grid, line, side, oddsapi.net_price(raw, book))
        pspl = model.asian_prob(ps.grid, line, side, oddsapi.net_price(raw, book)) if ps else None
        if line == 0.0:
            add("Draw No Bet", f"{who} (DNB)", raw, book, pm, pspl, line)
        elif line == 0.5:
            add("Double Chance", f"{who} of gelijkspel (AH +0.5)", raw, book, pm, pspl, line)
        else:
            add("Asian Handicap", f"{who} {line:+g}", raw, book, pm, pspl, line)

    # --- totals: Over/Under op elke lijn ---
    totals = oddsapi.best_by_line(ev, "totals")
    mc["OU"] = f"{len({l for _, l in totals})} lijn(en)" if totals else "geen totals bij The Odds API"
    for (name, line), (raw, book) in totals.items():
        if line is None:
            continue
        side = "over" if name.lower().startswith("over") else "under"
        pm = model.totals_prob(grid, line, side, oddsapi.net_price(raw, book))
        pspl = model.totals_prob(ps.grid, line, side, oddsapi.net_price(raw, book)) if ps else None
        add("Over/Under", f"{'Over' if side == 'over' else 'Under'} {line:g}", raw, book, pm, pspl, line)

    mc["BTTS"] = "niet opgevraagd — 2 credits per duel, en de meetstand publiceert niets (par. 1a stap 2)"
    markets_checked[key] = mc

    cands.sort(key=lambda c: -c["score"])
    boven = [c for c in cands if c["edge_pp"] >= meetstand.LAT_PP]
    per_duel[key] = {"competition": comp, "match": match, "home": rec["home"], "away": rec["away"],
                     "kickoff_utc": rec["kickoff_utc"], "kickoff_nl": rec["kickoff_nl"],
                     "n_selecties": len(cands), "beste": cands[0] if cands else None,
                     "boven_de_lat": boven, "alle": cands, "prijsbron": "oddsapi_bulk"}
    alles.extend([dict(c, match=match, competition=comp) for c in cands])

    print(f"\n{rec['kickoff_nl']}  {comp} · {match}  ({len(cands)} selecties in de koersband)")
    for c in cands[:4]:
        vlag = "  <= BOVEN DE LAT" if c["edge_pp"] >= meetstand.LAT_PP else ""
        print(f"    {c['market_base']:14s} {c['selection'][:34]:34s} @{c['odds']:.4f} {c['book'][:12]:12s} "
              f"kans {c['my_prob']*100:5.1f}%  edge {c['edge_pp']:+6.2f} pp  score {c['score']:6.3f}{vlag}")

json.dump({"per_duel": per_duel, "markets_checked": markets_checked, "tier": TIER,
           "lat_pp": meetstand.LAT_PP}, open("tmp-run/rb_jan02_select.json", "w"), indent=1, ensure_ascii=False)

tot = sum(v["n_selecties"] for v in per_duel.values())
bov = sum(len(v["boven_de_lat"]) for v in per_duel.values())
print(f"\n{len(per_duel)} duels doorgerekend, {tot} selecties in de koersband, "
      f"{bov} boven de lat van {meetstand.LAT_PP} pp in {sum(1 for v in per_duel.values() if v['boven_de_lat'])} duel(s)")
