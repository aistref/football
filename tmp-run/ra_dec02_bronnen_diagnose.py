"""Waarom zit elke dichte bron dicht? Diagnose, geen omzeiling.

Aanleiding: de gebruiker vroeg op 2 dec 2026 waarom Fotmob dicht is en waarom de andere
bronnen onbruikbaar zijn. De helft van de statussen in source-health is maanden geleden
overgenomen conform Stage 3 ("bekende status, geen tijd aan verliezen"), dus de opgeslagen
reden is deels van augustus. Dit script meet ze opnieuw.

Het leest alleen wat de server vrijwillig teruggeeft: statuscode, de headers die de oorzaak
benoemen, en de eerste bytes van het antwoord om het foutbeeld te herkennen. Geen headless
browser, geen challenge-solver, geen proxy, geen tokens (§3 Stage 3, "Niet doen").
"""
import json, re, urllib.request, urllib.error, socket

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}

DOELEN = [
    ("fotmob",            "https://www.fotmob.com/api/data/matches?date=20261202", "prob/xG"),
    ("fotmob_homepage",   "https://www.fotmob.com/",                              "prob/xG"),
    ("understat",         "https://understat.com/getLeagueData/EPL/2026",          "prob/xG"),
    ("understat_pagina",  "https://understat.com/league/EPL",                      "prob/xG"),
    ("fbref",             "https://fbref.com/en/comps/9/Premier-League-Stats",      "prob"),
    ("footystats",        "https://footystats.org/",                               "prob"),
    ("forebet",           "https://www.forebet.com/en/football-tips-and-predictions-for-today", "prob"),
    ("predictz",          "https://www.predictz.com/predictions/",                  "prob"),
    ("xgscore",           "https://xgscore.io/",                                    "prob"),
    ("prognosist",        "https://prognosist.com/",                                "prob (markt-vermengd)"),
    ("oddschecker",       "https://www.oddschecker.com/football",                   "odds"),
    ("oddsportal",        "https://www.oddsportal.com/football/netherlands/eredivisie/", "odds"),
    ("flashscore",        "https://www.flashscore.com/football/",                   "fixtures"),
    ("bbc_sport",         "https://www.bbc.com/sport/football/scores-fixtures",     "fixtures"),
    ("sportinglife",      "https://www.sportinglife.com/football/fixtures-results", "fixtures"),
    ("betfair_blog",      "https://betting.betfair.com/football/",                  "voorspellingen"),
    ("matchbook_blog",    "https://news.matchbook.com/",                            "voorspellingen"),
    ("pinnacle_articles", "https://www.pinnacle.com/en/betting-articles/soccer/",   "voorspellingen"),
    ("betexplorer",       "https://www.betexplorer.com/football/england/premier-league/", "odds (werkt)"),
    ("footballdata_couk", "https://www.football-data.co.uk/mmz4281/2627/E0.csv",    "prob (werkt)"),
]

MARKERS = [
    ("Cloudflare-challenge (bewust dichtgezet voor bots)",
     (r"Just a moment", r"cf-browser-verification", r"challenge-platform", r"cf_chl_opt",
      r"Enable JavaScript and cookies to continue")),
    ("Cloudflare-blokpagina (Attention Required / Ray ID)",
     (r"Attention Required", r"Cloudflare Ray ID", r"Error 1020", r"Access denied")),
    ("DataDome / PerimeterX / Imperva-bot-muur",
     (r"datadome", r"PerimeterX", r"_Incapsula_", r"Imperva")),
    ("pagina vult zich in de browser (JS-only)",
     (r"__NEXT_DATA__", r"window\.__NUXT__", r"id=\"root\"></div>", r"ng-app")),
]

def classificeer(body: bytes) -> list[str]:
    txt = body[:200_000].decode("utf-8", "replace")
    return [naam for naam, pats in MARKERS
            if any(re.search(p, txt, re.I) for p in pats)]

uit = []
for naam, url, rol in DOELEN:
    rij = {"bron": naam, "rol": rol, "url": url}
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
            rij["status"] = r.status
            hdr = dict(r.headers)
            body = r.read(400_000)
    except urllib.error.HTTPError as e:
        rij["status"] = e.code
        hdr = dict(e.headers or {})
        try:
            body = e.read(400_000) or b""
        except Exception:
            body = b""
    except (urllib.error.URLError, socket.timeout, TimeoutError) as e:
        rij["status"] = "geen verbinding"
        rij["fout"] = f"{type(e).__name__}: {str(e)[:120]}"
        uit.append(rij)
        print(f"{naam:20s} {'--':>4}  {rij['fout']}")
        continue
    rij["server"] = hdr.get("server", "")
    rij["content_type"] = (hdr.get("content-type") or "")[:40]
    rij["bytes"] = len(body)
    rij["verdachte_headers"] = {k: v for k, v in hdr.items()
                                if k.lower().startswith(("x-mas", "cf-", "x-fm", "x-datadome",
                                                          "x-robots", "x-amzn", "retry-after"))}
    rij["foutbeeld"] = classificeer(body)
    rij["is_json"] = body.lstrip()[:1] in (b"{", b"[")
    uit.append(rij)
    mark = " | ".join(rij["foutbeeld"]) or ("JSON" if rij["is_json"] else "—")
    print(f"{naam:20s} {rij['status']!s:>4}  {rij['server'][:14]:14s} "
          f"{rij['bytes']:>8d}b  {mark}")

json.dump(uit, open("tmp-run/ra_dec02_bronnen_diagnose.json", "w"), indent=1, ensure_ascii=False)
print("\nweggeschreven naar tmp-run/ra_dec02_bronnen_diagnose.json")
