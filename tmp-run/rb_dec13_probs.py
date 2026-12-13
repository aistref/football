"""Stage 3+5 (kansen) — Run B 13 dec 2026, MEETSTAND (§3).
Selecteert op de schoten-xG-methode (uitweg c) en logt de splitsmethode ernaast (uitweg b).
Geen credits: alles komt van football-data.co.uk.
"""
import json
import re as _re
from datetime import date
from scripts import meetstand

DAY = date(2026, 12, 13)
rl = json.load(open("tmp-run/rb_dec13_runlist.json"))
bx = json.load(open("tmp-run/rb_dec13_bx.json"))

# De vijf competities zonder sportkey staan alleen bij BetExplorer. Dat is geen naamverschil maar
# een echte tweede bron (§3 Stage 1): zonder deze stap vallen CZE, CRO, HUN en ROU stil weg.
_TODAY = _re.compile(r"^(today|13\.12\.)", _re.I)
for comp in rl["runlist"]:
    if rl["per_comp"].get(comp):
        continue
    b = bx.get(comp, {})
    if b.get("status") != "ok":
        continue
    for r in b["rows"]:
        if not (r["is_today"] or _TODAY.match((r["when"] or "").strip())):
            continue
        hhmm = (r["when"] or "").split()[-1]
        # BetExplorer's "Today" is de KALENDERDAG, en het inzetvenster is dat niet: het loopt van
        # 08:00 NL tot 08:00 NL (§3 Stage 1, `runwindow`). Een aftrap vóór 08:00 NL hoort bij de
        # run van GISTEREN — die kon hem nog bedienen, deze niet meer. Zonder deze rem kwam
        # Vancouver Whitecaps – St. Louis City (MLS, 03:00 NL) hier terug, terwijl Run B van
        # 12 december hem al in zijn venster had en in zijn rapport staat. Dat is de spiegel van
        # de fout van 24 september: toen viel een MLS-duel buiten élke run, hier zou het in twee
        # runrapporten staan.
        if hhmm[:2].isdigit() and int(hhmm[:2]) < 8:
            print(f"  BUITEN HET VENSTER  {comp}: {r['home']} – {r['away']} om {hhmm} NL "
                  f"(vóór 08:00 — hoort bij de run van 12 dec)")
            continue
        rl["per_comp"].setdefault(comp, []).append({
            "event_id": None, "home": r["home"], "away": r["away"],
            "kickoff_utc": None, "kickoff_nl": f"2026-12-13 {hhmm}",
            "sport_key": None, "playable": True, "fixture_source": "betexplorer",
            "bx_odds": r["odds"], "bx_books": r["books"]})

out = {}
for comp, rows in rl["per_comp"].items():
    for r in rows:
        key = f"{comp}|{r['home']} – {r['away']}"
        px, whyx = meetstand.xg_proxy_probs(comp, r["home"], r["away"], DAY)
        ps, whys = meetstand.split_probs(comp, r["home"], r["away"], DAY)
        rec = {"competition": comp, **r,
               "xg_proxy": None, "xg_proxy_reden": whyx,
               "split": None, "split_reden": whys}
        for lab, p in (("xg_proxy", px), ("split", ps)):
            if p:
                rec[lab] = {"lambda_home": round(p.lambda_home, 4), "lambda_away": round(p.lambda_away, 4),
                            "home": round(p.home, 5), "draw": round(p.draw, 5), "away": round(p.away, 5),
                            "over_2_5": round(p.over_2_5, 5), "btts": round(p.btts, 5)}
        out[key] = rec
        print(f"{r['kickoff_nl']}  {comp[:24]:24s} {r['home']} – {r['away']}")
        print(f"    schoten-xG : {whyx:55s} " + (f"1X2 {px.home:.3f}/{px.draw:.3f}/{px.away:.3f}  "
              f"lam {px.lambda_home:.2f}-{px.lambda_away:.2f}  O2.5 {px.over_2_5:.3f}  BTTS {px.btts:.3f}" if px else ""))
        print(f"    splits     : {whys:55s} " + (f"1X2 {ps.home:.3f}/{ps.draw:.3f}/{ps.away:.3f}  "
              f"lam {ps.lambda_home:.2f}-{ps.lambda_away:.2f}  O2.5 {ps.over_2_5:.3f}  BTTS {ps.btts:.3f}" if ps else ""))

json.dump(out, open("tmp-run/rb_dec13_probs.json", "w"), indent=1, ensure_ascii=False)
n = sum(1 for v in out.values() if v["xg_proxy"])
print(f"\n{n} van {len(out)} duels met een schoten-xG-kans; "
      f"{sum(1 for v in out.values() if v['split'])} met een splitskans")
