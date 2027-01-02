"""Feiten per ploeg voor de voorbeschouwingen — uit football-data.co.uk (par. 6h regel 5).

Fotmob geeft 403, dus dit is de bron die uitslagen en schoten nog levert. Alles hieronder komt
uit het bestand van het lopende seizoen dat `meetstand.season_matches` al ophaalt.
"""
import json, sys
from datetime import date
sys.path.insert(0, "/home/user/football")
from datetime import datetime
from scripts import meetstand, teamnames


def dag(m):
    try:
        return datetime.strptime(m.date, "%d/%m/%Y").date()
    except Exception:
        return date(1900, 1, 1)

DAY = date(2027, 1, 2)
DUELS = [
    ("Premier League (ENG)", "Liverpool", "Coventry City"),
    ("La Liga (ESP)", "Espanyol", "Barcelona"),
    ("Primeira Liga (POR)", "Sporting CP", "Santa Clara"),
    ("La Liga (ESP)", "Real Sociedad", "Osasuna"),
    ("La Liga (ESP)", "Levante", "Valencia"),
    ("Premier League (ENG)", "Brentford", "Crystal Palace"),
]

out = {}
for comp, home, away in DUELS:
    ms = meetstand.season_matches(comp, DAY)
    teams = sorted({m.home for m in ms} | {m.away for m in ms})
    blok = {"competition": comp, "n_duels_seizoen": len(ms)}
    for rol, naam in (("home", home), ("away", away)):
        t = meetstand.resolve(naam, teams)
        if not t:
            blok[rol] = {"naam": naam, "gevonden": False}
            continue
        eigen = [m for m in ms if m.home == t or m.away == t]
        eigen.sort(key=dag)
        def rij(m):
            thuis = m.home == t
            vb, vt = (m.hg, m.ag) if thuis else (m.ag, m.hg)
            sot = m.sot or (None, None)
            sb = (sot[0] if thuis else sot[1])
            st = (sot[1] if thuis else sot[0])
            return {"datum": dag(m).isoformat(),
                    "thuis": thuis, "tegenstander": (m.away if thuis else m.home),
                    "voor": vb, "tegen": vt,
                    "uitslag": f"{vb}-{vt}",
                    "res": "W" if vb > vt else ("G" if vb == vt else "V"),
                    "sot_voor": sb, "sot_tegen": st}
        rijen = [rij(m) for m in eigen]
        thuisr = [r for r in rijen if r["thuis"]]
        uitr = [r for r in rijen if not r["thuis"]]
        def tel(rs):
            if not rs:
                return {}
            return {"n": len(rs),
                    "W": sum(1 for r in rs if r["res"] == "W"),
                    "G": sum(1 for r in rs if r["res"] == "G"),
                    "V": sum(1 for r in rs if r["res"] == "V"),
                    "voor": sum(r["voor"] for r in rs), "tegen": sum(r["tegen"] for r in rs),
                    "sot_voor_pw": round(sum(r["sot_voor"] or 0 for r in rs) / len(rs), 2),
                    "sot_tegen_pw": round(sum(r["sot_tegen"] or 0 for r in rs) / len(rs), 2),
                    "boven_2_5": sum(1 for r in rs if r["voor"] + r["tegen"] > 2.5),
                    "boven_3_5": sum(1 for r in rs if r["voor"] + r["tegen"] > 3.5),
                    "beide_scoorden": sum(1 for r in rs if r["voor"] > 0 and r["tegen"] > 0),
                    "clean_sheets": sum(1 for r in rs if r["tegen"] == 0),
                    "niet_gescoord": sum(1 for r in rs if r["voor"] == 0)}
        blok[rol] = {"naam": naam, "tabelnaam": t, "gevonden": True,
                     "totaal": tel(rijen), "thuis": tel(thuisr), "uit": tel(uitr),
                     "laatste_5": rijen[-5:], "laatste_5_thuis": thuisr[-5:], "laatste_5_uit": uitr[-5:]}
    # onderlinge duels dit seizoen
    th = blok.get("home", {}).get("tabelnaam")
    ta = blok.get("away", {}).get("tabelnaam")
    if th and ta:
        h2h = [{"datum": dag(m).isoformat(), "thuis": m.home, "uit": m.away,
                "uitslag": f"{m.hg}-{m.ag}"}
               for m in ms if {m.home, m.away} == {th, ta}]
        blok["h2h_dit_seizoen"] = h2h
    out[f"{home} – {away}"] = blok

json.dump(out, open("tmp-run/ra_jan02_dossier.json", "w"), indent=1, ensure_ascii=False)
for k, v in out.items():
    print(f"\n=== {k}  ({v['competition']}, {v['n_duels_seizoen']} duels in het bestand) ===")
    for rol in ("home", "away"):
        b = v[rol]
        if not b.get("gevonden"):
            print(f"  {b['naam']}: NIET GEVONDEN")
            continue
        t, h, u = b["totaal"], b["thuis"], b["uit"]
        print(f"  {b['naam']:18s} totaal {t['W']}-{t['G']}-{t['V']} ({t['voor']}:{t['tegen']}), "
              f"thuis {h.get('W')}-{h.get('G')}-{h.get('V')} ({h.get('voor')}:{h.get('tegen')}), "
              f"uit {u.get('W')}-{u.get('G')}-{u.get('V')} ({u.get('voor')}:{u.get('tegen')})")
        print(f"     sot/duel voor {t['sot_voor_pw']} tegen {t['sot_tegen_pw']}; "
              f"boven 2.5 in {t['boven_2_5']}/{t['n']}, boven 3.5 in {t['boven_3_5']}/{t['n']}, "
              f"beide scoorden {t['beide_scoorden']}/{t['n']}, clean sheets {t['clean_sheets']}, "
              f"niet gescoord {t['niet_gescoord']}")
        print("     laatste 5: " + ", ".join(
            f"{r['datum'][5:]} {'T' if r['thuis'] else 'U'} {r['tegenstander'][:14]} {r['uitslag']}"
            for r in b["laatste_5"]))
    if v.get("h2h_dit_seizoen"):
        print("  onderling dit seizoen: " + ", ".join(
            f"{x['datum']} {x['thuis']} {x['uitslag']} {x['uit']}" for x in v["h2h_dit_seizoen"]))
