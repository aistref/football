#!/usr/bin/env python3
"""Slotkoersen bij gepubliceerde picks: de koers vlak voor de aftrap, en wat die zegt over de bet.

Toegevoegd 3 dec 2026, op verzoek van de gebruiker ("voer het ophalen van de slotkoersen in in A,
B en C"). Achtergrond in `runs/databronnen-2026-12-03.html` en §9 van `_shared-rules.md`: een
slotkoers is de snelste uitkomstmaat die deze repo kan hebben. Vijftig bets met een slotkoers
zeggen ongeveer evenveel als vijfhonderd bets rendement, omdat de slotkoers van een scherpe boek
de beste beschikbare schatting van de werkelijke kans is, en die is er al bij de aftrap in plaats
van pas na veertig weken uitslagen.

    python3 scripts/closing.py capture              # Stage 0: alle picks zonder slotkoers
    python3 scripts/closing.py capture --dry-run    # laat zien wat het zou kosten, vraag niets op
    python3 scripts/closing.py capture --since 2026-08-08 --cap 9000   # terugwerkend (besluit!)
    python3 scripts/closing.py stats [--run A]      # CLV over de reeks, met t-waarde
    python3 scripts/closing.py selftest             # parser op alle bestaande selecties, geen netwerk

**Hoe het werkt.** The Odds API bewaart in elk betaald plan een momentopname per vijf minuten
(sinds juni 2020). Daarom hoeft er geen run rond de aftrap te draaien: Stage 0 haalt de dag erna
de momentopname op van één minuut vóór de aftrap. Per pick:

1. `historical/.../events?date=T` (1 credit, gedeeld per competitie en tijdstip) om het event-id
   te vinden. De koppeling gaat op **competitie + exact dezelfde aftraptijd**, en pas daarbinnen
   op naamgelijkenis. Dat maakt de kandidatenlijst één tot zes duels lang in plaats van een hele
   speeldag, en dus de koppeling veel veiliger dan een naamvergelijking alleen.
2. `historical/.../events/{id}/odds?date=T` met de markt van de pick (10 credits per markt per
   regio). Bij Asian Handicap en Over/Under komt de alternatieve-lijnenmarkt mee (+10), omdat
   Pinnacle sluit op één hoofdlijn en de pick vaak op een kwartlijn ernaast staat.

**Wat er wordt vastgelegd** (veld `closing` in `data/picks.jsonl`):

- `pinnacle`: de slotprijs van Pinnacle op **exact dezelfde lijn**, de margevrije kans (twee- of
  driewegs genormaliseerd) en de marge;
- `markt`: dezelfde margevrije kans als mediaan over alle boeken die beide kanten op die lijn
  noteren (terugval als Pinnacle ontbreekt);
- `beurs`: de backprijs bij Betfair Exchange of Matchbook, als die er is;
- `clv` = `odds × p_fair_pinnacle − 1`, en `clv_markt` idem op de marktmediaan. Positief betekent
  dat de bet tegen de slotkoers waarde had.

**Wat het niet is.** Geen kansbron. Een slotkoers komt ná de beslissing en mag nooit terug in
`my_prob`, een poort of een drempel (§2). Hij meet de selectie, hij stuurt haar niet.

**Twee voorbehouden die in elke lezing horen.**

- The Odds API haalt Pinnacle van de publieke website "which may incur a delay" (hun eigen
  bookmakerpagina). De `last_update` per boek wordt daarom meegeschreven; ligt die meer dan
  dertig minuten voor de aftrap, dan staat `pinnacle.oud = true` en telt die regel in `stats` niet
  mee voor de Pinnacle-CLV.
- Competities zonder sportkey (Eerste Divisie, Tsjechië, Kroatië, Hongarije, Roemenië, de meeste
  interlands) krijgen `status = "geen_sportkey"`. Dat is een gat in de meting, geen fout, en het
  staat er met opzet zodat het zichtbaar blijft.

Alleen de standaardbibliotheek.
"""

from __future__ import annotations

import argparse
import difflib
import json
import math
import re
import statistics
import sys
from datetime import date, datetime, timedelta, timezone

try:                        # als pakket: `from scripts import closing`
    from . import ledger, oddsapi, teamnames
