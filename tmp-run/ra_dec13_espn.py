"""Stage 0 — Run A 13 dec 2026. Uitslagen van 12 dec via de ESPN site-API.

Fotmob geeft sinds 2 dec HTTP 401 (vandaag opnieuw gemeten op twee routes, onveranderd) en
football-data.co.uk staat pas t/m 5-9 dec, dus geen van de twee gebruikelijke routes levert de
uitslagen van gisteren. ESPN's site-API is op 6 dec als werkend gemeten (5/5 proefduels, met
boxscore) en staat in source-health als `espn_site_api: ok_ongedocumenteerd`.

Een eindstand is een UITKOMST en komt na de beslissing, dus par. 2 (anti-circulariteit) is hier
niet in het geding - dezelfde soort bron als het afwikkelen in Stage 0 altijd is. De odds die
ESPN in `pickcenter` meelevert worden niet gelezen.

De negentien openstaande rijen staan onder een competitielabel dat uit de sportkey van The Odds
API komt, en dat label is voor vier duels niet de werkelijke divisie (Malaga - Barcelona staat
onder La Liga, Le Havre - Le Mans en CS Maritimo - Rio Ave onder Ligue 1 respectievelijk
Primeira Liga). Daarom wordt er niet per competitie gezocht maar een index over ALLE plausibele
ESPN-competities gebouwd, en pas daarna gekoppeld. Alleen een eenduidige treffer telt.
"""
import difflib, json, time, unicodedata, urllib.error, urllib.request
from datetime import date

DAG = "20261212"
CODES = [
    "eng.1", "eng.2", "eng.3", "eng.4", "eng.fa", "eng.league_cup",
    "esp.1", "esp.2", "esp.copa_del_rey",
    "ita.1", "ita.2", "ita.coppa_italia",
    "ger.1", "ger.2", "ger.dfb_pokal",
    "fra.1", "fra.2", "fra.coupe_de_france",
    "ned.1", "ned.2", "ned.cup",
    "por.1", "por.2", "tur.1", "sco.1", "sco.2", "den.1", "pol.1", "gre.1", "bel.1",
    "uefa.champions", "uefa.europa", "uefa.europa.conf",
]


def fold(s: str) -> str:
    s = unicodedata.normalize("NFKD", (s or "").lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    for a, b in (("ø", "o"), ("ł", "l"), ("đ", "d"), ("ß", "ss"), ("æ", "ae")):
        s = s.replace(a, b)
    return " ".join(c for c in s if c.isalnum() or c == " ").strip()


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "football-routine/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""
    except Exception as e:
        return 0, str(e).encode()


index, per_code = [], {}
for code in CODES:
    st, body = get(f"https://site.api.espn.com/apis/site/v2/sports/soccer/{code}/scoreboard?dates={DAG}")
    if st != 200:
        per_code[code] = f"HTTP {st}"
        continue
    evs = json.loads(body).get("events", [])
    n = 0
    for e in evs:
        comp = (e.get("competitions") or [{}])[0]
        cs = comp.get("competitors") or []
        if len(cs) != 2:
            continue
        home = next((c for c in cs if c.get("homeAway") == "home"), None)
        away = next((c for c in cs if c.get("homeAway") == "away"), None)
        if not home or not away:
            continue
        status = ((comp.get("status") or {}).get("type") or {})
        index.append({
            "code": code,
            "home": (home.get("team") or {}).get("displayName", ""),
            "away": (away.get("team") or {}).get("displayName", ""),
            "hg": home.get("score"), "ag": away.get("score"),
            "completed": bool(status.get("completed")),
            "state": status.get("name"), "detail": status.get("detail"),
        })
        n += 1
    per_code[code] = f"{n} duels"
    time.sleep(0.25)

print("per ESPN-competitie:")
for c, v in per_code.items():
    print(f"   {c:26} {v}")
print(f"\ntotaal duels in de index: {len(index)}")

rows = []
for l in open("data/shadow.jsonl"):
    l = l.strip()
    if not l:
        continue
    d = json.loads(l)
    if d.get("result") in (None, "pending", ""):
        rows.append(d)


def ratio(a, b):
    return difflib.SequenceMatcher(None, fold(a), fold(b)).ratio()


MIN_SCORE, MIN_MARGE = 0.62, 0.10
res, mislukt = {}, []
for d in rows:
    home, away = d["match"].split(" – ", 1)
    scored = sorted(((min(ratio(e["home"], home), ratio(e["away"], away)), e) for e in index),
                    reverse=True, key=lambda t: t[0])
    beste, e = scored[0]
    tweede = scored[1][0] if len(scored) > 1 else 0.0
    if beste < MIN_SCORE or (beste - tweede) < MIN_MARGE:
        mislukt.append([d["id"], d["match"], f"niet eenduidig (beste {beste:.2f} op "
                                             f"{e['home']} - {e['away']}, tweede {tweede:.2f})"])
        continue
    if not e["completed"] or e["hg"] is None or e["ag"] is None:
        mislukt.append([d["id"], d["match"], f"niet afgelopen bij de bron ({e['state']}, {e['detail']})"])
        continue
    res[d["id"]] = {"match": d["match"], "score": f"{int(e['hg'])}-{int(e['ag'])}",
                    "espn": f"{e['home']} - {e['away']}", "code": e["code"],
                    "koppelscore": round(beste, 3), "markt": d.get("market"),
                    "selectie": d.get("selection"), "odds": d.get("odds"),
                    "competition": d.get("competition"), "run": d.get("run")}

print(f"\ngekoppeld: {len(res)} · niet gekoppeld: {len(mislukt)}")
for i, m, r in mislukt:
    print(f"   NIET  {m:44} {r}")
for i, v in sorted(res.items()):
    print(f"   OK    {v['match']:44} {v['score']:6} ({v['code']}, {v['koppelscore']})")
json.dump({"res": res, "mislukt": mislukt, "per_code": per_code},
          open("tmp-run/ra_dec13_espn.json", "w"), indent=1, ensure_ascii=False)
