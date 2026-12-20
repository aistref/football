"""Stage 0 — tweede uitslagbron. settling.DayIndex draait sinds 18 dec op ESPN (Fotmob 403),
dus ESPN is niet langer bruikbaar als ONAFHANKELIJKE controle. football-data.co.uk levert de
uitslagen van de competitieduels gratis en is een andere bron dan ESPN.
"""
import json
from datetime import date
from scripts import meetstand, footballdata, teamnames

DAY = date(2026, 12, 19)
OPEN = [
    ("pick", "Premier League (ENG)", "Leeds United", "Fulham"),
    ("pick", "Premier League (ENG)", "Liverpool", "Tottenham Hotspur"),
    ("pick", "Eredivisie (NED)", "Fortuna Sittard", "Sparta Rotterdam"),
    ("shadow", "Eredivisie (NED)", "FC Utrecht", "Heerenveen"),
    ("shadow", "Championship (ENG)", "Norwich City", "Wolverhampton Wanderers"),
    ("shadow", "Championship (ENG)", "Bristol City", "Cardiff City"),
    ("shadow", "Serie A (ITA)", "AS Roma", "Juventus"),
    ("shadow", "Eredivisie (NED)", "Excelsior", "AZ Alkmaar"),
    ("shadow", "Greek Super League (GRE)", "Asteras Tripolis", "PAOK Thessaloniki"),
    ("shadow", "Greek Super League (GRE)", "AE Kifisia FC", "Atromitos Athens"),
    ("shadow", "LaLiga2 (ESP)", "Sabadell FC", "Las Palmas"),
    ("shadow", "LaLiga2 (ESP)", "Burgos CF", "Girona FC"),
    ("shadow", "League Two (ENG)", "York City", "Crawley Town"),
]

cache = {}
out = []
for soort, comp, home, away in OPEN:
    if comp not in cache:
        try:
            cache[comp] = meetstand.season_matches(comp, DAY) or []
        except Exception as exc:
            cache[comp] = f"{type(exc).__name__}: {exc}"
    ms = cache[comp]
    if isinstance(ms, str):
        out.append([soort, comp, f"{home} – {away}", None, ms]); continue
    teams = sorted({t for m in ms for t in (m.home, m.away)})
    h = meetstand.resolve(home, teams); a = meetstand.resolve(away, teams)
    hit = [m for m in ms if m.home == h and m.away == a and m.date == DAY]
    if not hit:
        hit = [m for m in ms if m.home == h and m.away == a]
        hit = [m for m in hit if m.date and abs((m.date - DAY).days) <= 1]
    if hit:
        m = hit[-1]
        out.append([soort, comp, f"{home} – {away}", f"{m.home_goals}-{m.away_goals}", f"fd {m.date}"])
    else:
        out.append([soort, comp, f"{home} – {away}", None,
                    f"niet in de bron (koppeling h={h} a={a}, {len(ms)} duels)"])

for soort, comp, naam, score, note in out:
    print(f"{soort:7s} {naam:44s} {str(score):8s} {note}")
json.dump(out, open("tmp-run/ra_dec20_verify.json", "w"), indent=1, ensure_ascii=False)
