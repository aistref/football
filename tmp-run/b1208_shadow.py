"""Run B 8 dec 2026 — de meetstandrij(en) naar data/shadow.jsonl."""
import json, os, sys
from datetime import date
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from scripts import meetstand, model

HERE = os.path.dirname(__file__)
DAY = date(2026,12,8)
sel = json.load(open(f"{HERE}/b1208_select.json"))["selecties"]
boven = [r for r in sel if r["edge_pp"] >= meetstand.LAT_PP]
print(f"{len(boven)} selectie(s) boven de lat van {meetstand.LAT_PP} pp")

KO_UTC = {"2026-12-08T17:15:00+01:00": "2026-12-08T16:15:00Z"}

rows = []
for r in boven:
    rows.append(meetstand.shadow_row(
        day=DAY, run="b", competition=r["competition"],
        home=r["match"].split(" – ")[0], away=r["match"].split(" – ")[1],
        kickoff=KO_UTC[r["kickoff_nl"]],
        market_base=r["market_base"], selection=r["selection"],
        odds=r["odds"], my_prob=r["my_prob"], data_tier="LIGHT",
        p_split=r["p_split"],
        notes=("Meetstand (§3): selectie op de schoten-xG-methode van football-data.co.uk, lat 12.0 pp. "
               f"Koers {r['raw_odds']} bij {r['book']} (beurs, {r['odds']:.4f} na 2% commissie). "
               "Enige selectie van deze run boven de lat. De splitsmethode wijst hier de ANDERE kant op "
               f"({r['edge_split']:+.2f} pp): poort 5 zou deze rij hebben tegengehouden, maar is onder de "
               "meetstand niet meetbaar (§3 Meetstand punt 4). Poort 7 idem — Fotmob geeft 401.")))

gemarkeerd = meetstand.mark_top(rows)
for row in rows:
    row["score"] = round(model.selection_score(row["edge_pp"], row["my_prob"], row["data_tier"]), 4)
print(f"{len(gemarkeerd)} rij(en) gemarkeerd met meten=true")
for row in rows:
    print(json.dumps(row, ensure_ascii=False))

json.dump(rows, open(f"{HERE}/b1208_shadowrows.json","w"), ensure_ascii=False, indent=1)
