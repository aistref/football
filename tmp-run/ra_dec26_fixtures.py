#!/usr/bin/env python3
"""Run A 26 dec 2026 — daglijst met aftraptijden uit de ESPN site-API."""
import json, sys, time, urllib.request
from datetime import date, datetime, timezone

sys.path.insert(0, "/home/user/football")
from scripts.runwindow import belongs_to_run, kickoff_nl, playable

BASE = "https://site.api.espn.com/apis/site/v2/sports/soccer"

# De Run A-runlijst, met de ESPN-code erbij. Bekers doen mee sinds 16 dec (cups.EARLY_START).
RUNA = {
    "Premier League (ENG)": "eng.1",
    "Serie A (ITA)": "ita.1",
    "La Liga (ESP)": "esp.1",
    "Bundesliga (GER)": "ger.1",
    "Ligue 1 (FRA)": "fra.1",
    "Championship (ENG)": "eng.2",
    "Eredivisie (NED)": "ned.1",
    "Primeira Liga (POR)": "por.1",
    "Belgian Pro League (BEL)": "bel.1",
    "Süper Lig (TUR)": "tur.1",
    "Scottish Premiership (SCO)": "sco.1",
    "Danish Superliga (DEN)": "den.1",
    "Ekstraklasa (POL)": "pol.1",
    "UEFA Champions League": "uefa.champions",
    "UEFA Europa League": "uefa.europa",
    "UEFA Conference League": "uefa.europa.conf",
    "FA Cup (ENG)": "eng.fa",
    "Coppa Italia (ITA)": "ita.coppa_italia",
    "KNVB Beker (NED)": "ned.cup",
    "DFB Pokal (GER)": "ger.dfb_pokal",
    "Copa del Rey (ESP)": "esp.copa_del_rey",
    "League Cup (ENG)": "eng.league_cup",
}

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "football-routine/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return json.loads(r.read().decode())
    except Exception as e:
        return {"_error": str(e)}

def dag(code, day):
    body = get(f"{BASE}/{code}/scoreboard?dates={day:%Y%m%d}")
    if "_error" in body:
        return None, body["_error"]
    out = []
    for e in body.get("events") or []:
        comp = (e.get("competitions") or [{}])[0]
        cs = comp.get("competitors") or []
        h = next((c for c in cs if c.get("homeAway") == "home"), None)
        a = next((c for c in cs if c.get("homeAway") == "away"), None)
        if not h or not a:
            continue
        st = ((comp.get("status") or {}).get("type") or {})
        out.append({
            "espn_id": e.get("id"),
            "home": (h.get("team") or {}).get("displayName", ""),
            "away": (a.get("team") or {}).get("displayName", ""),
            "kickoff_utc": e.get("date"),
            "state": st.get("name"),
        })
    return out, None

DAY = date(2026, 12, 26)
rows, fouten, leeg = [], {}, []
for naam, code in RUNA.items():
    alles, err = [], None
    for d in (DAY, date(2026, 12, 27)):
        got, e = dag(code, d)
        if e:
            err = e
        elif got:
            alles.extend(got)
        time.sleep(0.15)
    if err:
        fouten[naam] = err
        continue
    inwindow = [m for m in alles if m["kickoff_utc"] and belongs_to_run(m["kickoff_utc"], DAY)]
    if not inwindow:
        leeg.append((naam, len(alles)))
    for m in inwindow:
        m["competition"] = naam
        m["espn_code"] = code
        m["kickoff_nl"] = kickoff_nl(m["kickoff_utc"])
        m["playable"] = playable(m["kickoff_utc"])
        rows.append(m)

rows.sort(key=lambda m: m["kickoff_utc"])
print(f"RUN A {DAY} — {len(rows)} duels in het inzetvenster [08:00 NL 26 dec, 08:00 NL 27 dec)\n")
for m in rows:
    vlag = "" if m["playable"] else "  <-- AL AFGETRAPT, GEEN BET"
    print(f"  {m['kickoff_nl']}  {m['competition']:28s} {m['home']} - {m['away']}{vlag}")
print(f"\nLEEG ({len(leeg)}):")
for n, tot in leeg:
    print(f"  {n:28s} (daglijsten gaven {tot} duels, geen in het venster)")
print(f"\nFOUTEN ({len(fouten)}): {fouten}")

with open("/tmp/claude-0/-home-user-football/9394433b-a346-550d-a873-77ff3b64b0fa/scratchpad/ra_fixtures.json", "w") as f:
    json.dump({"rows": rows, "leeg": leeg, "fouten": fouten}, f, ensure_ascii=False, indent=1)
