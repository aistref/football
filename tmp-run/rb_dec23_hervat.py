"""Wanneer hervatten de stille competities? De fixturetabel van BetExplorer geeft nul rijen bij
een lange onderbreking, maar de PAGINA noemt de eerstvolgende speeldatum wel. Dat onderscheid
is de vraag die Run B van 22 dec openliet voor Kroatie: een bron die zwijgt is niet hetzelfde
als een lege kalender, en de inhoud van de pagina beslist welke van de twee het is.
"""
import re, urllib.request
from collections import Counter
from scripts import betexplorer

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
DATUM = re.compile(r"\b(\d{2})\.(\d{2})\.(\d{4})\b")

STIL = ["Czech First League (CZE)", "Eliteserien (NOR)", "Allsvenskan (SWE)",
        "Croatian HNL (CRO)", "Hungarian NB I (HUN)", "Romanian SuperLiga (ROU)",
        "Segunda División (ESP)", "Serie B (ITA)", "2. Bundesliga (GER)",
        "Swiss Super League (SUI)", "Austrian Bundesliga (AUT)",
        "Keuken Kampioen Divisie (NED)", "English League One (ENG)",
        "English League Two (ENG)", "MLS (USA)", "Série A (BRA)"]

for naam in STIL:
    url = betexplorer.KNOWN_LEAGUE_URLS[naam]
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=45) as r:
            h = r.read().decode("utf8", "replace")
    except Exception as exc:
        print(f"{naam:32s} {type(exc).__name__}: {exc}"); continue
    toekomst = sorted({f"{y}-{m}-{d}" for d, m, y in DATUM.findall(h) if f"{y}{m}{d}" > "20261223"})
    print(f"{naam:32s} {len(h):7d} bytes · eerstvolgende datum op de pagina: "
          f"{toekomst[0] if toekomst else 'GEEN — de pagina noemt geen toekomstige datum'}"
          f"{'  (daarna ' + ', '.join(toekomst[1:4]) + ')' if len(toekomst) > 1 else ''}")
