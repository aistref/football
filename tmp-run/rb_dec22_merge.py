"""Stage 1 (vervolg) — de drie fixturebronnen samenvoegen tot één daglijst.

Naamkoppeling, vijfde geval in tien dagen: /events noemt het duel "Mansfield Town – Leyton
Orient" en BetExplorer "Mansfield – Leyton Orient". `teamnames.norm` koppelt die twee niet,
dus zonder deze controle zou hetzelfde duel twee keer in het rapport komen.
"""
import sys, json
sys.path.insert(0, ".")
from scripts import teamnames

rl = json.load(open("tmp-run/rb_dec22_runlist.json"))
extra = json.load(open("tmp-run/rb_dec22_bx_extra.json"))

HANDMATIG = {("mansfield", "leyton orient"): ("Mansfield Town", "Leyton Orient")}

merged = {c: list(rows) for c, rows in rl["per_comp"].items()}
toegevoegd, dubbel = [], []
for e in extra:
    h, a = teamnames.norm(e["home"]), teamnames.norm(e["away"])
    if (h, a) in HANDMATIG:
        dubbel.append((e["competition"], e["home"], e["away"], HANDMATIG[(h, a)]))
        continue
    merged.setdefault(e["competition"], []).append({
        "event_id": None, "home": e["home"], "away": e["away"],
        "kickoff_utc": None, "kickoff_nl": "2026-12-22 " + e["when"].split()[-1],
        "sport_key": None, "playable": True, "al_afgetrapt_bij_deze_run": False,
        "fixture_source": "betexplorer", "bx_odds": e["odds"], "bx_books": e["books"],
    })
    toegevoegd.append((e["competition"], e["home"], e["away"]))

# de BetExplorer-prijzen van het gekoppelde duel wel bewaren (marktgemiddelde, §1a)
bx = json.load(open("tmp-run/rb_dec22_bx.json"))
for c, rows in merged.items():
    for r in rows:
        for br in bx.get(c, {}).get("rows", []):
            if (teamnames.norm(br["home"]), teamnames.norm(br["away"])) in HANDMATIG:
                if HANDMATIG[(teamnames.norm(br["home"]), teamnames.norm(br["away"]))] == (r["home"], r["away"]):
                    r["bx_odds"], r["bx_books"] = br["odds"], br["books"]

print("uit /events:", sum(len(v) for v in rl["per_comp"].values()))
print("erbij uit BetExplorer:", toegevoegd or "geen")
print("als dubbeltelling herkend en NIET toegevoegd:")
for c, h, a, m in dubbel:
    print(f"   {c}: {h} – {a}  ==  {m[0]} – {m[1]} (uit /events)")
tot = sum(len(v) for v in merged.values())
print("TOTAAL duels in het inzetvenster:", tot)
for c, rows in merged.items():
    for r in rows:
        print(f"   {r['kickoff_nl']} NL  {c:30s} {r['home']} – {r['away']}  [{r['fixture_source']}]  bx={r.get('bx_odds')} ({r.get('bx_books')} boeken)")
json.dump({**rl, "per_comp": merged, "bx_toegevoegd": toegevoegd,
           "bx_dubbel": [[c, h, a, list(m)] for c, h, a, m in dubbel]},
          open("tmp-run/rb_dec22_stage1.json", "w"), indent=1, ensure_ascii=False)
