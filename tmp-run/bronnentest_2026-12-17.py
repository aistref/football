"""Bronnentest op drie proefwedstrijden van 17 dec 2026 — welke GRATIS bron levert per duel iets?

Aanleiding: de gebruiker vroeg op 6 dec 2026 "doe vanavond eens wat tests op 5 proefwedstrijden
morgen om te kijken welke bron werkt. Loop alle gratis bronnen langs." De diagnose van 2 dec
(`ra_dec02_bronnen_diagnose.py`) mat alleen of een site antwoordt; deze test meet per WEDSTRIJD of
de bron dat duel kent en wat hij erover levert.

Regels, gelijk aan die diagnose: één gewone GET per pagina, geen headless browser, geen
challenge-solver, geen token, geen proxy (§3 Stage 3). Een muur is een uitkomst, geen opdracht.

    python3 tmp-run/bronnentest_2026-12-17.py      # schrijft tmp-run/bronnentest_2026-12-17.json
"""
import csv, io, json, re, socket, sys, time, unicodedata, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from scripts import betexplorer, footballdata, xgscore  # noqa: E402

DAG, DAG_ISO = "20261217", "2026-12-17"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
      "Accept-Language": "en-GB,en;q=0.9"}

# (label, competitie, thuis-tokens, uit-tokens, espn-code, transfermarkt-code, coördinaten stadion)
DUELS = [
    ("Ajax – Getafe", "UEFA Conference League", ["ajax"], ["getafe"], "uefa.europa.conf",
     ("eredivisie", "NL1"), (52.314, 4.942)),
    ("Crewe – Salford", "English League Two (ENG)", ["crewe"], ["salford"], "eng.4",
     ("league-two", "GB4"), (53.087, -2.435)),
    ("Wisła Płock – Lech Poznań", "Ekstraklasa (POL)", ["plock"], ["lech"], "pol.1",
     ("pko-bp-ekstraklasa", "PL1"), (52.553, 19.687)),
]

MUREN = [("cloudflare", (r"Just a moment", r"challenge-platform", r"cf_chl_opt",
                         r"Enable JavaScript and cookies to continue")),
         ("cloudflare-blok", (r"Attention Required", r"Error 1020")),
         ("datadome/perimeterx", (r"datadome", r"PerimeterX", r"_Incapsula_"))]


def fold(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return s.replace("ø", "o").replace("æ", "ae").replace("ł", "l")


def get(url: str, headers: dict | None = None, limit: int = 3_000_000):
    h = dict(UA, **(headers or {}))
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
            return r.status, dict(r.headers), r.read(limit).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        try:
            body = e.read(200_000).decode("utf-8", "replace")
        except Exception:
            body = ""
        return e.code, dict(e.headers or {}), body
    except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError) as e:
        return None, {}, f"{type(e).__name__}: {str(e)[:100]}"


def muur(body: str) -> str | None:
    for naam, pats in MUREN:
        if any(re.search(p, body[:300_000], re.I) for p in pats):
            return naam
    return None


def beide(text: str, d) -> bool:
    # JSON-escapes (\u00f8) terugzetten zonder de rest van de UTF-8 te raken
    text = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), text)
    t = fold(text)
    return any(x in t for x in d[2]) and any(x in t for x in d[3])


RES: dict[str, dict] = {}


def zet(bron: str, rol: str, per_duel: dict, noot: str = "", status=None):
    RES[bron] = {"rol": rol, "status": status, "noot": noot, "duels": per_duel}
    vink = "".join("✓" if v.get("ok") else ("·" if v.get("ok") is False else "?") for v in per_duel.values())
    print(f"{bron:26} {str(status):>5}  {vink:5}  {noot[:90]}")


def per_pagina(bron, rol, url_of, *, extra=None, headers=None):
    """Eén pagina per duel (of één voor alle duels als url_of een str is); aanwezigheid van beide ploegen."""
    out, laatste = {}, None
    cache = {}
    for d in DUELS:
        url = url_of if isinstance(url_of, str) else url_of(d)
        if url not in cache:
            cache[url] = get(url, headers)
            time.sleep(0.4)
        st, hd, body = cache[url]
        laatste = st
        m = muur(body) if isinstance(body, str) else None
        ok = (st == 200 and not m and beide(body, d))
        info = {"ok": ok, "status": st, "url": url}
        if m:
            info["muur"] = m
        if extra and ok:
            info.update(extra(body, d))
        out[d[0]] = info
    muren = {v.get("muur") for v in out.values() if v.get("muur")}
    zet(bron, rol, out, ("muur: " + ",".join(muren)) if muren else "", laatste)


