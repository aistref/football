"""Prijsjacht (par. 3 Stage 0, regel 10-13) — Run B 21 dec 2026.
Signalen waar Unibet NL minstens 2% boven de eerlijke Pinnacle-prijs zit, op de koersen die deze
run toch al heeft gekocht. Nul extra credits.
"""
import sys, json
sys.path.insert(0, ".")
from datetime import date, datetime, timezone
from scripts import prijsjacht

DAY = date(2026, 12, 21)
od = json.load(open("tmp-run/rb_dec21_odds.json"))
rl = json.load(open("tmp-run/rb_dec21_runlist.json"))

# alleen events in het inzetvenster van deze run
in_venster = {r["event_id"] for rows in rl["per_comp"].values() for r in rows}

alle, per_comp = [], {}
for comp, blok in od["per_comp"].items():
    sigs = []
    for ev in blok["events"]:
        if ev["id"] not in in_venster:
            continue
        s = prijsjacht.signals(ev)
        for x in s:
            x["competition"] = comp
        sigs += s
    per_comp[comp] = sigs
    alle += sigs
    boeken = sum(1 for ev in blok["events"] if ev["id"] in in_venster
                 and any(b["key"] == "unibet_nl" for b in ev.get("bookmakers", [])))
    duels = sum(1 for ev in blok["events"] if ev["id"] in in_venster)
    print(f"{comp:26s} {duels:2d} duels, {boeken:2d} met Unibet NL, {len(sigs):2d} signalen")

beste = prijsjacht.best_per_event(alle)
print(f"\nsignalen totaal: {len(alle)} · na één-per-duel: {len(beste)}")
for s in beste:
    print(f"  {s['ev']:+.1%}  {s['home']} – {s['away']:24s} {s['market_base']:16s} {s['selection'][:42]:42s} "
          f"@ {s['price']:.2f}  eerlijk via {s['bron_eerlijk']}  [{s['competition']}]")

json.dump({"alle": alle, "beste": beste, "per_comp": {k: len(v) for k, v in per_comp.items()}},
          open("tmp-run/rb_dec21_prijsjacht.json", "w"), indent=1, ensure_ascii=False)
