"""De samengevoegde daglijst wegschrijven — en dit repareert een stille faalvorm.

`rb_dec12_probs.py` voegde de elf duels van de vijf competities ZONDER sportkey (CZE, CRO, HUN,
ROU) in het geheugen toe aan de daglijst, maar schreef die samenvoeging niet weg. Het
voortgangsbestand leest de daglijst van schijf, en zette die vier competities daardoor op
`GEEN WEDSTRIJD` met nul duels — precies de uitkomst die op deze runlijst elke dag terecht in het
rapport staat, en dus niet te onderscheiden van een competitie die werkelijk vrij is. Dezelfde
faalvorm als het Serie B-id (§run-b.md): geen foutmelding, maar een nette nul.
"""
import json

rl = json.load(open("tmp-run/rb_dec12_runlist.json"))
probs = json.load(open("tmp-run/rb_dec12_probs.json"))

per = {c: list(rows) for c, rows in rl["per_comp"].items()}
toegevoegd = {}
for key, rec in probs.items():
    comp = rec["competition"]
    if rec.get("fixture_source") != "betexplorer":
        continue
    per.setdefault(comp, [])
    if not any(r["home"] == rec["home"] and r["away"] == rec["away"] for r in per[comp]):
        per[comp].append({k: rec[k] for k in ("event_id", "home", "away", "kickoff_utc",
                                              "kickoff_nl", "sport_key", "playable",
                                              "fixture_source")})
        toegevoegd[comp] = toegevoegd.get(comp, 0) + 1

rl["per_comp"] = per
json.dump(rl, open("tmp-run/rb_dec12_runlist.json", "w"), indent=1, ensure_ascii=False)
print("alleen-BetExplorer duels teruggezet in de daglijst:", toegevoegd)
print("TOTAAL duels in het venster:", sum(len(v) for v in per.values()))
