"""Stage 5 slot — de meetstandrijen naar `data/shadow.jsonl` (§3 Meetstand punt 5).

Regel 4 van de meetstand: hoogstens EEN rij per duel, de hoogste `selection_score`. Vandaag halen
twaalf selecties de lat van 12,0 pp, verdeeld over VIJF duels — de eerste rijen sinds 22 december,
na drie dagen waarop de kalender leeg was. Van elk duel gaat de sterkste selectie mee; de rest is
dezelfde mening in een andere markt (§1a). `mark_top` markeert daarna de drie hoogste met
`meten: true`; alleen die krijgen morgen een slotkoers (punt 5 en punt 7, het creditplafond).

Alle twaalf staan op de ZWAKKERE kant (handicap of double chance op de underdog). Dat is de
waarneming die `source-health` onder `meetstand_poort_8_naast_de_lat` bijhoudt: poort 8 zou ze
alle vijf tegenhouden, en de meetstand past hem met opzet niet toe (zie de kop van
`ra_dec26_select.py`).
"""
import json
from datetime import date
from scripts import meetstand, model

DAY = date(2026, 12, 26)
RUN = "A"
sel = json.load(open("tmp-run/ra_dec26_select.json"))
TIER = sel["tier"]

rows = []
for key, d in sel["per_duel"].items():
    boven = d["boven_de_lat"]
    if not boven:
        continue
    beste = max(boven, key=lambda c: model.selection_score(c["edge_pp"], c["my_prob"], TIER))
    anderen = len(boven) - 1
    rest = ("dit is de enige selectie van dit duel boven de lat"
            if anderen == 0 else
            f"{len(boven)} selecties in dit duel boven de lat; dit is de hoogste selection_score "
            f"(de andere {anderen} {'is' if anderen == 1 else 'zijn'} dezelfde mening in een "
            f"andere markt, §1a)")
    r = meetstand.shadow_row(
        day=DAY, run=RUN, competition=d["competition"], home=d["home"], away=d["away"],
        kickoff=d["kickoff_utc"], market_base=beste["market_base"], selection=beste["selection"],
        odds=beste["odds"], my_prob=beste["my_prob"], data_tier=TIER,
        p_split=beste["p_split"], method="schoten_xg",
        notes=(f"Meetstand (§3): selectie op de schoten-xG-methode van football-data.co.uk, lat "
               f"{meetstand.LAT_PP} pp. Koers {beste['odds_raw']} bij {beste['book']}"
               + (f" (beurs, {beste['odds']} na 2% commissie)" if beste["is_exchange"] else "")
               + f". {rest}. Poort 5 en poort 7 niet meetbaar (meetstand)."))
    rows.append(r)

rows.sort(key=lambda r: -model.selection_score(r["edge_pp"], r["my_prob"], TIER))
gemarkeerd = meetstand.mark_top(rows)
mark_ids = {r["id"] for r in gemarkeerd}

print(f"{len(rows)} rij(en), {len(gemarkeerd)} gemarkeerd met meten=true "
      f"(max {meetstand.MAX_METEN_PER_RUN} per run)\n")
print(f"{'':2s} {'duel':40s} {'markt':38s} {'koers':>8} {'edge':>7} {'split':>8} meten")
for r in rows:
    es = r.get("edge_split")
    print(f"{'*' if r['id'] in mark_ids else ' ':2s} {r['match'][:40]:40s} {r['market'][:38]:38s} "
          f"{r['odds']:8.4f} {r['edge_pp']:+7.2f} "
          f"{(f'{es:+8.2f}' if es is not None else '       —')} "
          f"{'JA' if r['id'] in mark_ids else '-'}")

# nooit dezelfde selectie twee keer (§1e punt 2)
bestaand = {json.loads(l)["id"] for l in open("data/shadow.jsonl") if l.strip()}
dubbel = [r["id"] for r in rows if r["id"] in bestaand]
if dubbel:
    print("\nOVERGESLAGEN (id bestaat al):", dubbel)
nieuw = [r for r in rows if r["id"] not in bestaand]
with open("data/shadow.jsonl", "a") as fh:
    for r in nieuw:
        fh.write(json.dumps(r, ensure_ascii=False) + "\n")
print("\ntoegevoegd aan data/shadow.jsonl:", len(nieuw))
json.dump(rows, open("tmp-run/ra_dec26_shadow.json", "w"), indent=1, ensure_ascii=False)
