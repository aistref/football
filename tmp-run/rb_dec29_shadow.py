"""Meetstand regel 5 — de meetrijen van Run B 29 dec 2026 naar data/shadow.jsonl.

Eén duel haalt de lat van 12,0 pp. Hoogstens één rij per duel, de
hoogste `selection_score` (par. 3 Meetstand punt 4), daarna `mark_top` voor de slotkoers.
"""
import json, sys
sys.path.insert(0, "/home/user/football")
from datetime import date
from scripts import meetstand

DAY = date(2026, 12, 29)
sel = json.load(open("tmp-run/rb_dec29_select.json"))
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
        day=DAY, run="B", competition=d["competition"],
        home=d["home"], away=d["away"], kickoff=d["kickoff_utc"],
        market_base=top["market_base"], selection=top["selection"],
        odds=top["odds"], my_prob=top["my_prob"], data_tier=TIER,
        p_split=top["p_split"], method="schoten_xg", notes=notes))

# `mark_top` muteert de rijen in `rows` en geeft alleen de gemarkeerde terug. Gebruik zijn
# RETOUR dus nooit als de lijst die naar het logboek gaat: met vier rijen boven de lat en
# MAX_METEN_PER_RUN = 3 valt de vierde dan stil weg (par. 3 Meetstand regel 5 eist dat ELKE
# rij het logboek in gaat en dat alleen de beste drie een slotkoers krijgen). Zelfde patroon
# als het script van 26 dec; dat van 28 dec herschreef `rows` wel en kwam ermee weg omdat er
# die dag maar een rij was.
gemarkeerd = meetstand.mark_top(rows, meetstand.MAX_METEN_PER_RUN)
json.dump(rows, open("tmp-run/rb_dec29_shadow.json", "w"), indent=1, ensure_ascii=False)
print(f"{len(rows)} meetrij(en), {sum(1 for r in rows if r.get('meten'))} gemarkeerd voor de slotkoers")
for r in rows:
    print(f"  {r['id']}")
    print(f"    {r['market']} @{r['odds']}  kans {r['my_prob']*100:.1f}%  edge {r['edge_pp']:+.2f} pp  meten={r.get('meten')}")

# nooit dezelfde selectie twee keer (par. 1e punt 2)
bestaand = {json.loads(l)["id"] for l in open("data/shadow.jsonl") if l.strip()}
dubbel = [r["id"] for r in rows if r["id"] in bestaand]
if dubbel:
    print("\nOVERGESLAGEN (id bestaat al):", dubbel)
nieuw = [r for r in rows if r["id"] not in bestaand]
with open("data/shadow.jsonl", "a") as fh:
    for r in nieuw:
        fh.write(json.dumps(r, ensure_ascii=False) + "\n")
print("\ntoegevoegd aan data/shadow.jsonl:", len(nieuw))
