"""Run B, 1 dec 2026 — Stage 3: bronprobe + datadekkingspoort.

Alleen de twee competities met duels in het inzetvenster: English League One
en English League Two. Id's uit coverage.json; idcheck.py gaf beide xG=True.
"""
import json
from datetime import date
from scripts import fotmob, oddsapi

DAY = date(2026, 12, 1)

META = {
 "English League One (ENG)": ("ENG", "2025/2026", "2026/2027",
     "https://www.betexplorer.com/football/england/league-one/"),
 "English League Two (ENG)": ("ENG", "2025/2026", "2026/2027",
     "https://www.betexplorer.com/football/england/league-two/"),
}

m1 = json.load(open("tmp-run/rb_dec01_matches.json"))["runlijst"]
COV = json.load(open("data/coverage.json"))["competitions"]

out = {}
for name, (cc, s_prev, s_cur, bx) in META.items():
    ms = m1[name]
    out[name] = {"status": "?", "primaryId": COV[name]["fotmob_id"], "betexplorer": bx,
                 "sportkey": oddsapi.sport_key(name),
                 "s_prev": s_prev, "s_cur": s_cur, "matches": ms}
    print(f"{name:28s} {len(ms)} duels | sportkey {oddsapi.sport_key(name)}")

stats = {}
for name, v in out.items():
    prev = fotmob.fetch_league_stats(v["primaryId"], v["s_prev"])
    cur = fotmob.fetch_league_stats(v["primaryId"], v["s_cur"])
    has_xg = any("xg" in t for t in prev["teams"].values())
    cur_xg = any("xg" in t for t in cur["teams"].values())
    played = max((t.get("played") or 0) for t in cur["teams"].values()) if cur["teams"] else 0
    played_prev = max((t.get("played") or 0) for t in prev["teams"].values()) if prev["teams"] else 0
    stats[name] = {
        "prev": {"teams": len(prev["teams"]), "has_xg": has_xg,
                 "avg_xg": prev.get("avg_xg_per_match"), "played": played_prev,
                 "home_gpm": prev.get("home_goals_per_match"),
                 "away_gpm": prev.get("away_goals_per_match")},
        "cur": {"teams": len(cur["teams"]), "has_xg": cur_xg,
                "avg_xg": cur.get("avg_xg_per_match"), "played": played,
                "home_gpm": cur.get("home_goals_per_match"),
                "away_gpm": cur.get("away_goals_per_match")},
    }
    print(f"  {name:26s} vorig: {len(prev['teams'])} ploegen xG={has_xg} "
          f"avg_xg={prev.get('avg_xg_per_match')} speeldagen={played_prev}")
    print(f"  {'':26s} huidig: {len(cur['teams'])} ploegen xG={cur_xg} "
          f"avg_xg={cur.get('avg_xg_per_match')} speeldagen={played}")
    # welke ploegen van vandaag ontbreken in de vorige-seizoensstand?
    namen_prev = set(prev["teams"].keys())
    mis = []
    for m in v["matches"]:
        for t in (m["home"], m["away"]):
            if t not in namen_prev:
                mis.append(t)
    stats[name]["missing_prev"] = sorted(set(mis))
    print(f"  {'':26s} ploegen van vandaag zonder vorig-seizoensrij: {sorted(set(mis))}")

# Understat dekt alleen PL, La Liga, Bundesliga, Serie A en Ligue 1 (§4) — geen van de
# twee Engelse divisies van vandaag, dus de tweede xG-bron is hier per ontwerp leeg.
json.dump({"day": DAY.isoformat(), "fixtures": out, "stats": stats, "understat": {}},
          open("tmp-run/rb_dec01_stage3.json", "w"), ensure_ascii=False, indent=1)