# ------------------------------------------------------------------ odds & fixtures

def t_betexplorer():
    out = {}
    for d in DUELS:
        url = betexplorer.KNOWN_LEAGUE_URLS.get(d[1])
        rows = betexplorer.fetch_league_fixtures(url + "fixtures/") if url else []
        hit = [r for r in rows if any(x in fold(r.home) for x in d[2]) and any(x in fold(r.away) for x in d[3])]
        out[d[0]] = ({"ok": True, "1x2_gem": hit[0].odds, "boeken": hit[0].bookmakers, "wanneer": hit[0].when}
                     if hit else {"ok": False, "rijen": len(rows)})
    zet("BetExplorer", "1X2-marktgemiddelde, fixtures", out, "alleen 1X2, gemiddelde", 200)


def t_oddsapi_events():
    import os
    from scripts.oddsapi import sport_key
    out = {}
    for d in DUELS:
        sk = sport_key(d[1])
        if not sk:
            out[d[0]] = {"ok": False, "reden": "geen sportkey"}
            continue
        st, hd, body = get(f"https://api.the-odds-api.com/v4/sports/{sk}/events?apiKey={os.environ['ODDS_API_KEY']}"
                           f"&commenceTimeFrom={DAG_ISO}T00:00:00Z&commenceTimeTo={DAG_ISO}T23:59:00Z")
        ev = json.loads(body) if st == 200 else []
        hit = [e for e in ev if beide(e["home_team"] + " " + e["away_team"], d)]
        out[d[0]] = {"ok": bool(hit), "kosten": hd.get("x-requests-last")}
    zet("The Odds API /events", "fixtures (0 credits; odds zelf betaald)", out, "events-lijst kost 0 credits", 200)


def t_espn():
    out = {}
    for d in DUELS:
        st, _, body = get(f"https://site.api.espn.com/apis/site/v2/sports/soccer/{d[4]}/scoreboard?dates={DAG}")
        if st != 200:
            out[d[0]] = {"ok": False, "status": st}
            continue
        evs = json.loads(body).get("events", [])
        hit = [e for e in evs if beide(e.get("name", "") + " " + e.get("shortName", ""), d)]
        if not hit:
            out[d[0]] = {"ok": False, "events_die_dag": len(evs)}
            continue
        eid = hit[0]["id"]
        st2, _, b2 = get(f"https://site.api.espn.com/apis/site/v2/sports/soccer/{d[4]}/summary?event={eid}")
        s = json.loads(b2) if st2 == 200 else {}
        gevuld = sorted(k for k, v in s.items() if v not in (None, [], {}, ""))
        # seizoensstatistiek per ploeg (schoten e.d.) — staat bij een toekomstig duel soms in boxscore
        box = s.get("boxscore", {}).get("teams", [])
        stats = sorted({st_["name"] for t in box for st_ in t.get("statistics", [])})[:12]
        out[d[0]] = {"ok": True, "event": eid, "velden": gevuld, "teamstats": stats,
                     "blessures": bool(s.get("injuries")), "h2h": bool(s.get("headToHeadGames")),
                     "vorm": bool(s.get("lastFiveGames") or s.get("form"))}
        time.sleep(0.3)
    zet("ESPN (site.api)", "fixtures, vorm, h2h, opstellingen", out, "ongedocumenteerd, geen contract", 200)


def t_bbc():
    per_pagina("BBC Sport", "fixtures, opstellingen (dag zelf)",
               f"https://www.bbc.com/sport/football/scores-fixtures/{DAG_ISO}")


def t_sportinglife():
    per_pagina("Sporting Life", "fixtures (JSON in __NEXT_DATA__)",
               f"https://www.sportinglife.com/football/fixtures-results/{DAG_ISO}")


def t_flashscore():
    slug = {"uefa.europa.conf": "europe/conference-league", "eng.4": "england/league-two", "pol.1": "poland/ekstraklasa"}
    per_pagina("Flashscore", "fixtures", lambda d: f"https://www.flashscore.com/football/{slug[d[4]]}/fixtures/")