except ImportError:         # als los script
    import ledger           # type: ignore[no-redef]
    import oddsapi          # type: ignore[no-redef]
    import teamnames        # type: ignore[no-redef]

# Vanaf welke run_date Stage 0 slotkoersen ophaalt zonder dat iemand erom vraagt. Alles van
# daarvoor is terugwerkend vastleggen, en dat kost credits: een besluit van de gebruiker, via
# `capture --since`. Zie de kop van dit bestand.
CAPTURE_FROM = date(2026, 12, 1)

# Standaardplafond per run in credits. Een normale dag kost 11–21 credits per pick plus 1 per
# competitie-tijdstip; 400 dekt een volle zaterdag ruim en laat de rest van het 20K-plan staan.
DEFAULT_CAP = 400

# Hoe lang na de aftrap de momentopname zeker bestaat.
READY_AFTER = timedelta(minutes=15)

# Een Pinnacle-prijs die langer dan dit vóór de aftrap voor het laatst is bijgewerkt, telt niet
# als slotkoers (zie het voorbehoud in de kop).
STALE_AFTER = timedelta(minutes=30)

REGIONS = "eu"
EXCHANGE_KEYS = ("betfair_ex_eu", "matchbook")

MARKET_KEYS = {
    "1X2": ["h2h"],
    "Double Chance": ["double_chance"],
    "Draw No Bet": ["draw_no_bet"],
    "BTTS": ["btts"],
    "Asian Handicap": ["spreads", "alternate_spreads"],
    "Over/Under": ["totals", "alternate_totals"],
}

# Run C-competities heten in het logboek "UEFA Nations League A (id 9806)" en dergelijke; die
# staan niet in `oddsapi.SPORT_KEYS`. Gevonden via /v4/sports?all=true op 3 dec 2026 (0 credits).
INTERLAND_KEYS = (
    ("nations league", "soccer_uefa_nations_league"),
    ("wk-kwalificatie europa", "soccer_fifa_world_cup_qualifiers_europe"),
    ("world cup qualifiers - europe", "soccer_fifa_world_cup_qualifiers_europe"),
    ("wk-kwalificatie zuid-amerika", "soccer_fifa_world_cup_qualifiers_south_america"),
    ("ek-kwalificatie", "soccer_uefa_euro_qualification"),
    ("euro qualification", "soccer_uefa_euro_qualification"),
    ("africa cup of nations", "soccer_africa_cup_of_nations"),
)


# ------------------------------------------------------------------ sportkey

def sport_key_for(competition: str) -> str | None:
    """Sportkey bij een competitienaam uit het logboek, of None als er echt geen is."""
    bare = re.sub(r"\s*\(id \d+\)\s*$", "", competition or "").strip()
    key = oddsapi.sport_key(bare) or oddsapi.sport_key(competition or "")
    if key:
        return key
    folded = oddsapi._fold_name(bare)
    if "kwalificatie" in folded and "afrika" in folded:   # Afrika Cup-kwalificatie: geen key
        return None
    for needle, k in INTERLAND_KEYS:
        if needle in folded:
            return k
    return None


# ------------------------------------------------------------------- parsing

_NUM = re.compile(r"(?<![\w.])([+-]?\d+(?:\.\d+)?)(?![\w.])")
_NOISE = re.compile(
    r"\b(asian handicap|draw no bet|double chance|beide ploegen scoren|dnb|ah|btts|handicap|"
    r"wint|thuiszege|uitzege|thuis|uit|of gelijkspel|of gelijk|or draw|gelijkspel|"
    r"1x2|1x|x2|12)\b", re.I)


def _sim(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, teamnames.norm(a), teamnames.norm(b)).ratio()


