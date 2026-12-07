"""Tweede fixturebron (BetExplorer) + het gratis 1X2-marktgemiddelde, Run A 7 dec 2026.
Bevestigt de daglijst van The Odds API /events en levert het marktoordeel voor poort 8 en §6e.
"""
import json
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from scripts import betexplorer, teamnames

DAY = date(2026, 12, 7)
NL = ZoneInfo("Europe/Amsterdam")
START = datetime(2026, 12, 7, 8, 0, tzinfo=NL).astimezone(timezone.utc)
END = START + timedelta(days=1)

rl = json.load(open("tmp-run/ra_dec07_runlist.json"))
ALIAS = {"Super Lig (TUR)": "Süper Lig (TUR)", "Primeira Liga (POR)": "Liga Portugal (POR)"}

out = {}
for naam in rl["mee"]:
    url = betexplorer.KNOWN_LEAGUE_URLS.get(ALIAS.get(naam, naam)) or betexplorer.KNOWN_LEAGUE_URLS.get(naam)
    if not url:
        out[naam] = {"url": None, "status": "geen slug", "rows": []}
        print(f"{naam:30s} GEEN SLUG")
        continue
    try:
        ms = betexplorer.fetch_league_fixtures(url)
    except Exception as exc:
        out[naam] = {"url": url, "status": f"{type(exc).__name__}: {exc}", "rows": []}
        print(f"{naam:30s} FOUT {type(exc).__name__}")
        continue
    rows = []
    for m in ms:
        ts = getattr(m, "kickoff_utc", None) or getattr(m, "ts", None)
        ko = None
        if isinstance(ts, (int, float)):
            ko = datetime.fromtimestamp(ts, timezone.utc)
        elif isinstance(ts, datetime):
            ko = ts if ts.tzinfo else ts.replace(tzinfo=timezone.utc)
        rows.append({"home": m.home, "away": m.away, "odds": list(m.odds),
                     "books": getattr(m, "bookmaker_count", None),
                     "kickoff_utc": ko.isoformat().replace("+00:00", "Z") if ko else None,
                     "in_venster": bool(ko and START <= ko < END)})
    out[naam] = {"url": url, "status": "ok", "rows": rows}
    inv = sum(r["in_venster"] for r in rows)
    print(f"{naam:30s} {len(rows):3d} rijen, {inv} in het venster")

json.dump(out, open("tmp-run/ra_dec07_bx.json", "w"), indent=1, ensure_ascii=False)

# vergelijking met de /events-daglijst
print("\n--- bevestiging per duel ---")
n_ok = n_tot = 0
for naam, rows in rl["per_comp"].items():
    bx = out.get(naam, {}).get("rows", [])
    for r in rows:
        n_tot += 1
        h, a = teamnames.norm(r["home"]), teamnames.norm(r["away"])
        hit = next((b for b in bx if teamnames.norm(b["home"]) == h and teamnames.norm(b["away"]) == a), None)
        if hit is None:
            hits = [b for b in bx if teamnames.is_abbreviation(r["home"], b["home"])
                    or teamnames.is_abbreviation(b["home"], r["home"])]
            hit = hits[0] if len(hits) == 1 else None
        n_ok += hit is not None
        print(f"  {r['kickoff_nl']}  {naam[:22]:22s} {r['home']} – {r['away']}: "
              + (f"BX 1X2 {hit['odds']} ({hit['books']} boeken)" if hit else "NIET bij BetExplorer"))
print(f"bevestigd door een tweede bron: {n_ok} van {n_tot}")
