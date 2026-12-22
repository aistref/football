"""Prijsjacht met echte bets (§3 Meetstand, regels 14 t/m 18) — Run A 21 dec 2026.

NUL signalen vandaag. Van de drie duels in het inzetvenster noteert Unibet NL er maar één
(HamKam – Kongsvinger) en daar zit hij op alle vijf de selecties ONDER de eerlijke prijs; de
hoogste EV van de dag is −0,63% (1X2 thuis @1,68). `to_picks` krijgt dus een lege lijst en er
gaat niets naar `data/picks.jsonl`. Dat is de uitkomst van de lat van 2,0% en geen storing.
"""
import sys, json
sys.path.insert(0, ".")
from datetime import date
from scripts import prijsjacht

DAY = date(2026, 12, 22)
RUN = "B"
pj = json.load(open("tmp-run/rb_dec22_prijsjacht.json"))
CAPTURED_AT = json.load(open("tmp-run/rb_dec22_captured_at.json"))["captured_at"]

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
          open("tmp-run/rb_dec22_bets.json", "w"), indent=1, ensure_ascii=False)