def _side_by_name(text: str, pick: dict, event: dict | None) -> str | None:
    """Welke ploeg noemt deze tekst? Vergelijkt met de logboeknamen én de API-namen."""
    rest = _NUM.sub(" ", _NOISE.sub(" ", text))
    rest = re.sub(r"[—–()@]", " ", rest).strip()
    if not teamnames.norm(rest):
        return None
    cand = {"home": [pick["home"]], "away": [pick["away"]]}
    if event:
        cand["home"].append(event["home_team"])
        cand["away"].append(event["away_team"])
    score = {s: max(_sim(rest, n) for n in names) for s, names in cand.items()}
    # ook als de naam als geheel in de tekst staat ("1 (1. FC Heidenheim wint)")
    for s, names in cand.items():
        for n in names:
            if teamnames.norm(n) and teamnames.norm(n) in teamnames.norm(rest):
                score[s] = max(score[s], 0.99)
    if abs(score["home"] - score["away"]) < 0.08 or max(score.values()) < 0.45:
        return None
    return max(score, key=score.get)


def parse_selection(pick: dict, event: dict | None = None) -> dict | None:
    """Zet `market` + `selection` om in {"kind", "side", "point"} — of None als het niet lukt.

    kind: h2h | dc | dnb | btts | spreads | totals
    side: home | draw | away | yes | no | over | under | home_draw | away_draw | home_away
    point: de lijn (alleen spreads/totals), vanuit de gekozen kant gezien
    """
    m, s = pick["market"], pick["selection"].strip()
    low = s.lower()
    if m == "Over/Under":
        mm = re.match(r"\s*(over|under)\s*([+-]?\d+(?:\.\d+)?)", low)
        return {"kind": "totals", "side": mm.group(1), "point": float(mm.group(2))} if mm else None
    if m == "BTTS":
        if re.search(r"\b(ja|yes)\b", low):
            return {"kind": "btts", "side": "yes", "point": None}
        if re.search(r"\b(nee|no)\b", low):
            return {"kind": "btts", "side": "no", "point": None}
        return None
    if m == "1X2":
        body = re.sub(r"^1x2\s*[—–-]\s*", "", low)
        if re.match(r"^\s*x\b", body) or "gelijkspel" in body:
            return {"kind": "h2h", "side": "draw", "point": None}
        if re.match(r"^\s*1\b", body) or "thuiszege" in body:
            return {"kind": "h2h", "side": "home", "point": None}
        if re.match(r"^\s*2\b", body) or "uitzege" in body:
            return {"kind": "h2h", "side": "away", "point": None}
        side = _side_by_name(s, pick, event)
        return {"kind": "h2h", "side": side, "point": None} if side else None
    if m == "Double Chance":
        code = re.search(r"\b(1x|x2|12)\b", low)
        if code:
            return {"kind": "dc", "side": {"1x": "home_draw", "x2": "away_draw",
                                           "12": "home_away"}[code.group(1)], "point": None}
        if "gelijk" in low or "draw" in low:
            side = _side_by_name(s, pick, event)
            return {"kind": "dc", "side": f"{side}_draw", "point": None} if side else None
        return None
    if m == "Draw No Bet":
        side = _side_by_name(s, pick, event)
        return {"kind": "dnb", "side": side, "point": None} if side else None
    if m == "Asian Handicap":
        nums = _NUM.findall(s)
        if not nums:
            return None
        # Een lijn heeft een teken of een decimaal; een kaal getal is vaak deel van een clubnaam
        # ("Hannover 96 -0.25" las eerst als lijn 96).
        signed = [n for n in nums if n[0] in "+-" or "." in n]
        point = float(signed[0] if signed else nums[-1])
        if re.search(r"\buit\b", low):
            side = "away"
        elif re.search(r"\bthuis\b", low):
            side = "home"
        else:
            side = _side_by_name(s, pick, event)
        return {"kind": "spreads", "side": side, "point": point} if side else None
    return None


# ------------------------------------------------------------- prijzen lezen

def _outcomes(book: dict, keys: tuple[str, ...]) -> list[dict]:
    return [o for mk in book.get("markets", []) if mk["key"] in keys for o in mk["outcomes"]]


