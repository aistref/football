"""Stage 3 vooraf — Fotmob en Understat vandaag OPNIEUW meten, niet uit source-health overnemen."""
import urllib.request, urllib.error
from scripts.fotmob import UA as FH

URLS = [("fotmob daglijst", "https://www.fotmob.com/api/data/matches?date=20261209"),
        ("fotmob competitie", "https://www.fotmob.com/api/data/leagues?id=47&season=2026%2F2027"),
        ("understat competitie", "https://understat.com/league/EPL/2026"),
        ("understat home", "https://understat.com/")]
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
for lab, u in URLS:
    hdrs = FH if "fotmob" in u else UA
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=hdrs), timeout=30) as r:
            body = r.read()
        extra = ""
        if "understat" in u:
            extra = (f" | teamsData: {'JA' if b'teamsData' in body else 'NEE'}"
                     f" | errors.css: {'JA' if b'errors.css' in body else 'NEE'}")
        print(f"{lab:22s} HTTP {r.status}  {len(body)} bytes{extra}")
    except urllib.error.HTTPError as e:
        print(f"{lab:22s} HTTP {e.code}  ({u})")
    except Exception as e:
        print(f"{lab:22s} {type(e).__name__}: {e}")
