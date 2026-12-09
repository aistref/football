"""Tweede fixturebron (BetExplorer) + het gratis 1X2-marktgemiddelde — Run B 9 dec 2026.

Twee rollen:
 1. bevestigen van de daglijst van The Odds API /events (een lege /events-lijst is niet van een
    lege kalender te onderscheiden — §3 Stage 1);
 2. de ENIGE fixturebron voor de vijf competities zonder sportkey (CZE, CRO, HUN, ROU, KKD).
Het `when`-label staat in CET (gemeten op 72 duels, 7+8 dec 2026) — betexplorer.kickoff_nl.
"""
import json
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from scripts import betexplorer, teamnames

DAY = date(2026, 12, 9)
NL = ZoneInfo("Europe/Amsterdam")
START = datetime(2026, 12, 9, 8, 0, tzinfo=NL).astimezone(timezone.utc)
END = START + timedelta(days=1)
rl = json.load(open("tmp-run/rb_dec09_runlist.json"))

out, extra = {}, []
for naam in rl["mee"]:
    url = betexplorer.KNOWN_LEAGUE_URLS.get(naam)
    if not url:
        out[naam] = {"url": None, "status": "geen slug", "rows": []}
        print(f"{naam:32s} GEEN SLUG"); continue
    try:
        ms = betexplorer.fetch_league_fixtures(url)
    except Exception as exc:
        out[naam] = {"url": url, "status": f"{type(exc).__name__}: {exc}", "rows": []}
        print(f"{naam:32s} FOUT {type(exc).__name__}: {str(exc)[:60]}"); continue
    rows = []
    for m in ms:
        try:
            ko = betexplorer.kickoff_nl(m.when, DAY)
        except Exception:
            ko = None
        kou = ko.astimezone(timezone.utc) if ko else None
        rows.append({"home": m.home, "away": m.away, "odds": list(m.odds), "books": m.bookmakers,
                     "when": m.when, "is_today": m.is_today,
                     "kickoff_nl": ko.strftime("%Y-%m-%d %H:%M") if ko else None,
                     "kickoff_utc": kou.isoformat().replace("+00:00", "Z") if kou else None,
                     "in_venster": bool(kou and START <= kou < END)})
    out[naam] = {"url": url, "status": "ok", "rows": rows}
    vd = [r for r in rows if r["in_venster"]]
    onparsebaar = [r for r in rows if r["kickoff_nl"] is None]
    nxt = min([r["kickoff_nl"] for r in rows if r["kickoff_nl"]], default="—")
    print(f"{naam:32s} {len(rows):3d} rijen, {len(vd)} in het venster, "
          f"{len(onparsebaar)} onparsebaar, eerste {nxt}")
    have = {(teamnames.norm(r["home"]), teamnames.norm(r["away"])) for r in rl["per_comp"].get(naam, [])}
    for r in vd:
        if (teamnames.norm(r["home"]), teamnames.norm(r["away"])) not in have:
            extra.append((naam, r["home"], r["away"], r["kickoff_nl"], r["odds"], r["books"]))

json.dump(out, open("tmp-run/rb_dec09_bx.json", "w"), indent=1, ensure_ascii=False)
print("\nduels die BetExplorer in het venster heeft en /events NIET:")
for e in extra: print("   ", e)
if not extra: print("    geen — de twee bronnen zijn het eens")

print("\n--- bevestiging per duel uit /events ---")
n_ok = n_tot = 0
for naam, rows in rl["per_comp"].items():
    bx = out.get(naam, {}).get("rows", [])
    for r in rows:
        n_tot += 1
        h, a = teamnames.norm(r["home"]), teamnames.norm(r["away"])
        hit = next((b for b in bx if teamnames.norm(b["home"]) == h and teamnames.norm(b["away"]) == a), None)
        n_ok += hit is not None
        print(f"  {r['kickoff_nl']}  {naam[:24]:24s} {r['home']} – {r['away']}: "
              + (f"BX 1X2 {hit['odds']} ({hit['books']} boeken), label {hit['kickoff_nl']}"
                 if hit else "NIET bij BetExplorer"))
print(f"bevestigd door een tweede bron: {n_ok} van {n_tot}")
