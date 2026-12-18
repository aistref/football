#!/usr/bin/env python3
"""Uitslagen en daglijsten bij de ESPN site-API — de terugval voor `settling.DayIndex`.

**Waarom dit bestaat (18 dec 2026, Run A).** Fotmob geeft sinds 2 december HTTP 403, en vier
controles van deze repo leunen op `settling.DayIndex` → `fotmob.fetch_fixtures`: `ledger.py open`,
`shadow.py open`, `calibration.py settle` en `margins.attach_results`. Die eerste twee vielen netjes
terug op de klok van twee uur (§0), maar de laatste twee hebben geen terugval en stonden stil:

| | stand op 18 dec 2026 |
|---|---|
| onafgewikkelde rijen in `data/calibration.jsonl` | **504**, waarvan 420 van 12 en 13 december |
| `recalibrate.load_fit().fitted_through` | **2026-12-01** — zeventien dagen oud |

§6b-5c eist dat dat getal op de vorige rundag staat of daarna, en dat een run het élke run
controleert. Het stond er niet, en het was ook geen stille fout — de oorzaak is bekend en staat in
`data/source-health.json`. Wat ontbrak was een tweede route, precies zoals §6c er voor het
dagrapport een eist: *"een route die alleen werkt zolang een host buiten onze invloed antwoordt, is
één route te weinig"*.

De ESPN site-API wordt sinds 6 december in élke run met de hand gebruikt om de picks en
schaduwrijen van gisteren af te wikkelen (`source-health`: `espn_site_api: ok_ongedocumenteerd`).
Deze module zet diezelfde route in de keten waar alle vier de controles doorheen gaan, zodat het
handwerk vanzelf verdwijnt.

    from scripts import espn
    fx = espn.fetch_fixtures(date(2026, 12, 17))     # zelfde VORM als fotmob.fetch_fixtures

**Wat het is en wat het niet is.** De vorm van het antwoord is met opzet gelijk aan die van
`fotmob.fetch_fixtures` — `{"leagues": [{"name": ..., "matches": [{"home": {"name": ...}, "away":
..., "status": {"scoreStr": "2-1", "finished": true, "cancelled": false}}]}]}` — zodat
`settling.DayIndex` er niets anders mee hoeft te doen. Het is **geen** vervanging van Fotmob: er
zit geen xG in, geen opstelling, geen context en geen match-id waar de rest van de repo mee werkt.
Alleen de eindstand, en dat is precies wat deze vier controles nodig hebben.

**Een eindstand is een UITKOMST en komt ná de beslissing**, dus §2 (anti-circulariteit) is hier
niet in het geding — dezelfde soort bron als het afwikkelen in Stage 0 altijd al was.

**Twee remmen.**

1. `COMPETITIES` is een vaste lijst codes. Een competitie die er niet in staat levert geen
   uitslagen, en dat is zichtbaar (de rij blijft open) in plaats van stil fout. Vul de lijst aan
   wanneer een runlijst groeit; raad geen codes.
2. De dagcache staat in `data/cache/espn/` en die map staat in `.gitignore`. Een uitslag die eenmaal
   is weggeschreven in `picks.jsonl`, `shadow.jsonl` of `calibration.jsonl` staat daar en komt niet
   uit deze cache terug.

Alleen de standaardbibliotheek.
"""

from __future__ import annotations

import argparse
import json
import time
import urllib.error
import urllib.request
from datetime import date, datetime
from pathlib import Path

BASE = "https://site.api.espn.com/apis/site/v2/sports/soccer"
CACHE = Path(__file__).resolve().parent.parent / "data" / "cache" / "espn"
PAUZE = 0.15          # seconden tussen twee verzoeken; ESPN is ongedocumenteerd, dus beleefd blijven
TIMEOUT = 40

