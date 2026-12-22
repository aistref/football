"""Stage 0 — tweede uitslagbron voor de uitslagen van 21 dec: football-data.co.uk.

settling.DayIndex draait sinds 18 dec op ESPN (Fotmob 403), dus ESPN kan zichzelf niet
controleren. Deze stap kijkt of football-data.co.uk inmiddels is bijgetrokken.
Zelfde datumparsing als tmp-run/ra_dec21_verify.py (m.date is RUWE DD/MM/YYYY-tekst).
"""
import json
from datetime import date
from scripts import meetstand

DAY = date(2026, 12, 21)
OPEN = [
    ("shadow", "Super Lig (TUR)", "Trabzonspor", "Kocaelispor"),
    ("shadow", "Primeira Liga (POR)", "Rio Ave FC", "Benfica"),
]
cache, out = {}, []
for soort, comp, home, away in OPEN:
    if comp not in cache:
        try:
            cache[comp] = meetstand.season_matches(comp, date(2026, 12, 23)) or []
        except Exception as exc:
            cache[comp] = f"{type(exc).__name__}: {exc}"
    ms = cache[comp]
    if isinstance(ms, str):
        out.append([soort, comp, f"{home} – {away}", None, ms]); continue
    teams = sorted({t for m in ms for t in (m.home, m.away)})
    h = meetstand.resolve(home, teams); a = meetstand.resolve(away, teams)
    hit = [m for m in ms if m.home == h and m.away == a
           and (meetstand._parse_fd_date(m.date) or date(1900, 1, 1)) == DAY]
    if hit:
        m = hit[-1]
        out.append([soort, comp, f"{home} – {away}", f"{m.hg}-{m.ag}", f"fd {m.date}"])
    else:
        ds = [d for d in (meetstand._parse_fd_date(m.date) for m in ms) if d]
        out.append([soort, comp, f"{home} – {away}", None,
                    f"niet in de bron (h={h} a={a}, {len(ms)} duels, laatste {max(ds) if ds else '?'})"])
for soort, comp, naam, score, note in out:
    print(f"{soort:7s} {naam:44s} {str(score):8s} {note}")
json.dump(out, open("tmp-run/ra_dec22_verify.json", "w"), indent=1, ensure_ascii=False)
