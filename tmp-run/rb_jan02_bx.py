"""Derde fixturebron — BetExplorer /fixtures/ voor de vijf competities zonder sportkey.
Run B 2 jan 2027. CRO en HUN gaven bij ESPN HTTP 400, dus dit is daar de ENIGE werkende bron.
0 credits."""
import json, sys
sys.path.insert(0, "/home/user/football")
from datetime import date
from scripts import betexplorer as bx
from scripts.runwindow import window

DAY = date(2027, 1, 2)
START, EIND = window(DAY)
VIJF = ["Czech First League (CZE)", "Croatian HNL (CRO)", "Hungarian NB I (HUN)",
        "Romanian SuperLiga (ROU)", "Keuken Kampioen Divisie (NED)"]

out = {}
for comp in VIJF:
    url = bx.KNOWN_LEAGUE_URLS.get(comp)
    try:
        rows = bx.fetch_league_fixtures(url)
    except Exception as e:
        out[comp] = {"fout": f"{type(e).__name__}: {e}"}
        print(f"  {comp:32s} FOUT {type(e).__name__}: {e}")
        continue
    inw, eerste = [], None
    for m in rows:
        ko = bx.kickoff_nl(m.when, DAY)
        if ko is None:
            continue
        kou = ko.astimezone(START.tzinfo)
        if eerste is None or kou < eerste:
            eerste = kou
        if START <= kou < EIND:
            inw.append({"home": m.home, "away": m.away, "kickoff_nl": ko.strftime("%Y-%m-%d %H:%M")})
    out[comp] = {"totaal": len(rows), "in_venster": len(inw),
                 "eerstvolgende": eerste.isoformat() if eerste else None, "duels": inw}
    print(f"  {comp:32s} {len(rows):3d} fixtures, {len(inw)} in het venster"
          + (f"   eerstvolgende {eerste.isoformat()}" if eerste else "   (geen datum herkend)"))

json.dump(out, open("/home/user/football/tmp-run/rb_jan02_bx.json", "w"), indent=1, ensure_ascii=False)
print(f"\n{sum(v.get('in_venster', 0) for v in out.values())} duel(s) in het venster over de vijf")
