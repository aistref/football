"""De daglijst van Run B 9 dec 2026, met het marktgemiddelde van BetExplorer eraan geplakt.
Twee bronnen, 8 van 8 duels in beide, en in beide op dezelfde aftraptijd."""
import json
from collections import defaultdict

bev = json.load(open("tmp-run/rb_dec09_bevestiging.json"))
rl = json.load(open("tmp-run/rb_dec09_runlist.json"))
per = defaultdict(list)
for p in bev["paren"]:
    per[p["comp"]].append({
        "event_id": p["event_id"], "home": p["home"], "away": p["away"],
        "kickoff_utc": p["kickoff_utc"], "kickoff_nl": p["kickoff_nl"],
        "sport_key": p["sport_key"], "playable": True,
        "fixture_source": "oddsapi_events + betexplorer",
        "bx": {"home": p["bx_home"], "away": p["bx_away"], "odds": p["bx_odds"],
               "books": p["bx_books"], "label_nl": p["bx_label_nl"]},
    })
out = {"day": "2026-12-09", "mee": rl["mee"], "per_comp": {c: per.get(c, []) for c in rl["mee"]},
       "venster": rl["venster"], "errs": rl["errs"]}
json.dump(out, open("tmp-run/rb_dec09_daylist.json", "w"), indent=1, ensure_ascii=False)
for c, rows in out["per_comp"].items():
    if rows:
        print(f"{c:32s} {len(rows)}")
        for r in rows:
            print(f"    {r['kickoff_nl'][11:]}  {r['home']} – {r['away']}   BX {r['bx']['odds']} ({r['bx']['books']} boeken)")
print("totaal:", sum(len(v) for v in out["per_comp"].values()))