def _group(event: dict, book: dict, sel: dict) -> tuple[float | None, list[float]]:
    """(prijs van onze kant, alle prijzen van de groep) bij één boek, op exact onze lijn."""
    home, away = event["home_team"], event["away_team"]
    kind, side, point = sel["kind"], sel["side"], sel["point"]

    def eq(a, b):
        return a is not None and b is not None and abs(float(a) - float(b)) < 1e-6

    if kind == "h2h":
        o = _outcomes(book, ("h2h",))
        names = {"home": home, "away": away, "draw": "Draw"}
        by = {x["name"]: x["price"] for x in o}
        group = [by.get(home), by.get("Draw"), by.get(away)]
        return by.get(names[side]), group
    if kind == "dc":
        o = {x["name"]: x["price"] for x in _outcomes(book, ("double_chance",))}
        names = {"home_draw": f"{home} or Draw", "away_draw": f"{away} or Draw",
                 "home_away": f"{home} or {away}"}
        return o.get(names[side]), [o.get(n) for n in names.values()]
    if kind == "dnb":
        o = {x["name"]: x["price"] for x in _outcomes(book, ("draw_no_bet",))}
        return o.get(home if side == "home" else away), [o.get(home), o.get(away)]
    if kind == "btts":
        o = {x["name"]: x["price"] for x in _outcomes(book, ("btts",))}
        return o.get("Yes" if side == "yes" else "No"), [o.get("Yes"), o.get("No")]
    if kind == "totals":
        o = _outcomes(book, ("totals", "alternate_totals"))
        ov = next((x["price"] for x in o if x["name"] == "Over" and eq(x.get("point"), point)), None)
        un = next((x["price"] for x in o if x["name"] == "Under" and eq(x.get("point"), point)), None)
        return (ov if side == "over" else un), [ov, un]
    if kind == "spreads":
        o = _outcomes(book, ("spreads", "alternate_spreads"))
        ours = home if side == "home" else away
        theirs = away if side == "home" else home
        mine = next((x["price"] for x in o if x["name"] == ours and eq(x.get("point"), point)), None)
        other = next((x["price"] for x in o if x["name"] == theirs and eq(x.get("point"), -point)), None)
        return mine, [mine, other]
    return None, []


def fair_prob(price: float | None, group: list[float | None], kind: str) -> tuple[float, float] | None:
    """Margevrije kans van onze kant + marge, proportioneel genormaliseerd.

    Dubbele kans telt drie overlappende uitkomsten die samen 2 horen te zijn, de rest telt op tot 1.
    """
    if not price or any(not g for g in group) or len(group) < 2:
        return None
    total = sum(1 / g for g in group)
    target = 2.0 if kind == "dc" else 1.0
    return (1 / price) * target / total, total / target - 1


def read_close(event: dict, sel: dict, kickoff: datetime) -> dict:
    """Pinnacle, marktmediaan en beurs op onze lijn uit één historische event-respons."""
    out: dict = {}
    fairs = []
    for book in event.get("bookmakers", []):
        price, group = _group(event, book, sel)
        fp = fair_prob(price, group, sel["kind"])
        if book["key"] == "pinnacle" and price:
            upd = book.get("last_update")
            oud = False
            if upd:
                try:
                    oud = kickoff - ledger.parse_dt(upd) > STALE_AFTER
                except ValueError:
                    pass
            out["pinnacle"] = {"price": price, "fair_prob": round(fp[0], 4) if fp else None,
                               "marge": round(fp[1], 4) if fp else None,
                               "last_update": upd, "oud": oud}
        if book["key"] in EXCHANGE_KEYS and price and "beurs" not in out:
            out["beurs"] = {"boek": book["key"], "price": price}
        if fp and book["key"] not in EXCHANGE_KEYS:
            fairs.append(fp[0])
    if fairs:
        out["markt"] = {"fair_prob": round(statistics.median(fairs), 4), "boeken": len(fairs)}
    return out


# --------------------------------------------------------------------- ophalen

