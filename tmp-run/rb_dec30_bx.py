#!/usr/bin/env python3
"""Run B 30 dec 2026 — BetExplorer voor de vijf competities zonder sportkey."""
import json, sys, time
sys.path.insert(0, "/home/user/football")
from scripts import betexplorer

URLS = {
    "Czech First League (CZE)": "https://www.betexplorer.com/football/czech-republic/1-liga/fixtures/",
    "Croatian HNL (CRO)": "https://www.betexplorer.com/football/croatia/hnl/fixtures/",
    "Hungarian NB I (HUN)": "https://www.betexplorer.com/football/hungary/nb-i/fixtures/",
    "Romanian SuperLiga (ROU)": "https://www.betexplorer.com/football/romania/liga-1/fixtures/",
    "Keuken Kampioen Divisie (NED)": "https://www.betexplorer.com/football/netherlands/eerste-divisie/fixtures/",
}
out = {}
for naam, url in URLS.items():
    try:
        rows = betexplorer.fetch_league_fixtures(url)
        namen = [f"{getattr(r,'home','?')} - {getattr(r,'away','?')}" for r in rows[:4]]
        out[naam] = {"rijen": len(rows), "eerste": namen, "url": url}
        print(f"  {naam:30s} {len(rows):3d} fixturerijen   {namen[:2]}")
    except Exception as e:
        out[naam] = {"fout": str(e), "url": url}
        print(f"  {naam:30s} FOUT {e}")
    time.sleep(0.5)
json.dump(out, open("/home/user/football/tmp-run/rb_dec30_bx.json", "w"), indent=1, ensure_ascii=False)
