"""Stage 5 stap 2 — het beste publieke expertoordeel: Pinnacle apart, de-vigd, naast de eigen
kans. Niet in `my_prob` (par. 2), alleen om je aan te toetsen (par. 3 Stage 5).

De koppeling gaat via dezelfde drietrapsroute als `ra_dec26_select.py`: exacte naam, afkorting, en
anders de AFTRAP plus naamgelijkenis met precies één kandidaat. Dat laatste is vandaag nodig —
ESPN en The Odds API schrijven zes van de negenentwintig duels anders.
"""
import json, difflib
from datetime import date
from scripts import calibration, teamnames
from scripts.runwindow import belongs_to_run, parse_kickoff

DAY = date(2026, 12, 26)
probs = json.load(open("tmp-run/ra_dec26_probs.json"))
odds = json.load(open("/tmp/claude-0/-home-user-football/9394433b-a346-550d-a873-77ff3b64b0fa/scratchpad/ra_odds.json"))


def lijkt(x, y):
    return (teamnames.norm(x) == teamnames.norm(y)
            or teamnames.is_abbreviation(x, y) or teamnames.is_abbreviation(y, x))


def sim(x, y):
    return difflib.SequenceMatcher(None, teamnames.norm(x), teamnames.norm(y)).ratio()


def find_event(events, home, away, kickoff_utc):
    for ev in events:
        if (teamnames.norm(ev.get("home_team", "")) == teamnames.norm(home)
                and teamnames.norm(ev.get("away_team", "")) == teamnames.norm(away)):
            return ev
    for ev in events:
        if lijkt(home, ev.get("home_team", "")) and lijkt(away, ev.get("away_team", "")):
            return ev
    want = parse_kickoff(kickoff_utc)
    kand = [ev for ev in events
            if ev.get("commence_time") and parse_kickoff(ev["commence_time"]) == want
            and max(sim(home, ev.get("home_team", "")), sim(away, ev.get("away_team", ""))) >= 0.60]
    return kand[0] if len(kand) == 1 else None


rows = []
for key, rec in probs.items():
    if not rec["xg_proxy"]:
        continue
    comp = rec["competition"]
    evs = [e for e in odds["events"].get(comp, []) if belongs_to_run(e["commence_time"], DAY)]
    ev = find_event(evs, rec["home"], rec["away"], rec["kickoff_utc"])
    pin, bron = None, "Pinnacle niet gevonden"
    if ev:
        for bm in ev.get("bookmakers", []):
            if bm["key"] != "pinnacle":
                continue
            for mk in bm["markets"]:
                if mk["key"] != "h2h":
                    continue
                d = {o["name"]: o["price"] for o in mk["outcomes"]}
                if len(d) == 3:
                    pin = (d[ev["home_team"]], d.get("Draw"), d[ev["away_team"]])
                    bron = "Pinnacle (The Odds API)"
    if pin is None:
        rows.append({"match": f"{rec['home']} – {rec['away']}", "competition": comp,
                     "bron": bron, "markt_devig": None, "verschil_pp": None})
        continue
    mk = calibration.devig(tuple(pin))
    px = rec["xg_proxy"]
    eig = (px["home"], px["draw"], px["away"])
    verschil = max(abs(a - b) for a, b in zip(mk, eig)) * 100
    marge = (sum(1 / p for p in pin) - 1) * 100
    rows.append({"match": f"{rec['home']} – {rec['away']}", "competition": comp, "bron": bron,
                 "pinnacle_odds": [round(p, 4) for p in pin], "marge_pct": round(marge, 2),
                 "markt_devig": [round(x, 5) for x in mk],
                 "eigen_schoten_xg": [round(x, 5) for x in eig],
                 "verschil_pp": round(verschil, 2)})

rows.sort(key=lambda r: -(r["verschil_pp"] or -1))
gevonden = [r for r in rows if r["markt_devig"]]
print(f"{len(gevonden)} van {len(rows)} duels met een Pinnacle-1X2\n")
print(f"{'duel':38s} {'marge':>6} {'Pinnacle de-vigd':24s} {'eigen schoten-xG':24s} {'max verschil':>12}")
for r in gevonden:
    m, e = r["markt_devig"], r["eigen_schoten_xg"]
    print(f"{r['match'][:38]:38s} {r['marge_pct']:5.2f}% "
          f"{m[0]:.3f}/{m[1]:.3f}/{m[2]:.3f}        "
          f"{e[0]:.3f}/{e[1]:.3f}/{e[2]:.3f}        {r['verschil_pp']:+8.2f} pp")
if gevonden:
    gem = sum(r["verschil_pp"] for r in gevonden) / len(gevonden)
    print(f"\ngemiddelde maximale afwijking: {gem:.2f} pp over {len(gevonden)} duels")
json.dump(rows, open("tmp-run/ra_dec26_pinnacle.json", "w"), indent=1, ensure_ascii=False)
