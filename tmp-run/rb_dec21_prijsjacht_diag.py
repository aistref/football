"""Diagnose bij prijsjacht — hoogste EV per duel, OOK onder de lat van 2%, plus welke boeken er zijn."""
import sys, json
sys.path.insert(0, ".")
from scripts import prijsjacht, vertaler

od = json.load(open("tmp-run/rb_dec21_odds.json"))
rl = json.load(open("tmp-run/rb_dec21_runlist.json"))
in_venster = {r["event_id"] for rows in rl["per_comp"].values() for r in rows}

rows = []
for comp, blok in od["per_comp"].items():
    for ev in blok["events"]:
        if ev["id"] not in in_venster:
            continue
        heeft_pin = bool(vertaler._book(ev, vertaler.PINNACLE))
        uni = next((b for b in ev.get("bookmakers", []) if b["key"] == "unibet_nl"), None)
        marktn = sorted(m["key"] for m in (uni or {}).get("markets", []))
        alle = prijsjacht.signals(ev, min_ev=-9.0)     # zonder lat, om de verdeling te zien
        beste = max(alle, key=lambda s: s["ev"]) if alle else None
        rows.append({"comp": comp, "home": ev["home_team"], "away": ev["away_team"],
                     "pinnacle": heeft_pin, "unibet": bool(uni), "unibet_markten": marktn,
                     "n_selecties": len(alle),
                     "beste_ev": beste["ev"] if beste else None,
                     "beste_sel": f"{beste['market_base']} {beste['selection']} @ {beste['price']:.2f}" if beste else None,
                     "bron_eerlijk": beste["bron_eerlijk"] if beste else None,
                     "boeken": len(ev.get("bookmakers", []))})

rows.sort(key=lambda r: -(r["beste_ev"] if r["beste_ev"] is not None else -9))
print(f"{'duel':48} {'bk':>3} {'pin':>4} {'uni-markten':22} {'sel':>3} {'beste EV':>9}  beste selectie")
for r in rows:
    ev = f"{r['beste_ev']:+.2%}" if r["beste_ev"] is not None else "-"
    duel = r['home'][:22] + ' - ' + r['away'][:22]
    print(f"{duel:48} {r['boeken']:3d} {str(r['pinnacle']):>4} "
          f"{','.join(r['unibet_markten'])[:22]:22} {r['n_selecties']:3d} {ev:>9}  {r['beste_sel'] or ''}")

boven = [r for r in rows if r["beste_ev"] is not None and r["beste_ev"] >= 0.02]
print(f"\nduels met Pinnacle: {sum(1 for r in rows if r['pinnacle'])}/{len(rows)} · "
      f"met Unibet NL: {sum(1 for r in rows if r['unibet'])}/{len(rows)} · "
      f"≥ 2% boven eerlijk: {len(boven)}")
json.dump(rows, open("tmp-run/rb_dec21_prijsjacht_diag.json", "w"), indent=1, ensure_ascii=False)
