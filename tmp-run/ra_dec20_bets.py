"""Prijsjacht met echte bets (§3 Meetstand, regels 14 t/m 18) — Run A 20 dec 2026.

Zes signalen vandaag; BETS_PER_RUN = 3 bindt dus. `to_picks` filtert zelf op het venster van 36 uur en
op `BETS_PER_RUN` = 3. De signalen die geen bet worden gaan als schaduwrij met `meten: true`
(regel 10); een duel dat een bet wordt komt daar niet óók in te staan (regel 14).
"""
import json
from datetime import date
from scripts import prijsjacht

DAY = date(2026, 12, 20)
RUN = "A"
pj = json.load(open("tmp-run/ra_dec20_prijsjacht.json"))
od = json.load(open("tmp-run/ra_dec20_odds.json"))

# het meetmoment: de bulk-aanroepen van deze run
CAPTURED_AT = json.load(open("tmp-run/ra_dec20_captured_at.json"))["captured_at"]

sigs = pj["beste"]
comp_of = {s["event_id"]: s["competition"] for s in sigs}

picks = prijsjacht.to_picks(sigs, day=DAY, run=RUN,
                            competition_of=lambda s: comp_of[s["event_id"]],
                            captured_at=CAPTURED_AT)
bet_events = {p["home"] + "|" + p["away"] for p in picks}
print(f"{len(sigs)} signaal/signalen · {len(picks)} bet(s) (max {prijsjacht.BETS_PER_RUN}, "
      f"venster {prijsjacht.MAX_UUR} uur vanaf {CAPTURED_AT})")
for p in picks:
    print(f"  BET  {p['home']} – {p['away']}  {p['market']} {p['selection']} @{p['odds']:.2f}  "
          f"EV {p['ev']:+.2%}  eerlijk via {p['bron_eerlijk']}  inzet 1 eenheid (EUR 5)")

rest = [s for s in sigs if (s["home"] + "|" + s["away"]) not in bet_events]
rows = []
for s in rest:
    rows += prijsjacht.shadow_rows([s], day=DAY, run=RUN, competition=comp_of[s["event_id"]])
gemarkeerd = prijsjacht.mark_top(rows)
print(f"\nschaduwrijen (signaal zonder bet): {len(rows)}, waarvan {len(gemarkeerd)} met meten=true")
for r in rows:
    print(f"  SCHADUW {r['match']}  {r['market']} @{r['odds']:.2f}  meten={r.get('meten', False)}")

json.dump({"picks": picks, "shadow": rows, "captured_at": CAPTURED_AT},
          open("tmp-run/ra_dec20_bets.json", "w"), indent=1, ensure_ascii=False)