# De competities van de drie runlijsten (`prompts/run-a.md`, `run-b.md`, `run-c.md`), plus de
# divisies eronder die `promotion.TIER2` gebruikt. Alleen codes die werkelijk een daglijst
# teruggeven; `pol.1` en `por.2` geven HTTP 400 en staan er daarom niet in.
COMPETITIES = (
    "eng.1", "eng.2", "eng.3", "eng.4", "eng.5", "eng.fa", "eng.league_cup",
    "esp.1", "esp.2", "esp.copa_del_rey",
    "ita.1", "ita.2", "ita.coppa_italia",
    "ger.1", "ger.2", "ger.3", "ger.dfb_pokal",
    "fra.1", "fra.2", "fra.coupe_de_france",
    "ned.1", "ned.2", "ned.cup",
    "por.1", "tur.1", "sco.1", "sco.2", "sco.3", "sco.4",
    "den.1", "bel.1", "gre.1", "aut.1", "sui.1", "nor.1", "swe.1", "rus.1", "ukr.1",
    "cze.1", "cro.1", "rou.1", "srb.1", "bul.1", "isr.1", "cyp.1",
    "usa.1", "mex.1", "bra.1", "arg.1", "chi.1", "col.1", "uru.1", "per.1", "par.1", "ecu.1",
    "jpn.1", "kor.1", "aus.1", "chn.1", "ksa.1",
    "uefa.champions", "uefa.europa", "uefa.europa.conf", "uefa.super_cup", "uefa.nations",
    "fifa.world", "fifa.worldq.uefa", "fifa.worldq.conmebol", "fifa.worldq.concacaf",
    "fifa.worldq.afc", "fifa.worldq.caf", "fifa.worldq.ofc", "fifa.friendly",
    "concacaf.nations.league", "conmebol.america", "uefa.euroq", "afc.asian.cup",
)


class EspnError(RuntimeError):
    pass


