"""Prijsjacht met echte bets (§3 Meetstand, regels 14 t/m 18) — Run A 21 dec 2026.

NUL signalen vandaag: op alle vijf de duels zit Unibet NL ONDER de eerlijke Pinnacle-prijs
(hoogste EV −0,37% bij Chelsea – Aston Villa). `to_picks` krijgt dus een lege lijst en er gaat
niets naar `data/picks.jsonl`. Dat is de uitkomst van de lat van 2,0% en geen storing.
"""
import json
from datetime import date
from scripts import prijsjacht

DAY = date(2026, 12, 22)
RUN = "A"
pj = json.load(open("tmp-run/ra_dec22_prijsjacht.json"))
CAPTURED_AT = json.load(open("tmp-run/ra_dec22_captured_at.json"))["captured_at"]

sigs = pj["beste"]
comp_of = {s["event_id"]: s["competition"] for s in sigs}
picks = prijsjacht.to_picks(sigs, day=DAY, run=RUN,
                            competition_of=lambda s: comp_of[s["event_id"]],
                            captured_at=CAPTURED_AT)
print(f"{len(sigs)} signaal/signalen · {len(picks)} bet(s) (max {prijsjacht.BETS_PER_RUN})")

bet_events = {p["home"] + "|" + p["away"] for p in picks}
rows = []
for s in [s for s in sigs if (s["home"] + "|" + s["away"]) not in bet_events]:
    rows += prijsjacht.shadow_rows([s], day=DAY, run=RUN, competition=comp_of[s["event_id"]])
gemarkeerd = prijsjacht.mark_top(rows)
print(f"schaduwrijen (signaal zonder bet): {len(rows)}, waarvan {len(gemarkeerd)} met meten=true")

json.dump({"picks": picks, "shadow": rows, "captured_at": CAPTURED_AT},
          open("tmp-run/ra_dec22_bets.json", "w"), indent=1, ensure_ascii=False)
