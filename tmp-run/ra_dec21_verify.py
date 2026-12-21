"""Stage 0 — tweede uitslagbron voor de uitslagen van 20 dec: football-data.co.uk.

settling.DayIndex draait sinds 18 dec op ESPN (Fotmob 403), dus ESPN kan zichzelf niet
controleren. Deze stap kijkt of football-data.co.uk inmiddels is bijgetrokken.
LET OP: `meetstand.season_matches` geeft `m.date` als RUWE football-data-tekst (DD/MM/YYYY),
niet als `date`. De versie van 20 dec vergeleek die string met een `date` en kreeg daardoor
altijd "niet gevonden" — hier wordt hij eerst geparset.
"""
import json
from datetime import date
from scripts import meetstand

DAY = date(2026, 12, 20)
OPEN = [
    ("pick", "Eredivisie (NED)", "NEC Nijmegen", "ADO Den Haag"),
    ("pick", "Premier League (ENG)", "Sunderland", "Crystal Palace"),
    ("pick", "Eredivisie (NED)", "Go Ahead Eagles", "Ajax"),
    ("shadow", "Scottish Premiership (SCO)", "Rangers", "Hearts"),
    ("shadow", "Eredivisie (NED)", "PSV Eindhoven", "FC Zwolle"),
    ("shadow", "Eredivisie (NED)", "Feyenoord", "FC Twente Enschede"),
    ("shadow", "La Liga (ESP)", "Deportivo La Coruña", "Real Madrid"),
    ("shadow", "Eredivisie (NED)", "SC Cambuur", "Groningen"),
    ("shadow", "Belgian Pro League (BEL)", "Westerlo", "Gent"),
    ("shadow", "La Liga (ESP)", "Celta Vigo", "Atlético Madrid"),
    ("shadow", "Bundesliga (GER)", "Union Berlin", "TSG Hoffenheim"),
    ("shadow", "Premier League (ENG)", "Arsenal", "Manchester United"),
]
cache, out = {}, []
for soort, comp, home, away in OPEN:
    if comp not in cache:
        try:
            # dag + 1, want season_matches geeft alleen duels VOOR `day`
            cache[comp] = meetstand.season_matches(comp, date(2026, 12, 22)) or []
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
        out.append([soort, comp, f"{home} – {away}", f"{m.home_goals}-{m.away_goals}", f"fd {m.date}"])
    else:
        ds = [d for d in (meetstand._parse_fd_date(m.date) for m in ms) if d]
        out.append([soort, comp, f"{home} – {away}", None,
                    f"niet in de bron (h={h} a={a}, {len(ms)} duels, laatste {max(ds) if ds else '?'})"])
for soort, comp, naam, score, note in out:
    print(f"{soort:7s} {naam:44s} {str(score):8s} {note}")
json.dump(out, open("tmp-run/ra_dec21_verify.json", "w"), indent=1, ensure_ascii=False)
