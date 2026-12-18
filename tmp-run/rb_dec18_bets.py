"""Prijsjacht met echte bets (par. 3 Meetstand, regel 14-16) — Run B 18 dec 2026.
Signalen boven de lat worden picks (max BETS_PER_RUN per run, max één per duel, alleen duels
binnen MAX_UUR). De rest gaat als schaduwrij met `meten: true` mee.
"""
import json
from datetime import date, datetime, timezone
from scripts import prijsjacht

DAY = date(2026, 12, 18)
RUN = "B"
NU = datetime.now(timezone.utc).replace(microsecond=0)
CAPTURED = NU.isoformat().replace("+00:00", "Z")

pj = json.load(open("tmp-run/rb_dec18_prijsjacht.json"))
sigs = pj["beste"]
comp_of = {f"{s['home']}|{s['away']}": s["competition"] for s in sigs}

picks = prijsjacht.to_picks(sigs, day=DAY, run=RUN,
                            competition_of=lambda s: comp_of[f"{s['home']}|{s['away']}"],
                            captured_at=CAPTURED)
pick_duels = {(p["home"], p["away"]) for p in picks}
rest = [s for s in sigs if (s["home"], s["away"]) not in pick_duels]

shadow = []
for s in rest:
    shadow += prijsjacht.shadow_rows([s], day=DAY, run=RUN,
                                     competition=comp_of[f"{s['home']}|{s['away']}"])
shadow = prijsjacht.mark_top(shadow)

print(f"{len(sigs)} signaal/signalen -> {len(picks)} bet(s), {len(shadow)} schaduwrij(en)\n")
for p in picks:
    print(f"BET  {p['competition']:24s} {p['home']} – {p['away']}")
    print(f"     {p['market']} {p['selection']} @ {p['odds']} bij {p['book']} · "
          f"{p['ev']:+.2%} boven eerlijk ({p['bron_eerlijk']}) · aftrap {p['kickoff']}")
for r in shadow:
    print(f"SCH  {r['match']:40s} {r['market'][:36]:36s} @{r['odds']:.2f} meten={bool(r.get('meten'))}")

json.dump({"picks": picks, "shadow": shadow, "captured_at": CAPTURED},
          open("tmp-run/rb_dec18_bets.json", "w"), indent=1, ensure_ascii=False)
json.dump(picks, open("tmp-run/rb_dec18_picks_in.json", "w"), indent=1, ensure_ascii=False)
