"""De reeksen waar een besluit aan hangt — Run A, 1 dec 2026.

Zelfde rekenwijze als `rb_nov30_*`: ROI op 1u flat, t op de netto-eenheden per bet.
"""
import json, math

picks = [json.loads(l) for l in open("data/picks.jsonl") if l.strip()]
shad = [json.loads(l) for l in open("data/shadow.jsonl") if l.strip()]
# `shadow.py stats` houdt kandidaten met maar één methode apart (methods == 1), omdat hun
# my_prob uit één schatter komt en dus niet op dezelfde schaal staat. Zelfde filter hier,
# anders staan de t-waarden op een andere populatie dan de ROI uit het officiële script.
shad = [r for r in shad if r.get("methods") != 1]


def units(r):
    if r.get("result") == "void":
        return None
    if r.get("units") is not None:
        return float(r["units"])
    if r.get("result") == "won":
        return float(r["odds"]) - 1
    if r.get("result") == "lost":
        return -1.0
    return None


def reeks(rows, naam):
    u = [units(r) for r in rows]
    u = [x for x in u if x is not None]
    if not u:
        print(f"{naam:46s} geen afgewikkelde gevallen"); return
    n = len(u); s = sum(u); roi = s / n
    sd = math.sqrt(sum((x - roi) ** 2 for x in u) / (n - 1)) if n > 1 else 0.0
    t = roi / (sd / math.sqrt(n)) if sd else 0.0
    won = sum(1 for r in rows if r.get("result") == "won")
    print(f"{naam:46s} n={n:4d}  {won:4d} winnaars  {s:+8.2f}u = {100*roi:+6.1f}%  t = {t:+5.2f}")


reeks(picks, "ALLE PICKS")
reeks([p for p in picks if p["market"] == "Over/Under" and p["selection"].startswith("Under")
       and p["data_tier"] == "FULL"], "FULL-Under in picks.jsonl")
reeks([p for p in picks if p["market"] == "Over/Under" and p["selection"].startswith("Under")],
      "Under, alle tiers")
reeks([p for p in picks if p["market"] == "Over/Under" and p["selection"].startswith("Over")],
      "Over, alle tiers")
reeks([p for p in picks if p["data_tier"] == "LIGHT"], "LIGHT-picks")
print()
for gate in ("context", "lijstlengte", "underdog", "underdog_ruw", "doelpunten_onder",
             "herijking", "tweede_methode", "edge", "robuustheid"):
    reeks([r for r in shad if r.get("failed_gate") == gate], f"shadow: {gate}")
