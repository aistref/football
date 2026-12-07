"""De samengevoegde daglijst van Run B, 7 dec 2026 — /events plus de duels die alleen
BetExplorer heeft. Dat tweede deel is deze run de helft van de dag: vijf competities van de
runlijst hebben geen sportkey bij The Odds API (CZE, CRO, HUN, ROU, KKD), dus zonder de
tweede bron zouden die stil als GEEN WEDSTRIJD in het rapport staan (§3 Stage 1).
Namen worden met teamnames.norm en daarna meetstand.resolve gekoppeld; "Panetolikos" tegen
"Panetolikos Agrinio" is naamnormalisatie en geen verschil in dekking.
"""
import json, re
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from scripts import meetstand, teamnames

NL = ZoneInfo("Europe/Amsterdam")
rl = json.load(open("tmp-run/rb_dec07_runlist.json"))
bx = json.load(open("tmp-run/rb_dec07_bx.json"))
START = datetime.fromisoformat(rl["venster"][0]); END = datetime.fromisoformat(rl["venster"][1])
HHMM = re.compile(r"(\d{1,2}):(\d{2})")


def _same_team(a: str, b: str) -> bool:
    """Zelfde ploeg ondanks een extra plaatsnaam: "Atromitos" vs "Atromitos Athens"."""
    x, y = teamnames.norm(a), teamnames.norm(b)
    if x == y:
        return True
    if x.startswith(y + " ") or y.startswith(x + " "):
        return True
    return x.split()[0] == y.split()[0] and min(len(x.split()[0]), len(y.split()[0])) >= 5


day = {}
for naam in rl["mee"]:
    rows = [dict(r) for r in rl["per_comp"].get(naam, [])]
    cand = [b for b in bx.get(naam, {}).get("rows", []) if b["vandaag"]]
    # 1. bestaande /events-duels koppelen aan een BetExplorer-rij (voor het 1X2-marktgemiddelde)
    for r in rows:
        hit = next((b for b in cand if teamnames.norm(b["home"]) == teamnames.norm(r["home"])
                    and teamnames.norm(b["away"]) == teamnames.norm(r["away"])), None)
        if hit is None and cand:
            h = meetstand.resolve(r["home"], [b["home"] for b in cand])
            a = meetstand.resolve(r["away"], [b["away"] for b in cand])
            hit = next((b for b in cand if b["home"] == h and b["away"] == a), None)
        if hit is None and cand:
            # Koppel op het PAAR in plaats van per ploeg. `meetstand.resolve` valt op
            # "Panetolikos Agrinio" tegen "Panetolikos" net buiten zijn difflib-grens (0,733
            # tegen 0,75), en dan zou hetzelfde duel twee keer in de daglijst staan: een keer
            # uit /events en een keer uit BetExplorer. Een paar waarvan BEIDE namen elkaar
            # bevatten of dezelfde eerste twee tokens delen, is hetzelfde duel.
            pair = [b for b in cand if _same_team(r["home"], b["home"]) and _same_team(r["away"], b["away"])]
            if len(pair) == 1:
                hit = pair[0]
                print(f"  gekoppeld op het paar: {r['home']} – {r['away']}  <->  "
                      f"{hit['home']} – {hit['away']}  (naamnormalisatie, geen verschil in dekking)")
        r["bx"] = hit
        r["bevestigd_tweede_bron"] = hit is not None
    # 2. duels die ALLEEN BetExplorer heeft
    gekoppeld = {id(r["bx"]) for r in rows if r["bx"]}
    for b in cand:
        if id(b) in gekoppeld:
            continue
        m = HHMM.search(b["when"] or "")
        if not m:
            print(f"  LET OP {naam}: {b['home']} – {b['away']} zonder tijdlabel ({b['when']!r}) — overgeslagen")
            continue
        ko_nl = datetime(2026, 12, 7, int(m.group(1)), int(m.group(2)), tzinfo=NL)
        ko = ko_nl.astimezone(timezone.utc)
        if not (START <= ko < END):
            continue
        rows.append({"event_id": None, "home": b["home"], "away": b["away"],
                     "kickoff_utc": ko.isoformat().replace("+00:00", "Z"),
                     "kickoff_nl": ko_nl.strftime("%Y-%m-%d %H:%M"),
                     "sport_key": None, "playable": True,
                     "fixture_source": "betexplorer", "bx": b,
                     "bevestigd_tweede_bron": False})
    rows.sort(key=lambda r: r["kickoff_utc"])
    day[naam] = rows

tot = sum(len(v) for v in day.values())
print(f"\nDAGLIJST Run B 7 dec 2026 — {tot} duels in [{START:%H:%M}Z, {END:%H:%M}Z) "
      f"= [08:00 NL 7 dec, 08:00 NL 8 dec)\n")
for naam, rows in day.items():
    if not rows: continue
    for r in rows:
        src = {"oddsapi_events": "/events" + (" + BetExplorer" if r["bx"] else ""),
               "betexplorer": "ALLEEN BetExplorer (geen sportkey)"}[r["fixture_source"]]
        print(f"  {r['kickoff_nl'][11:]}  {naam:28s} {r['home']} – {r['away']:22s} {src}"
              + (f"  1X2 {r['bx']['odds']}" if r["bx"] else ""))
leeg = [n for n, v in day.items() if not v]
print("\ngeen wedstrijd in het venster:", ", ".join(leeg))
json.dump({"venster": rl["venster"], "per_comp": day}, open("tmp-run/rb_dec07_daylist.json", "w"),
          indent=1, ensure_ascii=False)
