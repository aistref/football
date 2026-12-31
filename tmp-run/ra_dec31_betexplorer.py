#!/usr/bin/env python3
"""Run A 31 dec 2026 — derde bron op de NUL: BetExplorer-fixturepagina's.
Rem van 13 dec 2026: BetExplorer's 'Today' is de KALENDERDAG, niet het inzetvenster
[08:00 NL 31 dec, 08:00 NL 1 jan). Filter daarom op het aftrapmoment, niet op het label."""
import json, sys, time
sys.path.insert(0, "/home/user/football")
from datetime import date
from scripts import betexplorer as bx
from scripts.runwindow import belongs_to_run

DAY = date(2026, 12, 31)
# De competities die gisteren duels hadden plus de grootste vijf: waar een duel vandaag
# het meest waarschijnlijk zou staan.
COMPS = ["Premier League (ENG)", "Championship (ENG)", "Scottish Premiership (SCO)",
         "Primeira Liga (POR)", "Serie A (ITA)", "La Liga (ESP)", "Eredivisie (NED)"]

res = {}
for comp in COMPS:
    url = bx.KNOWN_LEAGUE_URLS.get(comp)
    if not url:
        res[comp] = {"status": "geen_slug"}
        print(f"  {comp:30s} GEEN SLUG")
        continue
    try:
        rows = bx.fetch_league_fixtures(url)
    except Exception as e:
        res[comp] = {"status": f"fout: {type(e).__name__}: {e}"}
        print(f"  {comp:30s} FOUT {type(e).__name__}: {e}")
        time.sleep(1.0)
        continue
    inw = []
    for m in rows:
        ko = bx.kickoff_nl(getattr(m, "kickoff", "") or "", DAY)
        if ko and belongs_to_run(ko.isoformat(), DAY):
            inw.append(f"{m.home} - {m.away} @ {ko:%H:%M}")
    res[comp] = {"status": "ok", "rijen": len(rows), "in_venster": len(inw), "detail": inw}
    print(f"  {comp:30s} {len(rows):3d} fixturerijen, {len(inw)} in het venster")
    time.sleep(1.0)

json.dump({"day": DAY.isoformat(), "per_comp": res}, open("/home/user/football/tmp-run/ra_dec31_betexplorer.json", "w"), indent=1, ensure_ascii=False)
print(f"\nTOTAAL in het inzetvenster volgens BetExplorer: {sum(v.get('in_venster', 0) for v in res.values())}")