def t_thesportsdb():
    per_pagina("TheSportsDB (key 123)", "fixtures",
               f"https://www.thesportsdb.com/api/v1/json/123/eventsday.php?d={DAG_ISO}&s=Soccer")


def t_footballdata_org():
    st, _, body = get(f"https://api.football-data.org/v4/matches?dateFrom={DAG_ISO}&dateTo={DAG_ISO}")
    out = {d[0]: {"ok": False, "status": st} for d in DUELS}
    zet("football-data.org", "fixtures, standen (12 comp. gratis)", out,
        f"zonder sleutel: HTTP {st} — gratis sleutel vereist; dekt alleen La Liga van deze vijf", st)


def t_fotmob():
    st, hd, _ = get(f"https://www.fotmob.com/api/data/matches?date={DAG}")
    out = {d[0]: {"ok": False} for d in DUELS}
    zet("Fotmob", "xG, context (was de hoofdbron)", out, f"x-mas-rejected: {hd.get('x-mas-rejected')}", st)


def t_oddsportal():
    slug = {"uefa.europa.conf": "europe/conference-league", "eng.4": "england/league-two", "pol.1": "poland/ekstraklasa"}
    per_pagina("OddsPortal", "odds (al gedekt)", lambda d: f"https://www.oddsportal.com/football/{slug[d[4]]}/")


# ------------------------------------------------------------------ kansinput

def t_footballdata_couk():
    from datetime import datetime
    def dt(s):
        for f in ("%d/%m/%Y", "%d/%m/%y", "%Y-%m-%d"):
            try:
                return datetime.strptime(s, f)
            except ValueError:
                pass
        return datetime.min
    out = {}
    for d in DUELS:
        spec = footballdata.competition_spec(d[1])
        if not spec:
            out[d[0]] = {"ok": False, "reden": "competitie niet gedekt"}
            continue
        ms = (footballdata.fetch_division(spec[1], 2026, permanent=False) if spec[0] == "main"
              else footballdata.fetch_extra(spec[1], spec[2]))
        cur_season = max(m.season for m in ms)
        cur = [m for m in ms if m.season == cur_season]
        teams = {m.home for m in cur} | {m.away for m in cur}
        h = any(any(x in fold(t) for x in d[2]) for t in teams)
        a = any(any(x in fold(t) for x in d[3]) for t in teams)
        out[d[0]] = {"ok": h and a, "seizoen": cur_season, "duels": len(cur),
                     "met_schoten": sum(1 for m in cur if m.shots),
                     "laatste": str(max(dt(m.date) for m in cur).date())}
    zet("football-data.co.uk", "uitslagen + schoten (kansinput)", out, "CSV, wekelijks bijgewerkt", 200)


def t_xgscore():
    preds = []
    for f in (xgscore.fetch_today, xgscore.fetch_week):
        try:
            preds += f()
        except Exception as e:
            print("  xgscore:", e)
    out = {}
    for d in DUELS:
        hit = [p for p in preds if beide(p.home + " " + p.away + " " + p.match_slug, d)]
        out[d[0]] = ({"ok": True, "pick": hit[0].pick, "kans": hit[0].probability,
                      "competitie": hit[0].competition_slug} if hit else {"ok": False})
    zet("xGscore", "modelkans per duel (geen team-xG)", out,
        f"{len(preds)} voorspellingen in today+week", 200)


def t_understat():
    st, _, body = get("https://understat.com/league/La_liga")
    off = "come back soon" in body.lower()
    out = {d[0]: {"ok": False} for d in DUELS}
    zet("Understat", "team-xG (top 5 + RPL)", out, "onderhoudspagina, hele site" if off else "", st)


def t_clubelo():
    out = {}
    st, _, body = get(f"http://api.clubelo.com/{DAG_ISO}")
    rows = list(csv.DictReader(io.StringIO(body))) if st == 200 and body.startswith("Rank") else []
    st2, _, home = get("http://clubelo.com/")
    for d in DUELS:
        clubs = [r for r in rows]
        h = [r for r in clubs if any(x in fold(r["Club"]) for x in d[2])]
        a = [r for r in clubs if any(x in fold(r["Club"]) for x in d[3])]
        info = {"ok": bool(h and a)}
        if h and a:
            info["elo"] = (round(float(h[0]["Elo"])), round(float(a[0]["Elo"])))
        info["op_homepage"] = st2 == 200 and beide(home, d)
        out[d[0]] = info
    zet("ClubElo", "Elo-rating per club", out,
        f"API {st} ({len(rows)} clubs), site {st2}", st)


