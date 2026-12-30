"""Stage 1 slot — tweede-bronbevestiging van de daglijst, Run A 30 dec 2026."""
import json
from datetime import date
from scripts import betexplorer as bx, teamnames
from scripts.runwindow import belongs_to_run, parse_kickoff

DAY = date(2026, 12, 30)
rl = json.load(open("tmp-run/ra_dec30_runlist.json"))
odds = json.load(open("tmp-run/ra_dec30_odds.json"))

SLUGS = {
    "Primeira Liga (POR)": "https://www.betexplorer.com/football/portugal/liga-portugal/",
    "Premier League (ENG)": "https://www.betexplorer.com/football/england/premier-league/",
    "Scottish Premiership (SCO)": "https://www.betexplorer.com/football/scotland/premiership/",
}

def lijkt(x, y):
    return (teamnames.norm(x) == teamnames.norm(y)
            or teamnames.is_abbreviation(x, y) or teamnames.is_abbreviation(y, x))

uit = {}
for comp, rows in rl["per_comp"].items():
    oa = [e for e in odds["events"].get(comp, []) if belongs_to_run(e["commence_time"], DAY)]
    try:
        bxr = bx.fetch_league_fixtures(SLUGS[comp])
        bx_fout = None
    except Exception as exc:
        bxr, bx_fout = [], f"{type(exc).__name__}: {exc}"

    per_duel = []
    for r in rows:
        want = parse_kickoff(r["kickoff_utc"])
        in_oa = any(parse_kickoff(e["commence_time"]) == want
                    and (lijkt(r["home"], e["home_team"]) or lijkt(r["away"], e["away_team"]))
                    for e in oa)
        in_bx = any(lijkt(r["home"], m.home) and lijkt(r["away"], m.away) for m in bxr)
        if not in_bx:
            in_bx = any(lijkt(r["home"], m.home) or lijkt(r["away"], m.away) for m in bxr)
        per_duel.append({"match": f"{r['home']} – {r['away']}", "espn": True,
                         "odds_api": in_oa, "betexplorer": in_bx})
    uit[comp] = {"espn": len(rows), "odds_api_in_venster": len(oa),
                 "betexplorer_rijen": len(bxr), "betexplorer_fout": bx_fout,
                 "per_duel": per_duel,
                 "bevestigd_odds_api": sum(1 for d in per_duel if d["odds_api"]),
                 "bevestigd_betexplorer": sum(1 for d in per_duel if d["betexplorer"])}
    print(f"{comp:30s} ESPN {len(rows):2d} | Odds API {len(oa):2d} "
          f"({uit[comp]['bevestigd_odds_api']} bevestigd) | BetExplorer {len(bxr):2d} rijen "
          f"({uit[comp]['bevestigd_betexplorer']} bevestigd){' FOUT ' + bx_fout if bx_fout else ''}")

json.dump(uit, open("tmp-run/ra_dec30_match.json", "w"), indent=1, ensure_ascii=False)
tot = sum(v["espn"] for v in uit.values())
print(f"\n{tot} duels op ESPN; {sum(v['bevestigd_odds_api'] for v in uit.values())} bevestigd door "
      f"The Odds API, {sum(v['bevestigd_betexplorer'] for v in uit.values())} door BetExplorer")
