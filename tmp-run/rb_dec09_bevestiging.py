"""De bevestiging van de daglijst, maar nu op een koppeling die namen van twee bronnen aan
elkaar krijgt. De kale `teamnames.norm`-vergelijking gaf 3 van 8 en dat las als "vijf duels die
BetExplorer niet heeft" — terwijl het dezelfde vijf duels zijn met een andere naam
("Castellon" / "CD Castellón", "Verona" / "Hellas Verona"). Dezelfde stille faalvorm als
footballdata.NAME_ALIASES: geen foutmelding, alleen een kortere lijst.
"""
import json
from scripts import teamnames
from scripts.meetstand import resolve

rl = json.load(open("tmp-run/rb_dec09_runlist.json"))
bx = json.load(open("tmp-run/rb_dec09_bx.json"))

paren, n_ok, n_tot = [], 0, 0
for naam, rows in rl["per_comp"].items():
    kand = [b for b in bx.get(naam, {}).get("rows", []) if b["in_venster"]]
    namen = sorted({b["home"] for b in kand} | {b["away"] for b in kand})
    for r in rows:
        n_tot += 1
        h, a = resolve(r["home"], namen), resolve(r["away"], namen)
        hit = None
        if h and a:
            hit = next((b for b in kand if b["home"] == h and b["away"] == a), None)
        n_ok += hit is not None
        paren.append({"comp": naam, "event_id": r["event_id"], "home": r["home"], "away": r["away"],
                      "kickoff_nl": r["kickoff_nl"], "kickoff_utc": r["kickoff_utc"],
                      "sport_key": r["sport_key"],
                      "bx_home": h, "bx_away": a,
                      "bx_odds": hit["odds"] if hit else None,
                      "bx_books": hit["books"] if hit else None,
                      "bx_label_nl": hit["kickoff_nl"] if hit else None,
                      "tijd_gelijk": bool(hit and hit["kickoff_nl"] == r["kickoff_nl"])})
        print(f"  {r['kickoff_nl']}  {naam[:22]:22s} {r['home']} – {r['away']}: "
              + (f"BX {h} – {a}, 1X2 {hit['odds']} ({hit['books']} boeken), "
                 f"label {hit['kickoff_nl']} {'=' if hit['kickoff_nl']==r['kickoff_nl'] else 'AFWIJKEND'}"
                 if hit else "NIET bij BetExplorer"))
print(f"\nbevestigd door een tweede bron: {n_ok} van {n_tot}")
print("aftraptijd identiek in beide bronnen:", sum(p["tijd_gelijk"] for p in paren), "van", n_tot)
# duels die BX wel heeft en /events niet
rest = []
for naam in rl["mee"]:
    kand = [b for b in bx.get(naam, {}).get("rows", []) if b["in_venster"]]
    gepakt = {(p["bx_home"], p["bx_away"]) for p in paren if p["comp"] == naam}
    for b in kand:
        if (b["home"], b["away"]) not in gepakt:
            rest.append((naam, b["home"], b["away"], b["kickoff_nl"], b["odds"], b["books"]))
print("\nduels die alleen BetExplorer heeft:", rest or "geen")
json.dump({"paren": paren, "alleen_bx": rest}, open("tmp-run/rb_dec09_bevestiging.json", "w"),
          indent=1, ensure_ascii=False)