def t_footballxg():
    per_pagina("footballxg.com", "xG-tabellen (bron onbekend)", "https://footballxg.com/")


PS_SLUG = {"uefa.europa.conf": ("eredivisie", "la-liga"), "eng.4": "league-two", "pol.1": "ekstraklasa"}


def _team_xg(body: str, tokens: list[str]):
    import html as _h
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", body, flags=re.S)
    t = fold(_h.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))))
    for tok in tokens:
        m = re.search(re.escape(tok) + r"[^0-9]{0,40}(\d+) played (\d+) ([\d.]+) ([\d.]+)", t)
        if m:
            return {"duels": int(m.group(1)), "xg": float(m.group(3)), "xg_per_duel": float(m.group(4))}
    return None


def t_playerstats():
    out = {}
    for d in DUELS:
        sl = PS_SLUG[d[4]]
        sh_, sa_ = (sl, sl) if isinstance(sl, str) else sl
        st, _, body = get(f"https://playerstats.football/{sh_}/stats/xg")
        st2, _, body2 = (st, _, body) if sa_ == sh_ else get(f"https://playerstats.football/{sa_}/stats/xg")
        h = _team_xg(body, d[2]) if st == 200 else None
        a = _team_xg(body2, d[3]) if st2 == 200 else None
        out[d[0]] = {"ok": bool(h and a), "status": st, "thuis": h, "uit": a}
        time.sleep(0.5)
    zet("playerstats.football", "team-xG voor (xGA niet server-side)", out,
        "bron niet genoemd; robots.txt staat alles toe", 200)


def t_xglab():
    slug = {}
    out = {}
    for d in DUELS:
        if d[4] not in slug:
            out[d[0]] = {"ok": False, "reden": "competitie niet gedekt (alleen top 5, UCL, MLS)"}
            continue
        st, _, body = get(f"https://xglab.io/{slug[d[4]]}/2026/teams")
        out[d[0]] = {"ok": st == 200 and beide(body, d), "status": st}
    zet("xglab.io", "team-xG/xGA/xPts (top 5, UCL, MLS)", out, "'licensed match data', bron niet genoemd", 200)


def t_statmuse():
    out = {}
    for d in DUELS[:1]:
        st, _, body = get("https://www.statmuse.com/fc/ask/ajax-expected-goals-this-season")
        num = re.findall(r"(\d+\.\d+)\s*(?:expected goals|xG)", body)
        out[d[0]] = {"ok": st == 200 and bool(num), "status": st, "voorbeeld": num[:2]}
    for d in DUELS[1:]:
        out[d[0]] = {"ok": None}
    zet("StatMuse FC", "xG per vraag (alleen getest op Ajax)", out, "", out[DUELS[0][0]]["status"])


# ------------------------------------------------------------------ context

def t_transfermarkt():
    out = {}
    for d in DUELS:
        slug, code = d[5]
        st, _, body = get(f"https://www.transfermarkt.com/{slug}/verletztespieler/wettbewerb/{code}")
        m = muur(body)
        n = len(re.findall(r'class="hauptlink"', body)) if st == 200 else 0
        out[d[0]] = {"ok": st == 200 and not m and (any(x in fold(body) for x in d[2]) or
                                                     any(x in fold(body) for x in d[3])),
                     "status": st, "rijen": n, **({"muur": m} if m else {})}
        time.sleep(1.0)
    zet("Transfermarkt", "blessures, marktwaarde", out, "voorwaarden verbieden scrapen — grijs", out[DUELS[0][0]]["status"])


def t_sportsgambler():
    slug = {"uefa.europa.conf": "uefa-europa-conference-league", "eng.4": "england-league-two",
            "pol.1": "poland-ekstraklasa"}
    out = {}
    for d in DUELS:
        url = f"https://www.sportsgambler.com/injuries/football/{slug[d[4]]}/"
        st, _, body = get(url)
        m = muur(body)
        out[d[0]] = {"ok": st == 200 and not m and (any(x in fold(body) for x in d[2]) or
                                                     any(x in fold(body) for x in d[3])),
                     "status": st, **({"muur": m} if m else {})}
        time.sleep(0.4)
    zet("Sportsgambler", "blessures/schorsingen", out, "", out[DUELS[0][0]]["status"])