class Fetcher:
    """Historische aanroepen met een creditplafond en een cache op (sportkey, tijdstip)."""

    def __init__(self, cap: int, reserve: int = 0):
        self.guard = oddsapi.CreditGuard(cap=cap)
        self.reserve = reserve
        self.low = False                 # stand onder de reserve: na deze pick stoppen
        self._events: dict[tuple[str, str], list] = {}

    def _call(self, url: str, cost: int, what: str):
        self.guard.require(cost, what)
        status, headers, body = oddsapi._get(url)
        if status != 200:
            raise oddsapi.OddsApiError(f"HTTP {status} op {what}: {body[:160].decode(errors='replace')}")
        oddsapi._check_quota(headers)
        rem = headers.get("x-requests-remaining")
        resp = oddsapi.OddsResponse(json.loads(body), int(float(rem)) if rem else None, None,
                                    cost=int(headers.get("x-requests-last", 0) or 0))
        self.guard.record(resp, what)
        if resp.requests_remaining is not None and resp.requests_remaining < self.reserve:
            self.low = True
        return resp.data

    def events(self, sk: str, ts: str) -> list:
        if (sk, ts) not in self._events:
            key = oddsapi._api_key()
            data = self._call(f"{oddsapi.BASE}/historical/sports/{sk}/events?apiKey={key}&date={ts}",
                              1, f"events {sk}")
            self._events[(sk, ts)] = data.get("data") or []
        return self._events[(sk, ts)]

    def odds(self, sk: str, event_id: str, ts: str, markets: list[str]) -> dict:
        key = oddsapi._api_key()
        data = self._call(
            f"{oddsapi.BASE}/historical/sports/{sk}/events/{event_id}/odds?apiKey={key}&date={ts}"
            f"&regions={REGIONS}&markets={','.join(markets)}&oddsFormat=decimal",
            10 * len(markets), f"odds {event_id}")
        return {"snapshot": data.get("timestamp"), "event": data.get("data") or {}}


def match_event(pick: dict, events: list, kickoff: datetime) -> dict | None:
    """Het event bij deze pick: zelfde aftraptijd (±10 min), en daarbinnen de beste naamkoppeling."""
    near = []
    for e in events:
        try:
            ct = ledger.parse_dt(e["commence_time"])
        except (KeyError, ValueError):
            continue
        if abs(ct - kickoff) <= timedelta(minutes=10):
            near.append(e)
    # Sorteren op alleen de score: bij een gelijke stand vergeleek `sorted` anders de event-dicts
    # zelf (TypeError) — 7 van de 623 picks bij de terugwerkende run van 6 dec 2026.
    scored = sorted((((_sim(pick["home"], e["home_team"]) + _sim(pick["away"], e["away_team"])) / 2, e)
                     for e in near), key=lambda t: t[0], reverse=True)
    if not scored:
        return None
    best, ev = scored[0]
    second = scored[1][0] if len(scored) > 1 else 0.0
    if best >= 0.62 and best - second >= 0.05:
        return ev
    if len(near) == 1 and best >= 0.45:     # één duel op dat tijdstip in die competitie
        return ev
    return None


def capture_one(pick: dict, fetch: Fetcher) -> dict:
    now = datetime.now(timezone.utc)
    rec: dict = {"captured_at": now.isoformat(timespec="seconds"), "bron": "The Odds API historical"}
    kickoff = ledger.parse_dt(pick["kickoff"])
    sk = sport_key_for(pick["competition"])
    if not sk:
        return {**rec, "status": "geen_sportkey"}
    ts = (kickoff - timedelta(minutes=1)).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rec.update({"sportkey": sk, "gevraagd_tijdstip": ts})
    ev = match_event(pick, fetch.events(sk, ts), kickoff)
    if not ev:
        return {**rec, "status": "geen_event"}
    sel = parse_selection(pick, ev)
    if not sel:
        return {**rec, "status": "onleesbare_selectie", "event_id": ev["id"]}
    got = fetch.odds(sk, ev["id"], ts, MARKET_KEYS[pick["market"]])
    rec.update({"event_id": ev["id"], "snapshot": got["snapshot"],
                "lijn": {k: v for k, v in sel.items() if v is not None}})
    close = read_close(got["event"], sel, kickoff)
    rec.update(close)
    p = close.get("pinnacle") or {}
    if p.get("fair_prob"):
        rec["clv"] = round(pick["odds"] * p["fair_prob"] - 1, 4)
    if close.get("markt"):
        rec["clv_markt"] = round(pick["odds"] * close["markt"]["fair_prob"] - 1, 4)
    if "clv" in rec:
        rec["status"] = "ok"
    elif "clv_markt" in rec:
        rec["status"] = "geen_pinnacle_op_deze_lijn"
    else:
        rec["status"] = "geen_lijn"
    return rec


