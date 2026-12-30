#!/usr/bin/env python3
"""Run B 30 dec 2026 — BetExplorer, nu met de BEVESTIGDE slugs uit KNOWN_LEAGUE_URLS.

De eerste poging gebruikte geraden slugs voor CZE en ROU; die leiden naar de homepage
(HTTP 200, 292.031 bytes, nul rijen) en dat leest als 'geen wedstrijden'. Precies de
stille faalvorm die coverage.json bij deze bron beschrijft.
"""
import json, re, sys, time, urllib.request
sys.path.insert(0, "/home/user/football")
from scripts import betexplorer as bx

ZONDER_SPORTKEY = ["Czech First League (CZE)", "Croatian HNL (CRO)", "Hungarian NB I (HUN)",
                   "Romanian SuperLiga (ROU)", "Keuken Kampioen Divisie (NED)"]
DATE = re.compile(r"\b(\d{2})\.(\d{2})\.(\d{4})\b")

def haal(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 football-routine/1.0"})
    with urllib.request.urlopen(req, timeout=45) as r:
        return r.geturl(), r.read().decode("utf-8", "replace")

out = {}
for naam in ZONDER_SPORTKEY:
    base = bx.KNOWN_LEAGUE_URLS[naam]
    rec = {"url": base}
    # a. redirectcontrole — een slug die naar de homepage gaat is geen meting
    final, html = haal(base)
    rec["final_url"] = final
    rec["redirect_naar_homepage"] = final.rstrip("/") == "https://www.betexplorer.com"
    rec["bytes"] = len(html)
    toekomst = sorted({f"{y}-{m}-{d}" for d, m, y in DATE.findall(html)})
    toekomst = [t for t in toekomst if t > "2026-12-30"]
    rec["eerstvolgende_datum_op_pagina"] = toekomst[0] if toekomst else None
    # b. de fixturepagina, met de herhaalpoging die fetch_league_fixtures zelf doet
    try:
        rows = bx.fetch_league_fixtures(base.rstrip("/") + "/fixtures/")
        rec["fixturerijen"] = len(rows)
        rec["vandaag"] = sum(1 for r in rows if getattr(r, "is_today", False))
        rec["eerste"] = [f"{r.when} | {r.home} - {r.away}" for r in rows[:3]]
    except Exception as e:
        rec["fixturerijen"] = None
        rec["fout"] = str(e)
    out[naam] = rec
    vlag = "  <-- REDIRECT NAAR HOMEPAGE, GEEN METING" if rec["redirect_naar_homepage"] else ""
    print(f"  {naam:30s} {rec['bytes']:7d} bytes  rijen={rec['fixturerijen']} "
          f"vandaag={rec.get('vandaag')}  eerstvolgende={rec['eerstvolgende_datum_op_pagina']}{vlag}")
    for e in rec.get("eerste", []):
        print(f"      {e}")
    time.sleep(0.6)

json.dump(out, open("/home/user/football/tmp-run/rb_dec30_bx2.json", "w"), indent=1, ensure_ascii=False)