def t_weer():
    out = {}
    for d in DUELS:
        lat, lon = d[6]
        st, _, body = get(f"https://api.met.no/weatherapi/locationforecast/2.0/compact?lat={lat}&lon={lon}",
                          headers={"User-Agent": "football-routine-test/1.0"})
        ok = st == 200 and '"timeseries"' in body
        out[d[0]] = {"ok": ok, "status": st}
        time.sleep(0.3)
    st2, _, b2 = get(f"https://api.open-meteo.com/v1/forecast?latitude=37.38&longitude=-5.97&hourly=precipitation")
    zet("met.no (weer)", "weersverwachting stadion", out, f"Open-Meteo ter vergelijking: HTTP {st2}", 200)


def t_meetstand():
    from datetime import date as _date
    from scripts import meetstand
    out = {}
    for d in DUELS:
        home, away = {"Ajax – Getafe": ("Ajax", "Getafe"), "Crewe – Salford": ("Crewe", "Salford"),
                      "Wisła Płock – Lech Poznań": ("Plock", "Lech Poznan")}[d[0]]
        pc, wc = meetstand.xg_proxy_probs(d[1], home, away, _date(2026, 12, 17))
        pb, wb = meetstand.split_probs(d[1], home, away, _date(2026, 12, 17))
        out[d[0]] = {"ok": bool(pc), "schoten_xg": [round(pc.home, 3), round(pc.draw, 3), round(pc.away, 3)] if pc else wc,
                     "splits": [round(pb.home, 3), round(pb.draw, 3), round(pb.away, 3)] if pb else wb}
    zet("eigen meetstand (c) en (b)", "kansen uit football-data.co.uk", out, "schoten-xG selecteert, splits gelogd", 200)


# ------------------------------------------------------------------ muren (alleen status)

def t_muren():
    doelen = [("fbref", "https://fbref.com/en/comps/12/La-Liga-Stats"),
              ("FootyStats", "https://footystats.org/spain/la-liga"),
              ("Forebet", "https://www.forebet.com/en/football-predictions-from-yesterday"),
              ("PredictZ", "https://www.predictz.com/predictions/tomorrow/"),
              ("WhoScored", "https://www.whoscored.com/"),
              ("SofaScore", f"https://api.sofascore.com/api/v1/sport/football/scheduled-events/{DAG_ISO}"),
              ("Oddschecker", "https://www.oddschecker.com/football"),
              ("Premier Injuries", "https://www.premierinjuries.com/injury-table.php")]
    for naam, url in doelen:
        st, _, body = get(url)
        m = muur(body)
        zet(naam, "(muurcontrole)", {d[0]: {"ok": False} for d in DUELS},
            f"muur: {m}" if m else ("200 zonder muur" if st == 200 else ""), st)
        time.sleep(0.4)


if __name__ == "__main__":
    print(f"{'bron':26} {'HTTP':>5}  {'12345':5}  noot")
    for t in (t_betexplorer, t_oddsapi_events, t_espn, t_bbc, t_sportinglife, t_flashscore,
              t_thesportsdb, t_footballdata_org, t_fotmob, t_oddsportal,
              t_footballdata_couk, t_xgscore, t_understat, t_clubelo, t_footballxg, t_xglab,
              t_playerstats, t_statmuse, t_meetstand, t_transfermarkt, t_sportsgambler, t_weer, t_muren):
        try:
            t()
        except Exception as e:
            print(f"{t.__name__:26} FOUT in de test zelf: {type(e).__name__}: {e}")
            RES[t.__name__] = {"fout": f"{type(e).__name__}: {e}"}
    uit = ROOT / "tmp-run" / "bronnentest_2026-12-17.json"
    uit.write_text(json.dumps({"gemeten": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                               "duels": [d[0] for d in DUELS], "bronnen": RES},
                              ensure_ascii=False, indent=1, default=str))
    print(f"\n-> {uit.relative_to(ROOT)}")