def _get(url: str) -> dict | None:
    req = urllib.request.Request(url, headers={"User-Agent": "football-routine/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            if r.status != 200:
                return None
            return json.loads(r.read())
    except urllib.error.HTTPError:
        return None
    except Exception:
        return None


def _competitie(code: str, day: date) -> list[dict]:
    """De duels van één ESPN-competitie op één dag, in Fotmob-vorm. Lege lijst bij een fout."""
    body = _get(f"{BASE}/{code}/scoreboard?dates={day:%Y%m%d}")
    if not body:
        return []
    out = []
    for e in body.get("events") or []:
        comp = (e.get("competitions") or [{}])[0]
        cs = comp.get("competitors") or []
        home = next((c for c in cs if c.get("homeAway") == "home"), None)
        away = next((c for c in cs if c.get("homeAway") == "away"), None)
        if not home or not away:
            continue
        st = ((comp.get("status") or {}).get("type") or {})
        hg, ag = home.get("score"), away.get("score")
        klaar = bool(st.get("completed"))
        naam = st.get("name") or ""
        out.append({
            "id": e.get("id"),
            "home": {"name": (home.get("team") or {}).get("displayName", "")},
            "away": {"name": (away.get("team") or {}).get("displayName", "")},
            "status": {
                # `scoreStr` in de vorm die Fotmob hem geeft, zodat `settling` niets hoeft te weten
                # van deze bron. Net als bij Fotmob is dit de EINDstand: §6d eist afrekenen op de
                # stand na 90 minuten, dus zoek bij een knock-outduel de doelpuntminuten op.
                "scoreStr": (f"{int(hg)}-{int(ag)}" if klaar and hg is not None and ag is not None
                             else None),
                "finished": klaar,
                "cancelled": naam in ("STATUS_CANCELED", "STATUS_POSTPONED", "STATUS_ABANDONED"),
                "espn_state": naam,
            },
        })
    return out


def fetch_fixtures(day: date, *, use_cache: bool = True, codes=COMPETITIES) -> dict:
    """Alle duels van één kalenderdag, in dezelfde vorm als `fotmob.fetch_fixtures`."""
    if isinstance(day, str):
        day = date.fromisoformat(day)
    pad = CACHE / f"{day.isoformat()}.json"
    if use_cache and pad.exists():
        try:
            return json.loads(pad.read_text())
        except Exception:
            pass
    leagues = []
    for code in codes:
        ms = _competitie(code, day)
        if ms:
            leagues.append({"name": code, "matches": ms})
        time.sleep(PAUZE)
    data = {"leagues": leagues, "bron": "espn_site_api", "opgehaald": datetime.now().isoformat()}
    # Alleen een dag die voorbij is wordt gecachet: een lopende dag verandert nog.
    if day < date.today():
        try:
            CACHE.mkdir(parents=True, exist_ok=True)
            pad.write_text(json.dumps(data, ensure_ascii=False))
        except Exception:
            pass
    return data


def _selftest() -> int:
    """Vier controles op de vorm, zonder netwerk."""
    fouten = []
    body = {"events": [{"id": "1", "competitions": [{
        "competitors": [{"homeAway": "home", "score": "2", "team": {"displayName": "Ajax"}},
                        {"homeAway": "away", "score": "1", "team": {"displayName": "PSV"}}],
        "status": {"type": {"completed": True, "name": "STATUS_FULL_TIME"}}}]}]}
    global _get
    echt = _get
    try:
        _get = lambda url: body          # noqa: E731
        ms = _competitie("ned.1", date(2026, 12, 18))
        if len(ms) != 1:
            fouten.append(f"1 duel verwacht, {len(ms)} gekregen")
        elif ms[0]["status"]["scoreStr"] != "2-1":
            fouten.append(f"scoreStr 2-1 verwacht, {ms[0]['status']['scoreStr']!r} gekregen")
        elif ms[0]["home"]["name"] != "Ajax" or ms[0]["away"]["name"] != "PSV":
            fouten.append("thuis/uit verwisseld")
        # een duel dat nog niet klaar is krijgt GEEN stand, ook niet als er een score staat
        body["events"][0]["competitions"][0]["status"]["type"] = {"completed": False, "name": "STATUS_IN_PROGRESS"}
        ms = _competitie("ned.1", date(2026, 12, 18))
        if ms[0]["status"]["scoreStr"] is not None or ms[0]["status"]["finished"]:
            fouten.append("een lopend duel kreeg een eindstand")
        # uitgesteld telt als `cancelled`, zodat settling hem niet afwikkelt
        body["events"][0]["competitions"][0]["status"]["type"] = {"completed": False, "name": "STATUS_POSTPONED"}
        ms = _competitie("ned.1", date(2026, 12, 18))
        if not ms[0]["status"]["cancelled"]:
            fouten.append("uitgesteld duel niet als cancelled gemerkt")
        # een respons zonder events is leeg en geen fout
        _get = lambda url: {"events": []}    # noqa: E731
        if _competitie("ned.1", date(2026, 12, 18)) != []:
            fouten.append("lege respons gaf geen lege lijst")
    finally:
        _get = echt
    for f in fouten:
        print("FOUT:", f)
    print("selftest:", "goed" if not fouten else f"{len(fouten)} fout(en)")
    return 1 if fouten else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("day", help="de daglijst van één dag afdrukken")
    d.add_argument("--date", required=True)
    d.add_argument("--no-cache", action="store_true")
    sub.add_parser("selftest")
    a = ap.parse_args()
    if a.cmd == "selftest":
        return _selftest()
    fx = fetch_fixtures(date.fromisoformat(a.date), use_cache=not a.no_cache)
    n = 0
    for lg in fx["leagues"]:
        for m in lg["matches"]:
            n += 1
            print(f"  {lg['name']:24} {m['home']['name']:28} {str(m['status']['scoreStr'] or '-'):7} "
                  f"{m['away']['name']:28} {m['status']['espn_state']}")
    print(f"{n} duel(s) over {len(fx['leagues'])} competitie(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
