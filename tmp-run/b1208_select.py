"""Run B 8 dec 2026 — alle selecties met edge op de schoten-xG-methode (meetstand)."""
import json, os, sys
from datetime import date
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from scripts import model, oddsapi, meetstand

HERE = os.path.dirname(__file__)
DAY = date(2026,12,8)
MIN_ODDS, MAX_ODDS = 1.30, 6.00

probs = {f"{r['home']}|{r['away']}": r for r in json.load(open(f"{HERE}/b1208_probs.json"))}
events = json.load(open(f"{HERE}/b1208_seriebe_odds.json"))

# koppeling event -> onze wedstrijd (op aftrap + genormaliseerde naam)
PAIR = {
 ("Benevento","Padova"): ("Benevento","Padova"),
 ("Carrarese","Pisa"): ("Carrarese","Pisa"),
 ("Vicenza","Mantova"): ("L.R. Vicenza","Mantova"),
 ("Ascoli","Juve Stabia"): ("Ascoli","Juve Stabia"),
 ("Sampdoria","Modena"): ("Sampdoria","Modena"),
}

rows, per_match = [], {}
for ev in events:
    k = (ev["home_team"], ev["away_team"])
    if k not in PAIR: continue
    h, a = PAIR[k]
    rec = probs[f"{h}|{a}"]
    gx, gs = rec["xg_grid"], rec.get("split_grid")
    px, ps = rec["xg"], rec.get("split")
    markets_checked = {}
    sels = []

    def add(base, label, odds, book, p_xg, p_sp):
        net = oddsapi.net_price(odds, book)
        if not (MIN_ODDS <= net <= MAX_ODDS): return
        sels.append({"match": f"{h} – {a}", "competition": rec["competition"],
            "kickoff_nl": rec["kickoff_nl"], "market_base": base, "selection": label,
            "odds": net, "raw_odds": odds, "book": book,
            "my_prob": p_xg, "implied": 1/net,
            "edge_pp": round((p_xg - 1/net)*100, 2),
            "p_split": p_sp,
            "edge_split": None if p_sp is None else round((p_sp - 1/net)*100, 2)})

    # 1X2
    h2h = oddsapi.best_by_line(ev, "h2h")
    if h2h:
        for name,(price,book) in h2h.items():
            if name == ev["home_team"]: pxg, psp = px["p_home"], gs and ps["p_home"]
            elif name == ev["away_team"]: pxg, psp = px["p_away"], gs and ps["p_away"]
            else: pxg, psp = px["p_draw"], gs and ps["p_draw"]
            lbl = {ev["home_team"]:f"1 ({h})", ev["away_team"]:f"2 ({a})"}.get(name, "X (gelijkspel)")
            add("1X2", lbl, price, book, pxg, psp)
        markets_checked["1X2"] = f"{len(h2h)} uitkomsten"
    else: markets_checked["1X2"] = "geen h2h in de respons"

    # Double Chance + BTTS: event-only markten, kosten per duel; meetstand publiceert niets
    markets_checked["BTTS"] = "niet opgevraagd: event-markt, 1 credit per duel, meetstand publiceert niets (§1a)"

    # Draw No Bet — uit het grid, geen extra verzoek; prijs is er niet, dus op de AH-0 lijn
    spreads = oddsapi.best_by_line(ev, "spreads")
    dnb_done = dc_done = False
    for (name, point),(price,book) in sorted(spreads.items(), key=lambda kv: (kv[0][0], kv[0][1] or 0)):
        side = "home" if name == ev["home_team"] else "away"
        if point is None: continue
        pxg = model.asian_prob(gx, point, side, oddsapi.net_price(price, book))
        psp = model.asian_prob(gs, point, side, oddsapi.net_price(price, book)) if gs else None
        who = h if side=="home" else a
        if abs(point) < 1e-9:
            add("Draw No Bet", f"{who} (DNB)", price, book, pxg, psp); dnb_done = True
        elif abs(point - 0.5) < 1e-9:
            # AH +0.5 heeft exact de uitbetaling van Double Chance (winst of gelijkspel)
            other = a if side == "home" else h
            add("Double Chance", f"{who} of gelijkspel (AH +0.5)", price, book, pxg, psp)
            add("Asian Handicap", f"{who} {point:+g}", price, book, pxg, psp)
            dc_done = True
        else:
            add("Asian Handicap", f"{who} {point:+g}", price, book, pxg, psp)
    markets_checked["AH"] = f"{len(spreads)} (uitkomst, lijn)-combinaties" if spreads else "geen spreads"
    markets_checked["DNB"] = "uit de 0.0-lijn van spreads" if dnb_done else "geen AH-0.0-lijn aangeboden bij deze competitie"
    markets_checked["DC"] = "uit de +-0.5-lijn van spreads" if dc_done else "geen AH-0.5-lijn aangeboden; event-markt double_chance niet gekocht (1 credit per duel, meetstand publiceert niets)"

    # Over/Under
    totals = oddsapi.best_by_line(ev, "totals")
    for (name, point),(price,book) in sorted(totals.items(), key=lambda kv: (kv[0][1] or 0, kv[0][0])):
        if point is None: continue
        side = "over" if name.lower().startswith("over") else "under"
        net = oddsapi.net_price(price, book)
        pxg = model.totals_prob(gx, point, side, net)
        psp = model.totals_prob(gs, point, side, net) if gs else None
        add("Over/Under", f"{'Over' if side=='over' else 'Under'} {point:g}", price, book, pxg, psp)
    markets_checked["OU"] = f"{len(totals)} (uitkomst, lijn)-combinaties" if totals else "geen totals"

    per_match[f"{h} – {a}"] = {"markets_checked": markets_checked, "n_selecties": len(sels),
                               "boeken": len(ev.get("bookmakers", []))}
    rows += sels

rows.sort(key=lambda r: -r["edge_pp"])
json.dump({"selecties": rows, "per_wedstrijd": per_match},
          open(f"{HERE}/b1208_select.json","w"), ensure_ascii=False, indent=1)

print(f"{len(rows)} selecties in de koersband over {len(per_match)} duels\n")
print(f"{'edge':>7} {'splits':>7}  {'markt':<15} {'selectie':<26} {'koers':>7}  boek")
for r in rows[:20]:
    es = "—" if r["edge_split"] is None else f"{r['edge_split']:+.2f}"
    print(f"{r['edge_pp']:+7.2f} {es:>7}  {r['market_base']:<15} {r['selection']:<26} "
          f"{r['odds']:7.4f}  {r['book']}  [{r['match']}]")
print()
boven = [r for r in rows if r["edge_pp"] >= meetstand.LAT_PP]
print(f"LAT_PP = {meetstand.LAT_PP} -> {len(boven)} rij(en) boven de lat")
for r in boven: print("  ", r["edge_pp"], r["match"], r["market_base"], r["selection"], r["odds"], r["book"])
