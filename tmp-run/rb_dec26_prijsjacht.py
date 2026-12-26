"""Prijsjacht — signalen en diagnose per duel, Run B 26 dec 2026 (par. 3 Meetstand regel 10-18)."""
import json
from datetime import date
from scripts import prijsjacht
from scripts.runwindow import belongs_to_run, kickoff_nl

SCRATCH = "/tmp/claude-0/-home-user-football/6148e34b-3981-5727-a2c7-e8e12c3d7b0b/scratchpad"
DAY = date(2026, 12, 26)
odds = json.load(open(f"{SCRATCH}/rb_odds.json"))

alle, diag = [], []
for comp, events in odds["events"].items():
    for ev in events:
        if not belongs_to_run(ev["commence_time"], DAY):
            continue
        books = {b["key"] for b in ev.get("bookmakers", [])}
        unibet_markten = sorted({m["key"] for b in ev.get("bookmakers", [])
                                 if b["key"] == "unibet_nl" for m in b.get("markets", [])})
        for s in prijsjacht.signals(ev):
            alle.append(dict(s, competition=comp))
        # Voor de DIAGNOSE moet de lat eraf, anders is een krappe dag niet van een lege te
        # onderscheiden.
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
            "beste_bron": beste["bron_eerlijk"] if beste else None,
        })

best = prijsjacht.best_per_event(alle)
json.dump(diag, open("tmp-run/rb_dec26_prijsjacht_diag.json", "w"), indent=1, ensure_ascii=False)
json.dump({"alle": alle, "beste": best, "diag_n": len(diag)},
          open("tmp-run/rb_dec26_prijsjacht.json", "w"), indent=1, ensure_ascii=False)

print(f"{len(diag)} duels met prijzen; Pinnacle op {sum(1 for d in diag if d['pinnacle'])}, "
      f"Unibet NL op {sum(1 for d in diag if d['unibet'])}")
print(f"signalen: {len(alle)} ruw, {len(best)} na max. 1 per duel\n")
mk = {}
for d in diag:
    for m in d["unibet_markten"]:
        mk[m] = mk.get(m, 0) + 1
print("Unibet NL levert:", mk)
bronnen = {}
for d in diag:
    if d["beste_bron"]:
        bronnen[d["beste_bron"]] = bronnen.get(d["beste_bron"], 0) + 1
print("bron van de eerlijke prijs bij de beste EV:", bronnen)
print()
boven = [d for d in diag if (d["beste_ev"] or -9) >= prijsjacht.MIN_EV]
print(f"duels met een beste EV boven de lat van {prijsjacht.MIN_EV:.0%}: {len(boven)}")
for d in sorted(diag, key=lambda x: -(x["beste_ev"] or -9)):
    ev = d["beste_ev"]
    print(f"  {('%+.2f%%' % (ev*100)) if ev is not None else '    —  '}  {d['kickoff_nl']}  "
          f"{d['home'][:22]:22s} – {d['away'][:22]:22s} {d['beste_sel'] or ''}")