def due(pick: dict, since: date, now: datetime) -> bool:
    if pick.get("closing"):
        return False
    if pick.get("result") == "void" and "teruggetrokken" in (pick.get("notes") or "").lower():
        return False
    try:
        if date.fromisoformat(pick["run_date"]) < since:
            return False
        return ledger.parse_dt(pick["kickoff"]) + READY_AFTER <= now
    except (KeyError, ValueError):
        return False


# ------------------------------------------------------------ schaduwrijen (meetstand)
#
# Sinds 6 dec 2026 (meetstand, §3 Stage 0 en "Meetstand" in _shared-rules.md) krijgen ook
# schaduwrijen een slotkoers, maar alleen de rijen die de run met `meten: true` heeft gemarkeerd
# (de sterkste selecties van de dag, met een plafond per dag). Zo'n rij draagt dezelfde velden als
# een pick: `home`, `away`, `kickoff`, `competition`, `market_base` (een van de zes markten uit
# het pickschema), `selection` en `odds`.

SHADOW_FIELDS = ("home", "away", "kickoff", "competition", "market_base", "selection", "odds")


def as_pick(row: dict) -> dict | None:
    """Een gemarkeerde schaduwrij als pick-achtige dict, of None als er een veld ontbreekt."""
    if not row.get("meten") or any(row.get(f) in (None, "") for f in SHADOW_FIELDS):
        return None
    if row["market_base"] not in MARKET_KEYS:
        return None
    return {"id": row["id"], "run": row.get("run"), "run_date": row.get("date"),
            "competition": row["competition"], "home": row["home"], "away": row["away"],
            "kickoff": row["kickoff"], "market": row["market_base"],
            "selection": row["selection"], "odds": row["odds"], "closing": row.get("closing"),
            "methode": row.get("methode", "onbekend")}


DEFAULT_RESERVE = 2500
"""Onder deze stand haalt `capture` geen slotkoersen meer op, zodat de runs zelf altijd hun
koersen kunnen inkopen. Besluit van de gebruiker, 6 dec 2026: "zodat ik het haal binnen de
credits". Bij een maandbudget van 20.000 blijft er zo altijd ruim een maand inkoop over."""


def _shadow_module():
    try:
        from . import shadow as mod          # als pakket
    except ImportError:
        import shadow as mod                 # type: ignore[no-redef]  # als los script
    return mod


def remaining_credits() -> int | None:
    """De stand zonder credits uit te geven (/v4/sports kost 0)."""
    status, headers, _ = oddsapi._get(f"{oddsapi.BASE}/sports/?apiKey={oddsapi._api_key()}")
    rem = headers.get("x-requests-remaining")
    return int(float(rem)) if status == 200 and rem else None


