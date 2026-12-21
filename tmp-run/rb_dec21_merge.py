"""Stage 1 (vervolg) — de twee fixturebronnen samenvoegen tot één daglijst.
Let op de naamkoppeling: /events noemt het Spaanse duel "Celta Fortuna – CD Eldense" en
BetExplorer "Celta Vigo B – Eldense". Dat is ÉÉN duel; zonder deze controle zou het als twee
duels in het rapport komen (de dubbeltelling van 13, 19 en 20 december).
"""
import sys, json
sys.path.insert(0, ".")
from zoneinfo import ZoneInfo
from scripts import teamnames

NL = ZoneInfo("Europe/Amsterdam")
rl = json.load(open("tmp-run/rb_dec21_runlist.json"))
extra = json.load(open("tmp-run/rb_dec21_bx_extra.json"))

# Handmatige gelijkstelling: teamnames.norm koppelt deze twee niet.
HANDMATIG = {("celta vigo b", "eldense"): ("Celta Fortuna", "CD Eldense")}

merged = {c: list(rows) for c, rows in rl["per_comp"].items()}
toegevoegd, dubbel = [], []
for e in extra:
    h, a = teamnames.norm(e["home"]), teamnames.norm(e["away"])
    if (h, a) in HANDMATIG:
        dubbel.append((e["competition"], e["home"], e["away"], HANDMATIG[(h, a)]))
        continue
    merged.setdefault(e["competition"], []).append({
        "event_id": None, "home": e["home"], "away": e["away"],
        "kickoff_utc": "2026-12-21T18:00:00Z" if e["when"].strip() == "Today 19:00" else None,
        "kickoff_nl": "2026-12-21 " + e["when"].split()[-1],
        "sport_key": None, "playable": True, "al_afgetrapt_bij_deze_run": False,
        "fixture_source": "betexplorer", "bx_odds": e["odds"], "bx_books": e["books"],
    })
    toegevoegd.append((e["competition"], e["home"], e["away"]))

print("uit /events:", sum(len(v) for v in rl["per_comp"].values()))
print("erbij uit BetExplorer:", toegevoegd or "geen")
print("als dubbeltelling herkend en NIET toegevoegd:")
for c, h, a, m in dubbel:
    print(f"   {c}: {h} – {a}  ==  {m[0]} – {m[1]} (uit /events)")
tot = sum(len(v) for v in merged.values())
print("TOTAAL duels in het inzetvenster:", tot)
for c, rows in merged.items():
    for r in rows:
        print(f"   {r['kickoff_nl']} NL  {c:30s} {r['home']} – {r['away']}  [{r['fixture_source']}]")
json.dump({**rl, "per_comp": merged, "bx_toegevoegd": toegevoegd,
           "bx_dubbel": [[c, h, a, list(m)] for c, h, a, m in dubbel]},
          open("tmp-run/rb_dec21_stage1.json", "w"), indent=1, ensure_ascii=False)
