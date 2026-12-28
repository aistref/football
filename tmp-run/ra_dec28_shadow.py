"""Meetstand regel 5 — de meetrijen van Run A 28 dec 2026 naar data/shadow.jsonl.

Eén duel haalt de lat van 12,0 pp: FC Porto - C.D. Nacional. Hoogstens één rij per duel, de
hoogste `selection_score` (par. 3 Meetstand punt 4), daarna `mark_top` voor de slotkoers.
"""
import json
from datetime import date
from scripts import meetstand

DAY = date(2026, 12, 28)
sel = json.load(open("tmp-run/ra_dec28_select.json"))
TIER = sel["tier"]

rows = []
for key, d in sel["per_duel"].items():
    boven = d["boven_de_lat"]
    if not boven:
        continue
    top = max(boven, key=lambda c: c["score"])
    beurs = ", beurs" in (top["book"] or "") or top["is_exchange"]
    koers_tekst = (f"Koers {top['odds_raw']:.2f} bij {top['book']}"
                   + (f" (beurs, {top['odds']:.4f} na 2% commissie)" if top["is_exchange"]
                      else f" ({top['odds']:.4f})"))
    notes = (f"Meetstand (par. 3): selectie op de schoten-xG-methode van football-data.co.uk, "
             f"lat {meetstand.LAT_PP} pp. {koers_tekst}. "
             f"{len(boven)} selectie(s) in dit duel boven de lat; dit is de hoogste "
             f"selection_score"
             + (f" (de andere {len(boven)-1} is dezelfde mening in een andere markt, par. 1a)"
                if len(boven) > 1 else "")
             + ". Poort 5 en poort 7 niet meetbaar (meetstand).")
    rows.append(meetstand.shadow_row(
        day=DAY, run="A", competition=d["competition"],
        home=d["home"], away=d["away"], kickoff=d["kickoff_utc"],
        market_base=top["market_base"], selection=top["selection"],
        odds=top["odds"], my_prob=top["my_prob"], data_tier=TIER,
        p_split=top["p_split"], method="schoten_xg", notes=notes))

rows = meetstand.mark_top(rows, meetstand.MAX_METEN_PER_RUN)
json.dump(rows, open("tmp-run/ra_dec28_shadow.json", "w"), indent=1, ensure_ascii=False)
print(f"{len(rows)} meetrij(en), {sum(1 for r in rows if r.get('meten'))} gemarkeerd voor de slotkoers")
for r in rows:
    print(f"  {r['id']}")
    print(f"    {r['market']} @{r['odds']}  kans {r['my_prob']*100:.1f}%  edge {r['edge_pp']:+.2f} pp  meten={r.get('meten')}")