def cmd_capture(args) -> int:
    now = datetime.now(timezone.utc)
    since = date.fromisoformat(args.since) if args.since else CAPTURE_FROM
    if args.shadow:
        shadow_mod = _shadow_module()
        rows = shadow_mod.load()
        pairs = [(r, as_pick(r)) for r in rows]
        todo_pairs = [(r, p) for r, p in pairs if p and due(p, since, now)]
        if args.run:
            todo_pairs = [(r, p) for r, p in todo_pairs if r.get("run") == args.run]
        todo = [p for _, p in todo_pairs]

        def save():
            for r, p in todo_pairs:
                if p.get("closing"):
                    r["closing"] = p["closing"]
            shadow_mod.save(rows)
        soort = "gemarkeerde schaduwrij(en)"
    else:
        picks = ledger.load_picks()
        todo = [p for p in picks if due(p, since, now)]
        if args.run:
            todo = [p for p in todo if p.get("run") == args.run]

        def save():
            ledger.save_picks(picks)
        soort = "pick(s)"
    est = sum(1 + 10 * len(MARKET_KEYS[p["market"]]) for p in todo)
    print(f"{len(todo)} {soort} zonder slotkoers sinds {since}; geschat ≤ {est} credits "
          f"(plafond {args.cap}, reserve {args.reserve}).")
    if args.dry_run or not todo:
        return 0
    rem = remaining_credits()
    if rem is not None and rem < args.reserve:
        print(f"  niet gestart: stand {rem} ligt onder de reserve van {args.reserve} credits.")
        return 0
    fetch = Fetcher(cap=args.cap, reserve=args.reserve)
    done = 0
    # Tussentijds wegschrijven, en altijd bij het afsluiten. Aanleiding 6 dec 2026: de eerste
    # terugwerkende run schreef pas aan het eind weg, werd na ~15 picks gestopt en verloor zo
    # 243 credits aan opgehaalde maar niet bewaarde slotkoersen. Eén time-out op ~1.250
    # aanroepen had hetzelfde gedaan, want alleen HTTP-fouten werden opgevangen.
    try:
        for pick in todo:
            try:
                pick["closing"] = capture_one(pick, fetch)
            except (oddsapi.BudgetExhausted, oddsapi.QuotaWarning) as exc:
                print(f"  gestopt: {exc}")
                break
            except Exception as exc:          # netwerk, time-out, onverwachte respons
                pick["closing"] = {"captured_at": now.isoformat(timespec="seconds"),
                                   "status": "fout", "fout": f"{type(exc).__name__}: {str(exc)[:180]}"}
            done += 1
            c = pick["closing"]
            clv = f"  CLV {c['clv']:+.1%}" if "clv" in c else (
                f"  CLV markt {c['clv_markt']:+.1%}" if "clv_markt" in c else "")
            print(f"  {pick['id'][:70]:70} {c['status']}{clv}", flush=True)
            if done % 20 == 0:
                save()
            if fetch.low:
                print(f"  gestopt: stand onder de reserve van {args.reserve} credits.")
                break
    finally:
        save()
        print(f"{done} vastgelegd. {fetch.guard.report()}", flush=True)
    return 0


# ---------------------------------------------------------------------- meten

def _summary(vals: list[float]) -> str:
    n = len(vals)
    if n == 0:
        return "n=   0"
    mean = sum(vals) / n
    if n > 1:
        sd = statistics.stdev(vals)
        t = mean / (sd / math.sqrt(n)) if sd > 0 else float("nan")
        tt = f"t={t:+.2f}"
    else:
        tt = "t=  —"
    pos = sum(1 for v in vals if v > 0) / n
    rem = "  (onder ~30: niet lezen)" if n < 30 else ""
    return f"n={n:4d}  gem. CLV {mean:+6.1%}  {tt}  slotkoers verslagen {pos:5.1%}{rem}"


def cmd_stats(args) -> int:
    if args.shadow:
        shadow_mod = _shadow_module()
        picks = [p for p in (as_pick(r) for r in shadow_mod.load()) if p and p.get("closing")]
    else:
        picks = [p for p in ledger.load_picks() if p.get("closing")]
    if args.run:
        picks = [p for p in picks if p.get("run") == args.run]
    status = {}
    for p in picks:
        status[p["closing"].get("status")] = status.get(p["closing"].get("status"), 0) + 1
    print(f"SLOTKOERSEN — {len(picks)} {'gemarkeerde schaduwrij(en)' if args.shadow else 'pick(s)'} "
          f"met een `closing`-blok")
    print("  status: " + ", ".join(f"{k} {v}" for k, v in sorted(status.items(), key=lambda t: -t[1])))
    pin = [p for p in picks if "clv" in p["closing"] and not (p["closing"].get("pinnacle") or {}).get("oud")]
    mkt = [p for p in picks if "clv_markt" in p["closing"]]
    print("\nCLV = koers × margevrije slotkans − 1. Positief: de bet had waarde tegen de slotkoers.")
    print(f"  tegen Pinnacle        {_summary([p['closing']['clv'] for p in pin])}")
    print(f"  tegen marktmediaan    {_summary([p['closing']['clv_markt'] for p in mkt])}")
    if pin:
        print("\n  per markt (Pinnacle)")
        for m in sorted({p["market"] for p in pin}):
            print(f"    {m:16} {_summary([p['closing']['clv'] for p in pin if p['market'] == m])}")
        if not args.shadow:
            print("  per strategie (Pinnacle) — sinds 16 dec 2026: prijsjacht apart van het oude model")
            for st in sorted({p.get("strategie", "model") for p in pin}):
                print(f"    {st:16} {_summary([p['closing']['clv'] for p in pin if p.get('strategie', 'model') == st])}")
        if args.shadow:
            print("  per methode (Pinnacle) — prijsjacht en schoten-xG apart lezen")
            for me in sorted({p.get("methode", "onbekend") for p in pin}):
                print(f"    {me:16} {_summary([p['closing']['clv'] for p in pin if p.get('methode') == me])}")
        print("  per run (Pinnacle)")
        for r in sorted({p["run"] for p in pin}):
            print(f"    Run {r:12} {_summary([p['closing']['clv'] for p in pin if p['run'] == r])}")
    print("\nLees niets onder ~30 gevallen (§6d). Een CLV-reeks convergeert veel sneller dan rendement,")
    print("maar is geen kansbron: hij mag nooit terug in my_prob, een poort of een drempel (§2).")
    return 0


