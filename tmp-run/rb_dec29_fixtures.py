#!/usr/bin/env python3
"""Run B 29 dec 2026 — daglijst met aftraptijden uit de ESPN site-API."""
import json, sys, time, urllib.request
from datetime import date

sys.path.insert(0, "/home/user/football")
from scripts.runwindow import belongs_to_run, kickoff_nl, playable

BASE = "https://site.api.espn.com/apis/site/v2/sports/soccer"

RUNB = {
    "Czech First League (CZE)": "cze.1",
    "Greek Super League (GRE)": "gre.1",
    "Eliteserien (NOR)": "nor.1",
    "Allsvenskan (SWE)": "swe.1",
    "Croatian HNL (CRO)": "cro.1",
    "Hungarian NB I (HUN)": "hun.1",
    "Romanian SuperLiga (ROU)": "rou.1",
    "Segunda División (ESP)": "esp.2",
    "Serie B (ITA)": "ita.2",
    "2. Bundesliga (GER)": "ger.2",
    "Swiss Super League (SUI)": "sui.1",
    "Austrian Bundesliga (AUT)": "aut.1",
    "Keuken Kampioen Divisie (NED)": "ned.2",
    "English League One (ENG)": "eng.3",
    "English League Two (ENG)": "eng.4",
    "MLS (USA)": "usa.1",
    "Série A (BRA)": "bra.1",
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

DAY = date(2026, 12, 29)
NEXT = date(2026, 12, 30)
rows, fouten, leeg, alles_per_comp = [], {}, [], {}
for naam, code in RUNB.items():
    alles, err = [], None
    for d in (DAY, NEXT):
        got, e = dag(code, d)
        if e:
            err = e
        elif got:
            alles.extend(got)
        time.sleep(0.15)
    alles_per_comp[naam] = alles
    if err:
        fouten[naam] = err
        continue
    inwindow = [m for m in alles if m["kickoff_utc"] and belongs_to_run(m["kickoff_utc"], DAY)]
    if not inwindow:
        leeg.append((naam, len(alles), [(m["kickoff_utc"], m["home"], m["away"]) for m in alles]))
    for m in inwindow:
        m["competition"] = naam
        m["espn_code"] = code
        m["kickoff_nl"] = kickoff_nl(m["kickoff_utc"])
        m["playable"] = playable(m["kickoff_utc"])
        rows.append(m)

rows.sort(key=lambda m: m["kickoff_utc"])
print(f"RUN B {DAY} — {len(rows)} duels in het inzetvenster [08:00 NL 29 dec, 08:00 NL 30 dec)\n")
for m in rows:
    vlag = "" if m["playable"] else "  <-- AL AFGETRAPT, GEEN BET"
    print(f"  {m['kickoff_nl']}  {m['competition']:30s} {m['home']} - {m['away']}{vlag}")
print(f"\nLEEG ({len(leeg)}):")
for n, tot, det in leeg:
    print(f"  {n:30s} (daglijsten 29+30 dec gaven {tot} duels, geen in het venster)")
    for k, h, a in det:
        print(f"      {k}  {h} - {a}")
print(f"\nFOUTEN ({len(fouten)}): {json.dumps(fouten, ensure_ascii=False)}")

with open("/home/user/football/tmp-run/rb_dec29_espn.json", "w") as f:
    json.dump({"rows": rows, "leeg": [[n, t, d] for n, t, d in leeg], "fouten": fouten,
               "alles_per_comp": alles_per_comp}, f, ensure_ascii=False, indent=1)
