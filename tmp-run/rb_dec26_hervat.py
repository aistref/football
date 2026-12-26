#!/usr/bin/env python3
"""Run B 26 dec 2026 — hervattingsdatum voor de competities met nul fixturerijen.

Leest de competitiepagina onder de agenda (de werkwijze van Run B 23 dec 2026): de
wedstrijdtabel met ploegnamen, waaruit de eerstvolgende speeldatum blijkt.
"""
import json, re, sys, time, urllib.request

sys.path.insert(0, "/home/user/football")
from scripts.betexplorer import KNOWN_LEAGUE_URLS, HEADERS

SCRATCH = "/tmp/claude-0/-home-user-football/6148e34b-3981-5727-a2c7-e8e12c3d7b0b/scratchpad"
LEEG = ["Czech First League (CZE)", "Eliteserien (NOR)", "Allsvenskan (SWE)",
        "Croatian HNL (CRO)", "Hungarian NB I (HUN)", "Romanian SuperLiga (ROU)",
        "MLS (USA)", "Série A (BRA)"]

DATUM = re.compile(r"\b(\d{2}\.\d{2}\.\d{4})\b")
out = {}
for comp in LEEG:
    base = KNOWN_LEAGUE_URLS[comp]
    url = base + "fixtures/"
    for u in (url, base):
        try:
            req = urllib.request.Request(u, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=40) as r:
                html = r.read().decode("utf-8", "replace")
        except Exception as e:
            out[comp] = {"url": u, "fout": str(e)}
            continue
        datums = sorted(set(DATUM.findall(html)),
                        key=lambda d: (d[6:], d[3:5], d[:2]))
        toekomst = [d for d in datums if (d[6:], d[3:5], d[:2]) > ("2026", "12", "26")]
        out[comp] = {"url": u, "bytes": len(html), "datums_gevonden": len(datums),
                     "eerstvolgend": toekomst[0] if toekomst else None,
                     "eerste_vijf": toekomst[:5]}
        if toekomst:
            break
        time.sleep(0.3)
    v = out[comp]
    print(f"  {comp:32s} {v.get('eerstvolgend') or v.get('fout') or 'geen datum'}  ({v.get('bytes','-')} bytes)")
    time.sleep(0.3)

json.dump(out, open(f"{SCRATCH}/rb_hervat.json", "w"), ensure_ascii=False, indent=1)