# ------------------------------------------------------------------ selftest

def cmd_selftest(args) -> int:
    """Parser op alle bestaande selecties, plus drie rekencontroles. Geen netwerk."""
    picks = ledger.load_picks()
    bad = [p for p in picks if parse_selection(p) is None]
    for p in bad:
        print(f"  niet gelezen: {p['market']:15} {p['selection']!r}  ({p['home']} - {p['away']})")
    ok = len(picks) - len(bad)
    print(f"parser: {ok} van {len(picks)} selecties gelezen")
    fails = 0
    # 1. tweeweg: 1.98 / 1.90 -> 0.4897 fair voor de 1.98-kant
    fp = fair_prob(1.98, [1.98, 1.90], "spreads")
    fails += not (fp and abs(fp[0] - 0.4897) < 1e-3)
    # 2. dubbele kans telt op tot 2
    g = [1.25, 1.82, 1.40]
    fails += not abs(sum(fair_prob(x, g, "dc")[0] for x in g) - 2.0) < 1e-9
    # 3. sportkey voor Run C en een naam met id-suffix
    fails += sport_key_for("UEFA Nations League A (id 9806)") != "soccer_uefa_nations_league"
    fails += sport_key_for("English League One (ENG)") != "soccer_england_league1"
    fails += sport_key_for("CAF Afrika Cup-kwalificatie (id 10608)") is not None
    # 4. een clubnaam met een getal is geen lijn
    han = {"market": "Asian Handicap", "selection": "Hannover 96 -0.25",
           "home": "Hannover 96", "away": "Kaiserslautern"}
    fails += parse_selection(han) != {"kind": "spreads", "side": "home", "point": -0.25}
    print(f"rekencontroles: {6 - fails} van 6 goed")
    return 1 if (fails or len(bad) > len(picks) * 0.02) else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("capture", help="slotkoersen ophalen voor picks waarvan de aftrap voorbij is")
    c.add_argument("--since", help=f"run_date vanaf (standaard {CAPTURE_FROM})")
    c.add_argument("--cap", type=int, default=DEFAULT_CAP, help="creditplafond voor deze aanroep")
    c.add_argument("--run", choices=("A", "B", "C"))
    c.add_argument("--dry-run", action="store_true", help="alleen tellen en de kosten schatten")
    c.add_argument("--shadow", action="store_true",
                   help="schaduwrijen met `meten: true` in plaats van picks (meetstand)")
    c.add_argument("--reserve", type=int, default=DEFAULT_RESERVE,
                   help=f"stop onder deze creditstand (standaard {DEFAULT_RESERVE})")
    s = sub.add_parser("stats", help="CLV over de reeks")
    s.add_argument("--run", choices=("A", "B", "C"))
    s.add_argument("--shadow", action="store_true", help="de gemarkeerde schaduwrijen")
    sub.add_parser("selftest", help="parser en rekencontroles, zonder netwerk")
    args = parser.parse_args()

    def _stop(signum, frame):            # SIGTERM wordt een gewone onderbreking, zodat
        raise KeyboardInterrupt          # `finally` in cmd_capture nog wegschrijft
    import signal
    signal.signal(signal.SIGTERM, _stop)
    return {"capture": cmd_capture, "stats": cmd_stats, "selftest": cmd_selftest}[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
