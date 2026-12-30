"""Het vereenvoudigde dagrapport van Run A, B en C, vanaf 1 januari 2027.

Besluit van de gebruiker, 30 dec 2026: hetzelfde rustige rapport als het overzicht
`runs/2026-12-30-overzicht-a-tm-c.html`, met een vaste volgorde en weinig tekst. Zie
`prompts/_shared-rules.md` §6h. `report.py` schakelt vanaf `BINDS_FROM` vanzelf naar dit bestand,
dus het commando in de runs verandert niet. Oudere dagen blijven op de oude opmaak.

Volgorde: inleiding en kerncijfers, bets op analyse, bets op prijs, topselecties uit beide,
net niet (alleen analyse), actielijst, belangrijkste bevindingen, dekking, eerlijke stand.

Alle cijfers komen uit `data/`. De run schrijft alleen tekst, in `runs/<datum>-run-<x>.prose.json`:

    {
      "inleiding":   "korte samenvatting van het hele rapport",
      "analyse":     {"<id>": "voorbeschouwing met ## kopjes"},
      "prijs":       {"<id>": "één of twee zinnen over de wedstrijd"},
      "netniet":     "één of twee zinnen",
      "todo":        [{"title": "...", "owner": "jij|besluit|ik", "action": "...", "detail": "..."}],
      "bevindingen": [{"titel": "...", "tekst": "..."}],
      "dekking":     "wat er niet kon en waarom",
      "stand":       "hoe gisteren afliep",
      "artifact":    "https://claude.ai/artifact/..."
    }

Gebruik:

    python3 scripts/report.py --run a --date 2027-01-01 --markdown
    python3 scripts/dagrapport.py selftest
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meta  # noqa: E402

BINDS_FROM = date(2027, 1, 1)
EENHEID_EUR = 1          # besluit van de gebruiker, 30 dec 2026; bets uit 2026 worden hiernaar omgerekend
ANALYSE_GELD_VANAF = "2027-01-01"
MAX_NETNIET = 5
SHADOW = Path(__file__).resolve().parent.parent / "data" / "shadow.jsonl"

RUN_NAAM = {"a": "grote competities", "b": "kleinere competities", "c": "landenteams"}
STATUS = {"GEANALYSEERD": "doorgerekend", "BUITEN DATADEKKING": "geen bruikbare cijfers",
          "AFGEKAPT": "niet aan toegekomen", "BUITEN DE RUNLIJST": "staat niet op de lijst",
          "GEEN WEDSTRIJD": "geen wedstrijd"}
POORT = {"tweede_methode": "tweede berekening is het er niet mee eens",
         "robuustheid": "valt weg bij een kleine aanpassing van de cijfers",
         "context": "blessures of andere omstandigheden", "odds": "odd te laag of te hoog",
         "data": "te weinig gegevens", "underdog": "te grote underdog",
         "doelpunten_onder": "te weinig voordeel voor een bet op weinig doelpunten",
         "edge": "te weinig voordeel", "lijstlengte": "goed genoeg, maar buiten de top"}
OWNERS = {"jij": "Doen", "besluit": "Jouw keuze", "ik": "Doet de run zelf"}


# ------------------------------------------------------------------ hulpjes

def _r():
    import report           # pas hier, want report.py importeert dit bestand
    return report


def esc(x) -> str:
    return _r().esc(x)


def num(x, d: int = 2, teken: bool = False) -> str:
    if x is None:
        return "–"
    return (f"{x:+.{d}f}" if teken else f"{x:.{d}f}").replace(".", ",").replace("-", "−")


def pct(x, d: int = 0, teken: bool = False) -> str:
    return "–" if x is None else num(x * 100, d, teken) + "%"


def komma(tekst: str) -> str:
    """Decimale punt naar komma, maar laat punten in clubnamen staan."""
    return re.sub(r"(?<=\d)\.(?=\d)", ",", str(tekst or ""))


def soort(item: dict) -> str:
    basis = item.get("market_base") or str(item.get("market", "")).split(" — ")[0]
    return {"Asian Handicap": "handicap", "Over/Under": "aantal doelpunten", "1X2": "uitslag",
            "Draw No Bet": "geld terug bij gelijk", "Double Chance": "dubbele kans",
            "BTTS": "beide ploegen scoren"}.get(basis, basis)


def is_prijs(p: dict) -> bool:
    return p.get("strategie") == "prijsjacht"


def is_analyse(p: dict) -> bool:
    """Een bet uit picks.jsonl die op analyse is gekozen, vanaf de dag dat daar geld op staat."""
    return not is_prijs(p) and not op_papier(p) and str(p.get("run_date")) >= ANALYSE_GELD_VANAF


def op_papier(p: dict) -> bool:
    """Een meetrij uit shadow.jsonl; een echte bet komt uit picks.jsonl en heeft geen failed_gate."""
    return bool(p.get("failed_gate"))


def comp(x: str) -> str:
    return re.sub(r"\s*\([A-Z]{2,4}\)$", "", x or "")


def score(item: dict) -> float:
    return _r().selection_score(item)


def tekst(prose: dict, *namen) -> str:
    """Eerste gevulde veld. De oude veldnamen blijven werken als een run ze nog gebruikt."""
    for n in namen:
        v = prose.get(n)
        if isinstance(v, dict):
            v = v.get("_intro")
        if v:
            return str(v)
    return ""


def blok(t: str) -> str:
    return _r().prose_blocks(t, kop="h4")


def tabel(koppen: list, rijen: list[list]) -> str:
    """Koppen met een sterretje worden rechts uitgelijnd."""
    n = [k.endswith("*") for k in koppen]
    kop = "".join(f'<th{" class=n" if r else ""}>{esc(k.rstrip("*"))}</th>' for k, r in zip(koppen, n))
    body = "".join("<tr>" + "".join(f'<td data-l="{esc(k.rstrip("*"))}"{" class=n" if r else ""}>{v}</td>'
                                    for v, k, r in zip(rij, koppen, n)) + "</tr>" for rij in rijen)
    return f'<div class="scroll"><table class="stack"><thead><tr>{kop}</tr></thead><tbody>{body}</tbody></table></div>'


# ------------------------------------------------------------------ selectie

def verdeel(run_id: str, day: date, picks: list[dict], shadow: list[dict]) -> tuple[list, list]:
    """(analysebets, prijsbets) van deze run op deze dag, beide met de sterkste eerst.

    Analyse: gepubliceerde modelpicks plus de gemarkeerde meetrijen. Prijs: `strategie = prijsjacht`.
    """
    prijs = sorted((p for p in picks if is_prijs(p)), key=lambda p: -(p.get("ev") or 0))
    analyse = [p for p in picks if not is_prijs(p)]
    analyse += [r for r in shadow if r.get("date") == day.isoformat() and r.get("meten")
                and str(r.get("run", "")).lower() == run_id and r.get("failed_gate") == "meetstand"
                and r.get("methode", "schoten_xg") == "schoten_xg" and r.get("result") != "void"]
    return sorted(analyse, key=score, reverse=True), prijs


def wedstrijden(state: dict) -> list[dict]:
    uit = []
    for naam, c in (_r().normalise_competitions(state) or {}).items():
        for m in (c.get("matches") or []) if isinstance(c, dict) else []:
            uit.append({"competition": naam, **m})
    return uit


def netniet(state: dict, analyse: list[dict]) -> list[dict]:
    """De sterkste afgevallen selectie per wedstrijd, alleen van het analysespoor."""
    weg = {a.get("match") or f"{a.get('home')} – {a.get('away')}" for a in analyse}
    meetlat = (state.get("meetstand") or {}).get("lat_pp")
    uit = []
    for m in wedstrijden(state):
        naam = m.get("match") or f"{m.get('home')} – {m.get('away')}"
        if naam in weg:
            continue
        lat = meetlat or (16.0 if m.get("tier") == "LIGHT" else 8.0)
        nm = m.get("near_miss")
        if isinstance(nm, dict) and nm.get("odds"):
            e = nm.get("edge_pp", nm.get("edge_xg"))
            sel, odd, gate = nm.get("selection") or nm.get("market"), nm["odds"], nm.get("failed_gate")
        else:
            k = [c for c in m.get("all_candidates") or []
                 if (c.get("edge_pp") or 0) > 0 and 1.3 <= (c.get("odds") or 0) <= 6]
            if not k:
                continue
            b = max(k, key=lambda c: c.get("score") or 0)
            e, sel, odd = b["edge_pp"], b.get("selection"), b["odds"]
            gate = "lijstlengte" if e >= lat else "edge"
        if e is None or e <= 0:
            continue
        reden = POORT.get(gate, "afgekeurd bij de controles")
        if gate == "edge" and e >= lat:
            reden = "afgekeurd bij de controles"
        elif gate == "edge":
            reden += f" ({num(e, 1)} punten, nodig is {num(lat, 0)})"
        uit.append({"match": naam, "sel": str(sel).split(" — ")[-1], "odds": odd, "edge": e, "reden": reden})
    return sorted(uit, key=lambda r: -r["edge"])[:MAX_NETNIET]


# ------------------------------------------------------------------ stukken van de pagina

def kaart_kop(p: dict) -> str:
    naam = p.get("match") or f"{p.get('home')} – {p.get('away')}"
    return (f'<p class="meta">{esc(comp(p.get("competition")))} · {esc(_r().kickoff_time(p))} uur</p>'
            f'<h3>{esc(naam)}</h3>'
            f'<p class="keuze"><b>{esc(komma(p.get("selection")))}</b> <span>({esc(soort(p))})</span> '
            f'<b class="odd">odd {num(p.get("odds"))}</b>{" <span>op papier</span>" if op_papier(p) else ""}</p>')


def bron_van(p: dict, match: dict | None) -> str:
    for c in (match or {}).get("all_candidates") or []:
        if c.get("selection") == p.get("selection") and abs((c.get("odds") or 0) - (p.get("odds") or 0)) < 0.01:
            m = re.search(r"beste prijs ([^,:]+)", c.get("odds_source") or "")
            return m.group(1).strip() if m else ""
    m = re.search(r"\(([^)]+)\)", p.get("odds_source") or "")
    return m.group(1) if m else ""


def analyse_cijfers(p: dict, match: dict | None) -> str:
    rijen = []
    lam = (match or {}).get("lambdas") or {}
    paar = lam.get("xg") or lam.get("schoten_xg")
    if paar:
        hoe = "op basis van xG" if lam.get("xg") else "op basis van schoten op doel"
        rijen.append(("Verwachte doelpunten", f"{num(paar[0], 1)} om {num(paar[1], 1)}, {hoe}"))
    rijen.append(("Onze kans", f"{pct(p.get('my_prob'))}. De odd rekent op {pct(1 / p['odds'])}."))
    if p.get("edge_split") is not None:
        e = p["edge_split"]
        oordeel = "is het ermee eens" if e >= 3 else "ziet geen duidelijk voordeel" if e > -3 else "is het er niet mee eens"
        rijen.append(("Tweede berekening", f"op doelpunten thuis en uit: {oordeel}"))
    ctx = (match or {}).get("context") or {}
    if any(isinstance(ctx.get(s), dict) and ctx.get(s) for s in ("home", "away")):
        rijen.append(("Blessures en vorm", "zie hieronder"))
    else:
        rijen.append(("Blessures en vorm", "niet beschikbaar uit de databron"))
    b = bron_van(p, match)
    if b:
        rijen.append(("Beste odd bij", esc(b)))
    dl = "".join(f"<div><dt>{esc(a)}</dt><dd>{c}</dd></div>" for a, c in rijen)
    extra = ""
    if match and (ctx or match.get("voorbeschouwing") or match.get("marktvorm")):
        data = _r().bet_data(match, p)
        extra = f"<details><summary>Meer cijfers over deze wedstrijd</summary>{data}</details>" if data else ""
    return f'<dl class="feit">{dl}</dl>{extra}'


def sectie_analyse(analyse, prose, state) -> str:
    if not analyse:
        return "<p>Vandaag kwam geen enkele wedstrijd met genoeg voordeel uit de analyse.</p>"
    verhaal = prose.get("analyse") or prose.get("bets") or {}
    uit = []
    if any(map(op_papier, analyse)):
        uit.append('<p class="let">' + ('Deze bets staan' if all(map(op_papier, analyse)) else 'De bets met het label “op papier” staan') + ' <b>op papier</b>. We houden ze bij om te zien of de analyse werkt. '
                   'Er staat geen geld op.</p>')
    if not all(map(op_papier, analyse)):
        uit.append(f'<p>Inzet: <b>€{EENHEID_EUR} per bet</b>. De genoemde odd is de hoogste die we vonden. Kijk wat jouw '
                   'bookmaker geeft en sla de bet over als die odd duidelijk lager is.</p>')
    for p in analyse:
        v = verhaal.get(p["id"]) or ""
        if isinstance(v, dict):
            v = v.get("why") or ""
        m = _r().find_match(state, p) if p.get("home") else None
        uit.append(f'<article>{kaart_kop(p)}{blok(v) if v else "<p class=mist>De voorbeschouwing ontbreekt.</p>"}'
                   f'{analyse_cijfers(p, m)}</article>')
    return "".join(uit)


def sectie_prijs(prijs, prose) -> str:
    if not prijs:
        return ("<p>Vandaag gaf Unibet nergens minstens 2% meer dan de eerlijke odd. "
                "Er is dus geen prijsbet.</p>")
    zin = prose.get("prijs") or {}
    rijen = []
    for p in prijs:
        naam = f"{p.get('home')} – {p.get('away')}"
        v = zin.get(p["id"]) or ""
        rijen.append([f'<b>{esc(naam)}</b><br><small>{esc(comp(p.get("competition")))}, {esc(_r().kickoff_time(p))} uur</small>'
                      + (f"<br><small>{esc(v)}</small>" if v else ""),
                      esc(komma(p.get("selection"))), f'<b>{num(p["odds"])}</b>', num(1 / p["my_prob"]),
                      f'<span class="plus">{pct(p.get("ev"), 1, True)}</span>'])
    t = prijs[0].get("odds_captured_at")
    gemeten = ""
    if t:
        from zoneinfo import ZoneInfo
        gemeten = datetime.fromisoformat(t.replace("Z", "+00:00")).astimezone(ZoneInfo("Europe/Amsterdam")).strftime("%H:%M")
    return (tabel(["wedstrijd", "bet", "odd*", "eerlijke odd*", "voordeel*"], rijen)
            + f"<p>Inzet: <b>€{EENHEID_EUR} per bet</b>. Zet alleen in als de odd nog minstens zo hoog is als hierboven"
            + (f"; hij is gemeten om {gemeten} uur" if gemeten else "") + ".</p>"
            "<p>De odds zijn van Unibet. Betcity, Hommerson en Oranje Casino lopen meestal gelijk. "
            "Kijk bij Holland Casino, bet365, Circus en Toto zelf.</p>")


def sectie_top(analyse, prijs, n: int) -> str:
    if not analyse and not prijs:
        return "<p>Er is vandaag geen topselectie, want er zijn geen bets.</p>"
    dubbel = {f"{p.get('home')} – {p.get('away')}" for p in prijs} & {f"{p.get('home')} – {p.get('away')}" for p in analyse}
    rijen = []
    for wat, lijst in (("prijs", prijs), ("analyse", analyse)):
        for i, p in enumerate(lijst[:n], 1):
            naam = f"{p.get('home')} – {p.get('away')}"
            geld = "op papier" if op_papier(p) else f"€{EENHEID_EUR}"
            rijen.append([f"{wat} {i}", f'<b>{esc(naam)}</b>' + ("<br><small>staat in beide lijsten</small>" if naam in dubbel else ""),
                          esc(komma(p.get("selection"))), num(p["odds"]), pct(p.get("my_prob")), geld])
    return tabel(["lijst", "wedstrijd", "bet", "odd*", "kans*", "inzet*"], rijen)


def sectie_todo(items) -> str:
    if not items:
        return "<p>Er staat niets open.</p>"
    volg = {"jij": 0, "besluit": 1, "ik": 2}
    items = sorted(items, key=lambda t: volg.get(t.get("owner", "jij"), 0))
    uit = []
    for t in items:
        o = t.get("owner", "jij")
        actie = t.get("action") or "De actie ontbreekt in het rapportbestand."
        d = f" {_r().inline(t['detail'])}" if t.get("detail") else ""
        uit.append(f'<li class="o-{esc(o)}"><p><b>{esc(t.get("title", ""))}</b><br>{OWNERS.get(o, esc(o))}: {esc(actie)}{d}</p></li>')
    kop = "" if any(t.get("owner", "jij") != "ik" for t in items) else "<p>Jij hoeft vandaag niets te doen.</p>"
    return f'{kop}<ul class="todo">{"".join(uit)}</ul>'


def sectie_bevindingen(prose) -> str:
    b = prose.get("bevindingen")
    if b is None:
        f = prose.get("finding") or []
        f = [f] if isinstance(f, dict) else f
        b = [{"titel": x.get("title", ""), "tekst": "\n\n".join(x.get("paragraphs") or [])} for x in f]
    if not b:
        return "<p>Geen bijzonderheden vandaag.</p>"
    return "".join(f'<div class="bev"><h3>{esc(x.get("titel", ""))}</h3>{blok(x.get("tekst", ""))}</div>' for x in b)


def sectie_dekking(state, prose) -> str:
    comps = _r().normalise_competitions(state) or {}
    rijen, stil, namen = [], [], []
    for naam, c in comps.items():
        ms = c.get("matches") or []
        st = c.get("status")
        if st == "GEEN WEDSTRIJD":
            stil.append(comp(naam))
            continue
        gerekend = sum(1 for m in ms if m.get("all_candidates") or m.get("lambdas") or m.get("bet"))
        rijen.append([esc(comp(naam)), str(len(ms)) if ms else "–", str(gerekend) if ms else "–",
                      esc(STATUS.get(st, str(st or "onbekend").lower()))])
        for m in ms:
            namen.append(f"{m.get('match') or ''} ({comp(naam)})")
    uit = blok(tekst(prose, "dekking", "coverage_notes"))
    if rijen:
        uit += tabel(["competitie", "wedstrijden*", "doorgerekend*", "status"], rijen)
    if stil:
        uit += f"<p><b>Geen wedstrijd in:</b> {esc(', '.join(sorted(stil)))}.</p>"
    if namen:
        uit += f"<details><summary>Alle {len(namen)} bekeken wedstrijden</summary><p>{esc('; '.join(namen))}.</p></details>"
    return uit


def _clv(rijen) -> list[float]:
    return [r["closing"]["clv"] for r in rijen if "clv" in (r.get("closing") or {})
            and not ((r["closing"].get("pinnacle") or {}).get("oud"))]


def sectie_stand(alle, shadow, day, prose) -> str:
    klaar = lambda rs: [r for r in rs if r.get("result") in meta.BESLIST]  # noqa: E731
    pj = [p for p in alle if is_prijs(p)]
    papier = [r for r in shadow if r.get("methode") == "schoten_xg" and r.get("meten")]
    rijen = []
    for naam, rs in (("Prijsbets, sinds 17 december 2026", pj),
                     ("Analysebets, sinds 1 januari 2027", [p for p in alle if is_analyse(p)]),
                     ("Analyse op papier, 7 t/m 31 december 2026", papier),
                     ("Oude rekenmodel, augustus t/m 2 december 2026",
                      [p for p in alle if not is_prijs(p) and not is_analyse(p)])):
        k = klaar(rs)
        if not k:
            if naam.startswith("Analysebets"):
                rijen.append([naam, "0", "0", "–", "–"])
            continue
        u = sum(map(meta.units, k))
        c = _clv(rs)
        rijen.append([naam, str(len(k)), str(sum(r["result"] == "won" for r in k)),
                      f'<span class="{"plus" if u > 0 else "min"}">{"+" if u > 0 else "−"}€{num(abs(u) * EENHEID_EUR, 2)}</span>',
                      f"{pct(sum(c) / len(c), 1, True)} ({len(c)})" if c else "–"])
    gisteren = [(r["label"], r["score"], r["result"]) for r in _r().auto_settled(alle, day)]
    for r in papier:
        if (r.get("settled_at") or "")[:10] == day.isoformat() and str(r.get("date")) < day.isoformat():
            gisteren.append((f"{r['match']} · {komma(r['selection'])} ({num(r['odds'])}) · op papier",
                             r.get("settled_score") or "–", r["result"]))
    uit = blok(tekst(prose, "stand", "settled_note"))
    if gisteren:
        woord = {"won": '<span class="plus">gewonnen</span>', "lost": '<span class="min">verloren</span>', "void": "inzet terug"}
        uit += "<h3>Sinds de vorige run afgerekend</h3>" + tabel(
            ["bet", "uitslag*", "resultaat*"], [[esc(a), esc(b), woord.get(c, esc(c))] for a, b, c in gisteren])
    return uit + "<h3>Totaal tot nu toe</h3>" + tabel(
        ["", "bets*", "gewonnen*", f"bij €{EENHEID_EUR} per bet*", "tegen slotodd*"], rijen) + (
        '<p class="klein">De slotodd is de laatste odd voor de aftrap. Boven nul betekent dat onze odd gemiddeld beter was; '
        'tussen haakjes staat het aantal metingen. Onder de 30 zegt dat cijfer nog niets. Bets uit december zijn omgerekend; daar stond toen €5 op.</p>')


CSS = """
:root{color-scheme:light dark;--bg:light-dark(#fff,#0b1512);--ink:light-dark(#0d1f1b,#e8f1ee);--mute:light-dark(#53645f,#9db1ab);--line:light-dark(#dfe6e3,#22332e);--soft:light-dark(#f3f7f5,#12201c);--co:light-dark(#c23e28,#ec7460);--gr:light-dark(#0b7a62,#3fb89b)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 Inter,system-ui,sans-serif;overflow-x:clip}
h1,h2,h3,h4{font-family:"Inter Tight",Inter,sans-serif;line-height:1.15;margin:0}h1{font-size:clamp(30px,4.6vw,46px)}h2{font-size:clamp(25px,3.2vw,33px);margin-bottom:14px}h3{font-size:20px;margin:0 0 6px}h4{font-size:17px;margin:18px 0 4px}
section,header,footer{padding:clamp(28px,4.5vw,52px) max(5vw,16px)}.in{max-width:900px;margin:0 auto}p{max-width:68ch;margin:0 0 14px}section:nth-of-type(even){background:var(--soft)}
header{background:#00463c;color:#fff}header p{color:#d9ece6;font-size:18px;margin-top:14px}header .dag{color:#e6f5c8;font-size:16px;margin:0 0 8px}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:16px;border-top:1px solid #2c6b60;margin-top:24px;padding-top:16px}.kpi p{margin:0;font-size:14px}.kpi b{display:block;font:700 30px/1.1 "Inter Tight",sans-serif;color:#e6f5c8}.kpi span{font-size:14px;color:#c4ddd6}
article{padding:26px 0;border-top:1px solid var(--line)}.meta{color:var(--mute);font-size:15px;margin:0 0 4px}article h3{font-size:25px}.keuze{font-size:18px;margin:6px 0 16px}.keuze span{color:var(--mute)}.odd{display:inline-block;margin-left:6px;background:#00463c;color:#e6f5c8;border-radius:6px;padding:1px 10px}
.feit{margin:18px 0 0;font-size:15px}.feit>div{display:grid;grid-template-columns:minmax(0,11em) minmax(0,1fr);gap:12px;padding:7px 0;border-top:1px solid var(--line)}dt{color:var(--mute)}dd{margin:0}.let{padding:12px 16px;border:1px solid var(--line);border-radius:8px}
details{margin:14px 0;font-size:15px}summary{cursor:pointer;font-weight:600;padding:10px 0}
.scroll{overflow-x:auto;margin:0 0 20px}table{border-collapse:collapse;width:100%;font-size:15px}th{color:var(--mute);font-size:13px;text-align:left;font-weight:600}th,td{padding:10px 12px 10px 0;border-bottom:1px solid var(--line);vertical-align:top}.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}small,.klein{color:var(--mute);font-size:14px}.plus{color:var(--gr);font-weight:600}.min,.mist{color:var(--co);font-weight:600}
.todo{padding:0;list-style:none;max-width:68ch}.todo p{margin:0}.todo li{padding:12px 0;border-top:1px solid var(--line)}.bev{margin-bottom:22px}footer{color:var(--mute);font-size:14px}a{color:inherit}
@media(max-width:600px){.stack thead{display:none}.stack tr{display:grid;padding-block:10px;border-bottom:1px solid var(--line)}.stack td{display:flow-root;border:0;padding:3px 0 3px 8em;text-align:start;white-space:normal}.stack td::before{content:attr(data-l);float:inline-start;width:7.5em;margin-inline-start:-8em;color:var(--mute)}.feit>div{grid-template-columns:minmax(0,8.5em) minmax(0,1fr)}}
"""


def render(run_id: str, day: date, picks: list[dict], alle: list[dict], state: dict, prose: dict,
           shadow: list[dict] | None = None) -> str:
    if shadow is None:
        shadow = [json.loads(r) for r in SHADOW.read_text().splitlines() if r.strip()]
    analyse, prijs = verdeel(run_id, day, picks, shadow)
    comps = _r().normalise_competitions(state) or {}
    ms = wedstrijden(state)
    actief = sum(1 for c in comps.values() if c.get("matches"))
    kap = sum(1 for c in comps.values() if c.get("status") == "AFGEKAPT") + int(prose.get("truncated") or 0)
    papier = sum(map(op_papier, analyse))
    echt = len(prijs) + len(analyse) - papier
    kpi = [(echt, "bets gepubliceerd")]
    if papier or not analyse:
        kpi.append((papier, "analysebets op papier"))
    kpi += [(len(ms), "wedstrijden bekeken"), (actief, "competities actief"), (kap, "niet aan toegekomen")]
    n = max(2, _r().max_shortlist(day))
    nn = netniet(state, analyse)
    nn_html = blok(tekst(prose, "netniet")) + (
        tabel(["wedstrijd", "bet", "odd*", "viel af door"],
              [[f"<b>{esc(r['match'])}</b>", esc(komma(r["sel"])), num(r["odds"]), esc(r["reden"])] for r in nn])
        if nn else f"<p>Geen enkele andere wedstrijd kwam in de buurt. We rekenden er {len(ms)} door.</p>" if ms
        else "<p>Er waren geen wedstrijden om door te rekenen.</p>")
    delen = [
        ("Bets op basis van analyse", sectie_analyse(analyse, prose, state)),
        ("Bets op basis van prijs", sectie_prijs(prijs, prose)),
        ("Topselecties uit beide", sectie_top(analyse, prijs, n)),
        ("Net niet: afgevallen bij de analyse", nn_html),
        ("Actielijst", sectie_todo(prose.get("todo") or [])),
        ("Belangrijkste bevindingen", sectie_bevindingen(prose)),
        ("Wat is bekeken, en wat niet", sectie_dekking(state, prose)),
        ("De eerlijke stand", sectie_stand(alle, shadow, day, prose)),
    ]
    dag = _r().nl_date(day)
    titel = f"Run {run_id.upper()} {day.day} {_r().MONTHS[day.month - 1]}"
    inl = blok(tekst(prose, "inleiding", "verdict")) or '<p class="mist">De inleiding ontbreekt.</p>'
    return f"""<!DOCTYPE html>
<html lang="nl"><head><meta charset="utf-8"><title>{titel}</title>
<meta name="claude:search" content="Dagrapport met voetbalbets in gewone taal: een korte inleiding, bets op basis van analyse met voorbeschouwing, bets op basis van prijs, topselecties, net niet, actielijst, bevindingen, dekking en de eerlijke stand.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@700&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header><div class="in"><p class="dag">Run {run_id.upper()}, {RUN_NAAM.get(run_id, "")}</p><h1>Voetbalbets van {esc(dag)}</h1>
{inl}<div class="kpi">{"".join(f"<p><b>{a}</b> <span>{esc(b)}</span></p>" for a, b in kpi)}</div></div></header>
{"".join(f'<section><div class="in"><h2>{esc(k)}</h2>{v}</div></section>' for k, v in delen)}
<footer><div class="in"><p>{esc(_r().DISCLAIMER)}</p></div></footer>
</body></html>
"""


def _selftest() -> int:
    d = date(2027, 1, 1)
    pick = {"id": "p", "run": "A", "run_date": "2027-01-01", "kickoff": "2027-01-01T19:30:00Z", "competition": "X (ENG)",
            "home": "A", "away": "B", "market": "1X2", "selection": "1 (A wint)", "odds": 4.0, "my_prob": 0.26,
            "edge_pp": 1.0, "ev": 0.04, "strategie": "prijsjacht", "result": "pending", "odds_captured_at": "2027-01-01T02:10:00Z"}
    sh = {"id": "s", "run": "A", "date": "2027-01-01", "kickoff": "2027-01-01T19:30Z", "competition": "X (ENG)", "home": "C", "away": "D",
          "match": "C – D", "market": "Asian Handicap — C +0.75", "market_base": "Asian Handicap", "selection": "C +0.75", "odds": 1.9,
          "my_prob": 0.7, "edge_pp": 17.0, "edge_split": -5, "methode": "schoten_xg", "meten": True, "failed_gate": "meetstand", "result": "pending"}
    kand = lambda e: [{"selection": "E +1.5", "odds": 1.8, "edge_pp": e, "score": e}]  # noqa: E731
    state = {"meetstand": {"lat_pp": 12.0}, "competitions": {"X (ENG)": {"status": "GEANALYSEERD", "matches": [
        {"match": "C – D", "home": "C", "away": "D", "all_candidates": kand(17)},
        {"match": "E – F", "home": "E", "away": "F", "all_candidates": kand(9)},
        {"match": "G – H", "home": "G", "away": "H", "all_candidates": kand(14)}]},
        "Y (GER)": {"status": "GEEN WEDSTRIJD", "matches": []}}}
    vol = render("a", d, [pick], [pick], state, {"inleiding": "<b>i</b>", "analyse": {"s": "## Kop\n\nTekst"}}, [sh])
    leeg = render("a", d, [], [], {"competitions": {}}, {}, [])
    a, p = verdeel("a", d, [pick], [sh, {**sh, "meten": False}, {**sh, "run": "B"}, {**sh, "methode": "prijsjacht"}])
    nn = netniet(state, a)
    volg = ["Bets op basis van analyse", "Bets op basis van prijs", "Topselecties uit beide", "Net niet", "Actielijst",
            "Belangrijkste bevindingen", "Wat is bekeken", "De eerlijke stand"]
    checks = {
        "verdeling analyse en prijs": len(a) == 1 and len(p) == 1,
        "volgorde vast, ook op een lege dag": all([h.find(f"<h2>{v}") for v in volg] == sorted(h.find(f"<h2>{v}") for v in volg)
                                                  and min(h.find(f"<h2>{v}") for v in volg) > 0 for h in (vol, leeg)),
        "net niet zonder de gekozen wedstrijd": [r["match"] for r in nn] == ["G – H", "E – F"],
        "net niet noemt de reden": "buiten de top" in nn[0]["reden"] and "nodig is 12" in nn[1]["reden"],
        "prijsbets niet in net niet": "A – B" not in [r["match"] for r in nn],
        "odd in plaats van koers": "koers" not in re.sub(r"<style>.*?</style>", "", vol + leeg, flags=re.S).lower(),
        "lege secties uitgeschreven": "geen prijsbet" in leeg and "Er staat niets open" in leeg,
        "ontbrekende voorbeschouwing zichtbaar": "voorbeschouwing ontbreekt" in render("a", d, [], [], state, {}, [sh]),
        "oude veldnamen werken": "oud verhaal" in render("a", d, [], [], state, {"verdict": "oud verhaal"}, [sh]),
        "komma bij lijnen": "C +0,75" in vol,
        "echte modelbet is niet op papier": "op papier" not in sectie_top([{**pick, "strategie": None}], [], 2),
        "geldbets apart in de stand": "Analysebets, sinds 1 januari 2027 | 1 | 1 | +€0,90" in _r().to_markdown(sectie_stand(
            [pick, {**pick, "id": "q", "strategie": "analyse", "odds": 1.9, "result": "won"}], [sh], d, {})),
        "inzet is 1 euro": "€1 per bet" in vol and "€5</td>" not in vol,
        "markdown houdt de secties": all(v in _r().to_markdown(vol) for v in volg),
    }
    for k, ok in checks.items():
        print(("ok   " if ok else "FOUT ") + k)
    print(f"{sum(checks.values())} van {len(checks)} goed.")
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    if "selftest" in sys.argv:
        raise SystemExit(_selftest())
    print("Gebruik scripts/report.py --run <a|b|c> --date <datum> --markdown")
