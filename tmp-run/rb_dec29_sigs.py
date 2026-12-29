"""Prijsjacht — signalen van Run B 29 dec 2026 (par. 3 Meetstand regel 10-18)."""
import json, sys
sys.path.insert(0, "/home/user/football")
from datetime import date
from scripts import prijsjacht
from scripts.runwindow import belongs_to_run

DAY = date(2026, 12, 29)
SC = "/home/user/football/tmp-run"
odds = json.load(open(f"{SC}/rb_dec29_odds.json"))

alle = []
for comp, events in odds["events"].items():
    for ev in events:
        if not belongs_to_run(ev["commence_time"], DAY):
            continue
        for s in prijsjacht.signals(ev):
            s["competition"] = comp
            alle.append(s)

best = prijsjacht.best_per_event(alle)
best.sort(key=lambda s: -s["ev"])
json.dump({"alle": alle, "best": best}, open(f"{SC}/rb_dec29_sigs.json", "w"), ensure_ascii=False, indent=1)
print(f"{len(alle)} ruwe signalen, {len(best)} na max. 1 per duel")
for s in best:
    print(f"  {s['ev']*100:+6.2f}%  {s['competition'][:24]:24s} {s['home']} - {s['away']} | "
          f"{s['market_base']} {s['selection']} @{s['price']:.2f} (eerlijk {s.get('p_fair',0)*100:.2f}%, "
          f"bron {s.get('bron_eerlijk')})")
