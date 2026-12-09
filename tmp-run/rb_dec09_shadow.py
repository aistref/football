"""Stage 5 slot — de meetstandrijen naar `data/shadow.jsonl` (§3 Meetstand punt 5).

Regel 4 van de meetstand: hoogstens EEN rij per duel, de hoogste `selection_score`. Vandaag
haalt alleen Andorra CF – Mallorca de lat, met drie selecties erboven; daarvan gaat de sterkste
mee en de andere twee zijn dezelfde mening in een andere markt (§1a).

Beide velden uit de to-do van 8 dec staan erin: `poort_5_zou_blokkeren` en
`poort_8_zou_blokkeren`, zodat de meetreeks later op die twee is uit te splitsen.
"""
import json
from datetime import date
from scripts import meetstand, model, sides

DAY = date(2026, 12, 9)
RUN = "B"
sel = json.load(open("tmp-run/rb_dec09_select.json"))
dl = json.load(open("tmp-run/rb_dec09_daylist.json"))
TIER = sel["tier"]

bx_per_duel = {}
for comp, rows in dl["per_comp"].items():
    for r in rows:
        bx_per_duel[f"{comp}|{r['home']} – {r['away']}"] = r["bx"]["odds"]

rows = []
for key, d in sel["per_duel"].items():
    boven = d["boven_de_lat"]
    if not boven:
        continue
    beste = max(boven, key=lambda c: model.selection_score(c["edge_pp"], c["my_prob"], TIER))

    # poort 5 — beide methodes moeten de markt dezelfde kant op verslaan (§1 voorwaarde 5)
    p5_blok = beste["edge_split"] is None or beste["edge_split"] <= 0
    p5_reden = (f"splitsmethode {beste['edge_split']:+.2f} pp naast schoten-xG "
                f"{beste['edge_pp']:+.2f} pp — " + ("TEGENGESTELD, poort 5 zou dichtgaan"
                                                    if p5_blok else "dezelfde kant, poort 5 open"))
    # poort 8 — de underdog-kant onder UNDERDOG_FLOOR (§1e); het marktoordeel is het
    # BetExplorer-gemiddelde, niet de beste prijs (§1a).
    naam = beste["selection"]
    side = ("home" if d["home"].split()[0] in naam or naam.startswith("1 ")
            else "away" if d["away"].split()[0] in naam or naam.startswith("2 ") else None)
    if beste["market_base"] == "Over/Under":
        side = None
    g8 = sides.check(side, bx_per_duel[key], today=DAY)
    p8_blok = bool(g8.would_block)

    r = meetstand.shadow_row(
        day=DAY, run=RUN, competition=d["competition"], home=d["home"], away=d["away"],
        kickoff=d["kickoff_utc"], market_base=beste["market_base"], selection=beste["selection"],
        odds=beste["odds"], my_prob=beste["my_prob"], data_tier=TIER,
        p_split=beste["p_split"], method="schoten_xg",
        notes=(f"Meetstand (§3): selectie op de schoten-xG-methode van football-data.co.uk, lat "
               f"{meetstand.LAT_PP} pp. Koers {beste['odds_raw']} bij {beste['book']}"
               + (f" (beurs, {beste['odds']} na 2% commissie)" if beste["is_exchange"] else "")
               + f". {len(boven)} selecties in dit duel boven de lat; dit is de hoogste "
                 f"selection_score (de andere {len(boven)-1} zijn dezelfde mening in een andere "
                 f"markt, §1a). Poort 5 en poort 7 niet meetbaar (meetstand)."))
    r["poort_5_zou_blokkeren"] = p5_blok
    r["poort_8_zou_blokkeren"] = p8_blok
    r["poorten_reden"] = f"Poort 5: {p5_reden}. Poort 8 ({side or 'geen kant'}): {g8.reason}."
    rows.append(r)
    print("rij:", r["id"])
    print("   ", r["market"], "@", r["odds"], "| kans", r["my_prob"], "| edge", r["edge_pp"],
          "pp | edge_split", r.get("edge_split"))
    print("    poort 5 zou blokkeren:", p5_blok, "|", p5_reden)
    print("    poort 8 zou blokkeren:", p8_blok, "|", g8.reason)

gemarkeerd = meetstand.mark_top(rows)
print(f"\n{len(rows)} rij(en) geschreven, {len(gemarkeerd)} gemarkeerd met meten=true "
      f"(max {meetstand.MAX_METEN_PER_RUN} per run)")

bestaand = {json.loads(l)["id"] for l in open("data/shadow.jsonl") if l.strip()}
nieuw = [r for r in rows if r["id"] not in bestaand]
if len(nieuw) != len(rows):
    print("OVERGESLAGEN (id bestaat al):", [r["id"] for r in rows if r["id"] in bestaand])
with open("data/shadow.jsonl", "a") as fh:
    for r in nieuw:
        fh.write(json.dumps(r, ensure_ascii=False) + "\n")
print("toegevoegd aan data/shadow.jsonl:", len(nieuw))
json.dump(rows, open("tmp-run/rb_dec09_shadow.json", "w"), indent=1, ensure_ascii=False)
