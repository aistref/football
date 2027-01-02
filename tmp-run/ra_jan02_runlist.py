"""Run A 2 jan 2027 — runlijst per competitie uit de ESPN-daglijst."""
import json, sys
sys.path.insert(0, "/home/user/football")
from collections import defaultdict

espn = json.load(open("/home/user/football/tmp-run/ra_jan02_espn.json"))
per = defaultdict(list)
for m in espn["rows"]:
    per[m["competition"]].append({
        "home": m["home"], "away": m["away"], "kickoff_utc": m["kickoff_utc"],
        "kickoff_nl": m["kickoff_nl"], "playable": m["playable"], "espn_id": m["espn_id"],
    })
for c in per:
    per[c].sort(key=lambda r: r["kickoff_utc"])
json.dump({"per_comp": dict(per), "leeg": espn["leeg"], "fouten": espn["fouten"]},
          open("/home/user/football/tmp-run/ra_jan02_runlist.json", "w"), indent=1, ensure_ascii=False)
for c, rows in per.items():
    print(f"{c:28s} {len(rows)} duel(s)")
print("totaal:", sum(len(v) for v in per.values()))
