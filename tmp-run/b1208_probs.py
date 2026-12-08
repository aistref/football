"""Run B 8 dec 2026 — kansen volgens de meetstand: schoten-xG selecteert, splits erbij gelogd."""
import json, os, sys
from datetime import date
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from scripts import meetstand

DAY = date(2026,12,8)
MATCHES = [
  ("Serie B (ITA)", "Benevento", "Padova", "2026-12-08T12:30:00+01:00"),
  ("Serie B (ITA)", "Carrarese", "Pisa", "2026-12-08T15:00:00+01:00"),
  ("Serie B (ITA)", "L.R. Vicenza", "Mantova", "2026-12-08T15:00:00+01:00"),
  ("Serie B (ITA)", "Ascoli", "Juve Stabia", "2026-12-08T17:15:00+01:00"),
  ("Serie B (ITA)", "Sampdoria", "Modena", "2026-12-08T19:30:00+01:00"),
  ("Keuken Kampioen Divisie (NED)", "Venlo", "Waalwijk", "2026-12-08T18:45:00+01:00"),
]
out = []
for comp, h, a, ko in MATCHES:
    p_xg, why_xg = meetstand.xg_proxy_probs(comp, h, a, DAY)
    p_sp, why_sp = meetstand.split_probs(comp, h, a, DAY)
    rec = {"competition": comp, "home": h, "away": a, "kickoff_nl": ko,
           "xg_why": why_xg, "split_why": why_sp}
    for tag, p in (("xg", p_xg), ("split", p_sp)):
        if p is None: continue
        rec[tag] = {"lam_h": round(p.lambda_home,4), "lam_a": round(p.lambda_away,4),
                    "p_home": round(p.home,4), "p_draw": round(p.draw,4),
                    "p_away": round(p.away,4), "p_over25": round(p.over_2_5,4),
                    "p_btts": round(p.btts,4)}
        rec[tag+"_grid"] = [[round(x,10) for x in row] for row in p.grid]
    out.append(rec)
    print(f"{h:14s} - {a:14s} xg={rec.get('xg') and (rec['xg']['lam_h'], rec['xg']['lam_a'])} "
          f"({why_xg}) | split={rec.get('split') and (rec['split']['lam_h'], rec['split']['lam_a'])} ({why_sp})",
          flush=True)
json.dump(out, open(os.path.join(os.path.dirname(__file__),'b1208_probs.json'),'w'), indent=1)
