"""Stage 5 slot — de meetstandrijen naar `data/shadow.jsonl` (§3 Meetstand punt 5).

Regel 4 van de meetstand: hoogstens EEN rij per duel, de hoogste `selection_score`. Vandaag
haalt alleen Queens Park Rangers – Wolverhampton Wanderers de lat, met vier selecties erboven;
daarvan gaat de sterkste mee en de andere drie zijn dezelfde mening in een andere markt (§1a).
"""
import json
from datetime import date
from scripts import meetstand, model

DAY = date(2026, 12, 8)
RUN = "A"
sel = json.load(open("tmp-run/ra_dec08_select.json"))
TIER = sel["tier"]

rows = []
for key, d in sel["per_duel"].items():
    boven = d["boven_de_lat"]
    if not boven:
        continue
    beste = max(boven, key=lambda c: model.selection_score(c["edge_pp"], c["my_prob"], TIER))
    r = meetstand.shadow_row(
        day=DAY, run=RUN, competition=d["competition"], home=d["home"], away=d["away"],
        kickoff=d["kickoff_utc"], market_base=beste["market_base"], selection=beste["selection"],
        odds=beste["odds"], my_prob=beste["my_prob"], data_tier=TIER,
        p_split=beste["p_split"], method="schoten_xg",
        notes=(f"Meetstand (§3): selectie op de schoten-xG-methode van football-data.co.uk, lat "
               f"{meetstand.LAT_PP} pp. Koers {beste['odds_raw']} bij {beste['book']}"
               + (f" (beurs, {beste['odds']} na 2% commissie)" if beste["is_exchange"] else "")
               + f". {len(boven)} selecties in dit duel boven de lat; dit is de hoogste "
                 f"selection_score (de andere drie zijn dezelfde mening in een andere markt, §1a). "
                 f"Poort 5 en poort 7 niet meetbaar (meetstand)."))
    rows.append(r)
    print("rij:", r["id"])
    print("   ", r["market"], "@", r["odds"], "| kans", r["my_prob"], "| edge", r["edge_pp"],
          "pp | edge_split", r.get("edge_split"))

gemarkeerd = meetstand.mark_top(rows)
print(f"\n{len(rows)} rij(en) geschreven, {len(gemarkeerd)} gemarkeerd met meten=true "
      f"(max {meetstand.MAX_METEN_PER_RUN} per run)")

# controleer dat de id's nog niet bestaan — nooit dezelfde selectie twee keer (§1e punt 2)
bestaand = {json.loads(l)["id"] for l in open("data/shadow.jsonl") if l.strip()}
nieuw = [r for r in rows if r["id"] not in bestaand]
if len(nieuw) != len(rows):
    print("OVERGESLAGEN (id bestaat al):", [r["id"] for r in rows if r["id"] in bestaand])
with open("data/shadow.jsonl", "a") as fh:
    for r in nieuw:
        fh.write(json.dumps(r, ensure_ascii=False) + "\n")
print("toegevoegd aan data/shadow.jsonl:", len(nieuw))
json.dump(rows, open("tmp-run/ra_dec08_shadow.json", "w"), indent=1, ensure_ascii=False)
