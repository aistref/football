"""Stage 0 — Run A 2 dec 2026. Fotmob geeft HTTP 401, dus de uitslagen komen van het
/scores-endpoint van The Odds API (de sleutel die we hebben; 2 credits per competitie).
football-data.co.uk staat nog op 28 nov voor E2/E3 en kon de duels van 1 dec niet leveren.
"""
import json, os, urllib.request, urllib.error
from scripts import oddsapi

key = os.environ["ODDS_API_KEY"]
want = {"soccer_england_league1", "soccer_england_league2", "soccer_epl",
        "soccer_spain_la_liga", "soccer_spl"}
res, meta = {}, {}
for sk in sorted(want):
    url = f"{oddsapi.BASE}/sports/{sk}/scores/?apiKey={key}&daysFrom=2&dateFormat=iso"
    try:
        with urllib.request.urlopen(urllib.request.Request(url), timeout=45) as r:
            hdr = dict(r.headers); body = json.loads(r.read())
    except urllib.error.HTTPError as e:
        meta[sk] = f"HTTP {e.code}"; continue
    meta[sk] = {"kosten": hdr.get("x-requests-last"), "over": hdr.get("x-requests-remaining")}
    rows = []
    for ev in body:
        if not ev.get("completed"):
            continue
        sc = {s["name"]: s["score"] for s in (ev.get("scores") or [])}
        rows.append({"home": ev["home_team"], "away": ev["away_team"],
                     "commence": ev["commence_time"],
                     "hg": sc.get(ev["home_team"]), "ag": sc.get(ev["away_team"])})
    res[sk] = rows
    print(f"{sk:32s} {len(rows):3d} afgeronde duels")
    for r_ in rows:
        print(f"    {r_['commence'][:10]}  {r_['home']} {r_['hg']} - {r_['ag']} {r_['away']}")
print("\ncredits:", json.dumps(meta))
json.dump({"scores": res, "meta": meta}, open("tmp-run/ra_dec02_scores.json", "w"), indent=1, ensure_ascii=False)
