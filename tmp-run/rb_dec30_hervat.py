#!/usr/bin/env python3
"""Run B 30 dec 2026 — hervattingsdatum per stilliggende competitie, zelf gemeten."""
import json, re, sys, time, urllib.request
sys.path.insert(0, "/home/user/football")

PAGES = {
    "Czech First League (CZE)": "https://www.betexplorer.com/football/czech-republic/1-liga/",
    "Greek Super League (GRE)": "https://www.betexplorer.com/football/greece/super-league/",
    "Eliteserien (NOR)": "https://www.betexplorer.com/football/norway/eliteserien/",
    "Allsvenskan (SWE)": "https://www.betexplorer.com/football/sweden/allsvenskan/",
    "Croatian HNL (CRO)": "https://www.betexplorer.com/football/croatia/hnl/",
    "Hungarian NB I (HUN)": "https://www.betexplorer.com/football/hungary/nb-i/",
    "Romanian SuperLiga (ROU)": "https://www.betexplorer.com/football/romania/liga-1/",
    "MLS (USA)": "https://www.betexplorer.com/football/usa/mls/",
    "Série A (BRA)": "https://www.betexplorer.com/football/brazil/serie-a/",
}
DATE = re.compile(r"\b(\d{2})\.(\d{2})\.(\d{4})\b")

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 football-routine/1.0"})
    with urllib.request.urlopen(req, timeout=45) as r:
        return r.read().decode("utf-8", "replace")

out = {}
for naam, url in PAGES.items():
    try:
        html = get(url)
        found = sorted({(y, m, d) for d, m, y in DATE.findall(html)})
        toekomst = [f"{y}-{m}-{d}" for y, m, d in found if f"{y}-{m}-{d}" > "2026-12-30"]
        out[naam] = {"bytes": len(html), "eerstvolgende": toekomst[0] if toekomst else None,
                     "eerste_vijf": toekomst[:5]}
        print(f"  {naam:30s} {len(html):7d} bytes  eerstvolgende datum op de pagina: "
              f"{toekomst[0] if toekomst else '—'}   {toekomst[:3]}")
    except Exception as e:
        out[naam] = {"fout": str(e)}
        print(f"  {naam:30s} FOUT {e}")
    time.sleep(0.5)
json.dump(out, open("/home/user/football/tmp-run/rb_dec30_hervat.json", "w"), indent=1, ensure_ascii=False)
