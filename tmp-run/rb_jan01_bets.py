"""Run B 1 jan 2027 — van signaal/meetrij naar gepubliceerde bet.

Vanaf vandaag bindt par. 3 'Vanaf 1 januari 2027' (besluit 30 dec 2026): de gemarkeerde
schoten-xG-meetrijen worden echte bets met strategie 'analyse' en EUR 1 inzet, naast de
prijsjachtbets die sinds 17 dec al met geld lopen. Inzet voor beide sporen: EUR 1.
"""
import json, sys
sys.path.insert(0, "/home/user/football")
from datetime import date, datetime, timezone
from scripts import meetstand, prijsjacht

DAY = date(2027, 1, 1)
SC = "/home/user/football/tmp-run"
NU = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

sel = json.load(open(f"{SC}/rb_jan01_select.json"))
sigs = json.load(open(f"{SC}/rb_jan01_sigs.json"))

# ---------- spoor 1: schoten-xG (meetstand, regel 4: hoogstens EEN rij per duel) ----------
meetrijen = []
for key, v in sel["per_duel"].items():
    boven = v["boven_de_lat"]
    if not boven:
        continue
    c = max(boven, key=lambda x: x["score"])          # regel 4
    r = meetstand.shadow_row(
        day=DAY, run="B", competition=v["competition"], home=v["home"], away=v["away"],
        kickoff=v["kickoff_utc"], market_base=c["market_base"], selection=c["selection"],
        odds=c["odds"], my_prob=c["my_prob"], data_tier=sel["tier"],
        p_split=c.get("p_split"),
    )
    r["_book"] = c["book"]
    meetrijen.append(r)

meetstand.mark_top(meetrijen)                          # beste 3 krijgen meten: true
boek_van = {id(r): r.pop("_book", "") for r in meetrijen}
analyse_picks, meet_schaduw = meetstand.to_picks(
    meetrijen, captured_at=NU, bron_van=lambda r: boek_van.get(id(r), ""))

# ---------- spoor 2: prijsjacht ----------
prijs_picks = prijsjacht.to_picks(sigs["best"], day=DAY, run="B",
                                  competition_of=lambda s: s.get("competition", ""),
                                  captured_at=NU)
bet_events = {s["event_id"] for s in sigs["best"]
              if any(p["home"] == s["home"] and p["away"] == s["away"] for p in prijs_picks)}
rest = [s for s in sigs["best"] if s["event_id"] not in bet_events]
prijs_schaduw = []
for s in rest:
    prijs_schaduw.extend(prijsjacht.shadow_rows([s], day=DAY, run="B", competition=s["competition"]))
prijs_schaduw = prijsjacht.mark_top(prijs_schaduw)

json.dump({"analyse_picks": analyse_picks, "meet_schaduw": meet_schaduw,
           "prijs_picks": prijs_picks, "prijs_schaduw": prijs_schaduw,
           "meetrijen_totaal": len(meetrijen), "captured_at": NU},
          open(f"{SC}/rb_jan01_bets.json", "w"), indent=1, ensure_ascii=False)

print(f"captured_at {NU}")
print(f"\nSPOOR 1 (analyse): {len(meetrijen)} meetrij(en) boven de lat -> "
      f"{len(analyse_picks)} bet(s), {len(meet_schaduw)} schaduwrij(en)")
for p in analyse_picks:
    print(f"  {p['id']}")
    print(f"    {p['home']} - {p['away']} | {p['market']} {p['selection']} @{p['odds']} "
          f"| kans {p['my_prob']*100:.1f}% | edge {p['edge_pp']:+.2f} pp | {p['odds_source']}")
print(f"\nSPOOR 2 (prijs): {len(prijs_picks)} bet(s), {len(prijs_schaduw)} schaduwrij(en)")
for p in prijs_picks:
    print(f"  {p['id']}")
    print(f"    {p['home']} - {p['away']} | {p['market']} {p['selection']} @{p['odds']} "
          f"ev {p['ev']*100:+.2f}% bron {p['bron_eerlijk']}")
