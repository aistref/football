"""Prijsjacht — diagnose per duel, Run A 26 dec 2026 (par. 3 Meetstand regel 10-18)."""
import json
from datetime import date
from scripts import prijsjacht
from scripts.runwindow import belongs_to_run, kickoff_nl

DAY = date(2026, 12, 26)
odds = json.load(open("/tmp/claude-0/-home-user-football/9394433b-a346-550d-a873-77ff3b64b0fa/scratchpad/ra_odds.json"))
sigs = json.load(open("/tmp/claude-0/-home-user-football/9394433b-a346-550d-a873-77ff3b64b0fa/scratchpad/ra_sigs.json"))

diag, per_comp = [], {}
for comp, events in odds["events"].items():
    n = 0
    for ev in events:
        if not belongs_to_run(ev["commence_time"], DAY):
            continue
        n += 1
        books = {b["key"] for b in ev.get("bookmakers", [])}
        unibet_markten = sorted({m["key"] for b in ev.get("bookmakers", [])
                                 if b["key"] == "unibet_nl" for m in b.get("markets", [])})
        # LET OP: `signals()` filtert zelf op `min_ev`, dus voor de DIAGNOSE moet de lat eraf.
        # Zonder dit staat er bij elk duel zonder signaal "—" en is niet te zien of de EV er net
        # onder zat of ver eronder — precies het verschil tussen een krappe en een lege dag.
        eigen = prijsjacht.signals(ev, min_ev=-9.0)
        beste = max(eigen, key=lambda s: s["ev"]) if eigen else None
        diag.append({
            "home": ev["home_team"], "away": ev["away_team"], "comp": comp,
            "kickoff_nl": kickoff_nl(ev["commence_time"]),
            "pinnacle": "pinnacle" in books, "unibet": "unibet_nl" in books,
            "boeken": len(books), "unibet_markten": unibet_markten,
            "beste_ev": beste["ev"] if beste else None,
            "beste_sel": (f"{beste['market_base']} {beste['selection']} @{beste['price']:.2f}"
                          if beste else None),
        })
    per_comp[comp] = sum(1 for s in sigs["alle"] if s["competition"] == comp)

json.dump(diag, open("tmp-run/ra_dec26_prijsjacht_diag.json", "w"), indent=1, ensure_ascii=False)
json.dump({"beste": sigs["best"], "per_comp": per_comp, "diag_n": len(diag)},
          open("tmp-run/ra_dec26_prijsjacht.json", "w"), indent=1, ensure_ascii=False)

print(f"{len(diag)} duels met prijzen; Pinnacle op {sum(1 for d in diag if d['pinnacle'])}, "
      f"Unibet NL op {sum(1 for d in diag if d['unibet'])}")
print(f"signalen: {len(sigs['alle'])} ruw, {len(sigs['best'])} na max. 1 per duel\n")
mk = {}
for d in diag:
    for m in d["unibet_markten"]:
        mk[m] = mk.get(m, 0) + 1
print("Unibet NL levert:", mk)
print()
boven = [d for d in diag if (d["beste_ev"] or -9) >= prijsjacht.MIN_EV]
print(f"duels met een beste EV boven de lat van {prijsjacht.MIN_EV:.0%}: {len(boven)}")
for d in sorted(diag, key=lambda x: -(x["beste_ev"] or -9))[:8]:
    ev = d["beste_ev"]
    print(f"  {('%+.2f%%' % (ev*100)) if ev is not None else '    —  '}  {d['kickoff_nl']}  "
          f"{d['home'][:20]:20s} – {d['away'][:20]:20s} {d['beste_sel'] or ''}")
