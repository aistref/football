"""Het leesbare weekrapport van Run D — een eigen vorm, niet het dagrapport van Run A/B.

Toegevoegd 21 dec 2026 op verzoek van de gebruiker: *"Ik wil niet dezelfde kopjes maar juist een
analyse met een eigen volgorde, structuur en opmaak. Ik wil direct af kunnen lezen wat de
resultaten waren van de week, wat de aandachtspunten zijn en wat interessante zaken zijn om
rekening mee te houden."*

Daarom staat de volgorde hier vast en is hij anders dan in `report.py`:

1. **De week in één blik** — de periode groot, één kopzin, vier kerncijfers (runs gedraaid,
   resultaat van de bets, CLV, besluit ja/nee).
2. **Resultaten** — de bets van de week één voor één, plus de meetstand.
3. **Aandachtspunten** — wat stuk is of opgelet moet worden, per punt met wie er iets moet doen.
4. **Om rekening mee te houden** — de waarnemingen, elk met hoe je hem leest (signaal, ruis,
   nog te vroeg).
5. **Op weg naar een besluit** — voortgang van elke reeks naar de ~30 van §6d en de verliesgrens.
6. **Week tegen week** — dezelfde meters op de vorige zondag en nu, uitgerekend en niet
   overgetypt.
7. **Runkalender** — welke dagelijkse run op welke dag draaide.

De cijfers in 1, 2, 5, 6 en 7 rekent dit script zelf uit `data/`. De lezing (kopzin, de punten
van 3 en 4, een eventueel besluit) komt uit `runs/<datum>-run-d.prose.json`:

    {
      "kop": "één zin: de belangrijkste uitkomst van de week",
      "samenvatting": "twee à drie zinnen",
      "besluit": null  |  {"vraag": "...", "waarom": "..."},
      "aandacht":    [{"titel": "...", "tekst": "...", "wie": "jij" | "ik" | "bekend"}],
      "interessant": [{"titel": "...", "tekst": "...", "lees": "signaal" | "ruis" | "te vroeg"}],
      "artifact": "https://claude.ai/artifact/..."
    }

Gebruik:

    python3 scripts/weekrapport.py --end 2026-12-20            # schrijft runs/<maandag>-run-d.html en .dagrapport.md
    python3 scripts/weekrapport.py selftest
"""
from __future__ import annotations

import argparse
import html
import json
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meta  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "runs"
DREMPEL = 30            # §6d
VERLIESGRENS = -50.0    # §3 Meetstand regel 18, in eenheden
from prijsjacht import eenheid_euro  # noqa: E402  (€5 in 2026, €1 vanaf 2027)
EUR_NU = eenheid_euro("2027-01-01")

MAANDEN = ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus",
           "september", "oktober", "november", "december"]
DAGEN = ["ma", "di", "wo", "do", "vr", "za", "zo"]


# ------------------------------------------------------------------ opmaak van getallen

def nl(x: float | None, d: int = 1, teken: bool = False, pct: bool = False) -> str:
    if x is None:
        return "—"
    v = x * 100 if pct else x
    s = f"{v:+.{d}f}" if teken else f"{v:.{d}f}"
    s = s.replace("-", "−").replace(".", ",")
    return s + ("%" if pct else "")


def datum(d: date, jaar: bool = False) -> str:
    return f"{d.day} {MAANDEN[d.month - 1]}" + (f" {d.year}" if jaar else "")


def periode(b: date, e: date) -> str:
    if b.month == e.month:
        return f"{b.day} – {e.day} {MAANDEN[e.month - 1]} {e.year}"
    return f"{datum(b)} – {datum(e, True)}"


# ------------------------------------------------------------------ meten

def _clv(rows: list[dict]) -> list[float]:
    out = []
    for r in rows:
        c = r.get("closing") or {}
        if "clv" in c and not (c.get("pinnacle") or {}).get("oud"):
            out.append(float(c["clv"]))
    return out


def _gem(v: list[float]) -> float | None:
    return sum(v) / len(v) if v else None


def meet(eind: date, *, states=None, picks=None, shadow=None, kalib=None) -> dict:
    """Alle getallen voor de week die op `eind` (zondag) eindigt, en de stand t/m die dag."""
    begin = eind - timedelta(days=6)
    states = meta.run_states() if states is None else states
    picks = meta.jsonl("picks.jsonl") if picks is None else picks
    shadow = meta.jsonl("shadow.jsonl") if shadow is None else shadow
    kalib = meta.jsonl("calibration.jsonl") if kalib is None else kalib
    b, e = begin.isoformat(), eind.isoformat()

    in_week = lambda s: b <= str(s)[:10] <= e  # noqa: E731
    tot_eind = lambda s: str(s)[:10] <= e      # noqa: E731

    # runkalender
    kalender = []
    for i in range(7):
        d = (begin + timedelta(days=i)).isoformat()
        rij = {}
        for r in meta.DAGELIJKSE_RUNS + meta.HANDMATIGE_RUNS:
            st = states.get((d, r))
            rij[r] = "mist" if st is None else ("ok" if st.get("completed") else "open")
        kalender.append((d, rij))
    gedraaid = sum(1 for _, rij in kalender for r in meta.DAGELIJKSE_RUNS if rij[r] != "mist")
    c_actief = any(rij["c"] != "mist" for _, rij in kalender)

    # bets
    week_bets = [p for p in picks if in_week(p.get("run_date"))]
    beslist = [p for p in week_bets if p.get("result") in meta.BESLIST]
    week_u = sum(meta.units(p) for p in beslist)
    pj_tot = [p for p in picks if p.get("strategie") == "prijsjacht" and tot_eind(p.get("run_date"))]
    an_tot = [p for p in picks if p.get("strategie") == "analyse" and tot_eind(p.get("run_date"))]
    an_klaar = [p for p in an_tot if p.get("result") in meta.BESLIST]
    an_clv = _clv(an_tot)
    pj_stand = sum(meta.units(p) for p in pj_tot if p.get("result") in meta.BESLIST)
    pj_clv = _clv(pj_tot)
    week_clv = _clv(week_bets)

    # meetstand
    week_sh = [r for r in shadow if in_week(r.get("date"))]
    gem_sh = [r for r in shadow if r.get("meten") and tot_eind(r.get("date"))]
    sxg_clv = _clv([r for r in gem_sh if r.get("methode", "schoten_xg") == "schoten_xg"])
    pjs_clv = _clv([r for r in gem_sh if r.get("methode") == "prijsjacht"])

    meld = meta.integriteit(states, picks, shadow, begin, eind)

    return {
        "begin": begin, "eind": eind,
        "kalender": kalender, "gedraaid": gedraaid, "gepland": 7 * len(meta.DAGELIJKSE_RUNS),
        "c_actief": c_actief,
        "bets": sorted(week_bets, key=lambda p: (p.get("kickoff") or "", p.get("id"))),
        "bets_beslist": len(beslist), "bets_gewonnen": sum(1 for p in beslist if p["result"] == "won"),
        "week_eur": sum(meta.units(p) * eenheid_euro(p["run_date"]) for p in beslist),
        "an_n": len(an_klaar), "an_stand": sum(map(meta.units, an_klaar)), "an_clv": _gem(an_clv), "an_clv_n": len(an_clv),
        "week_units": week_u, "week_clv": _gem(week_clv), "week_clv_n": len(week_clv),
        "pj_n": len([p for p in pj_tot if p.get("result") in meta.BESLIST]),
        "pj_stand": pj_stand, "pj_clv": _gem(pj_clv), "pj_clv_n": len(pj_clv),
        "pj_verslagen": sum(1 for v in pj_clv if v > 0),
        "sh_week": len(week_sh), "sh_gemarkeerd": sum(1 for r in week_sh if r.get("meten")),
        "sh_won": sum(1 for r in week_sh if r.get("result") == "won"),
        "sh_lost": sum(1 for r in week_sh if r.get("result") == "lost"),
        "sh_open": sum(1 for r in week_sh if r.get("result") in (None, "pending")),
        "sxg_clv": _gem(sxg_clv), "sxg_n": len(sxg_clv),
        "pjs_clv": _gem(pjs_clv), "pjs_n": len(pjs_clv),
        "kalib": sum(1 for k in kalib if tot_eind(k.get("date"))),
        "fout": sum(1 for m in meld if m[0] == "FOUT"),
        "letop": sum(1 for m in meld if m[0] == "LET OP"),
        "meldingen": [m for m in meld if m[0] != "INFO"],
    }


# ------------------------------------------------------------------ HTML

E = html.escape

CSS = """
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#0b1512);--ink:light-dark(#0d1f1b,#e8f1ee);
--mute:light-dark(#53645f,#9db1ab);--line:light-dark(#dfe6e3,#22332e);--soft:light-dark(#f3f7f5,#12201c);
--hero:#00463c;--lime:#e6f5c8;--coral:#ff6f59;--ok:light-dark(#2f7d4f,#8fd6a6);--warn:light-dark(#a86a00,#f0bd5c)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}
h1,h2,h3{font-family:"Inter Tight",Inter,system-ui,sans-serif;font-weight:700;margin:0}
.band{padding-block:clamp(28px,4vw,56px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
.in{max-width:1080px;margin:0 auto}
.hero{background:var(--hero);color:#fff;margin-top:calc(-1*env(safe-area-inset-top,0px));padding-top:calc(env(safe-area-inset-top,0px) + 2.5rem)}
.wk{color:var(--lime);font-size:15px;margin:0 0 10px}
.hero h1{font-size:clamp(30px,4.6vw,48px);line-height:1.08;max-width:22ch}
.hero p.sam{font-size:17px;max-width:68ch;color:#d9ece6;margin:16px 0 0}
.kpi{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0;margin-top:32px;border-top:1px solid #2c6b60}
.kpi div{padding:16px 16px 4px 0}
.kpi b{display:block;font:700 clamp(26px,3.4vw,38px)/1.1 "Inter Tight",Inter,sans-serif}
.kpi span{font-size:14px;color:#c4ddd6}
.kpi .bad b{color:var(--coral)}.kpi .good b{color:var(--lime)}
@media(max-width:700px){.kpi{grid-template-columns:repeat(2,minmax(0,1fr))}}
h2{font-size:clamp(24px,3vw,32px);line-height:1.1;margin-bottom:6px}
.lead{color:var(--mute);margin:0 0 22px;max-width:70ch}
.alt{background:var(--soft)}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:15px}
th{text-align:left;font-weight:600;color:var(--mute);font-size:13px;border-bottom:1px solid var(--line);padding:8px 10px 8px 0}
td{border-bottom:1px solid var(--line);padding:10px 10px 10px 0;vertical-align:top}
td.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.won{color:var(--ok);font-weight:600}.lost{color:var(--coral);font-weight:600}
.cards{display:grid;gap:14px}
.card{border:1px solid var(--line);border-radius:10px;padding:16px 18px;background:var(--bg)}
.card h3{font-size:18px;margin:6px 0 6px}
.card p{margin:0;max-width:75ch}
.tag{display:inline-block;font-size:13px;font-weight:600;border-radius:99px;padding:2px 10px}
.t-jij{background:var(--coral);color:#fff}.t-ik{background:var(--lime);color:#18332c}.t-bekend{background:var(--line);color:var(--ink)}
.t-signaal{background:var(--hero);color:#fff}.t-ruis{background:var(--line);color:var(--ink)}.t-te{background:var(--lime);color:#18332c}
.besluit{border:2px solid var(--coral);border-radius:10px;padding:18px;margin-bottom:18px}
.geen{border-left:4px solid var(--ok);padding:6px 0 6px 14px;margin-bottom:22px}
.bar{margin:0 0 20px}
.bar .top{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;font-size:15px}
.bar .tr{height:12px;background:var(--line);border-radius:6px;margin-top:6px;overflow:hidden}
.bar .fill{height:100%;background:var(--hero);border-radius:6px}
:root[data-theme=dark] .bar .fill{background:#3fa48f}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]) .bar .fill{background:#3fa48f}}
.bar .fill.c{background:var(--coral)}
.bar small{color:var(--mute);font-size:13px}
.kal{display:grid;grid-template-columns:3.2em repeat(7,minmax(0,1fr));gap:6px;max-width:620px}
.kal div{text-align:center;font-size:13px;padding:9px 0;border-radius:6px}
.kal .h{color:var(--mute);padding:2px 0}.kal .r{text-align:left;font-weight:600}
.kal .ok{background:var(--hero);color:#fff}.kal .mist{background:var(--coral);color:#fff}.kal .open{background:var(--warn);color:#fff}
.kal .uit{background:var(--soft);color:var(--mute)}
.pijl{color:var(--mute)}
.voet{color:var(--mute);font-size:14px}
.voet a{color:inherit}
@media(max-width:600px){table{font-size:13px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px;border-bottom:1px solid var(--line)}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:7em;text-align:start}.stack td::before{content:attr(data-l);float:inline-start;width:6.5em;margin-inline-start:-7em;color:var(--mute)}.stack td.n{text-align:start}}
"""


def _td(label: str, inhoud: str, n: bool = False) -> str:
    return f'<td data-l="{E(label)}"{" class=n" if n else ""}>{inhoud}</td>'


def _kpi(waarde: str, label: str, klasse: str = "") -> str:
    return f'<div class="{klasse}"><b>{E(waarde)}</b><span>{E(label)}</span></div>'


def _bar(titel: str, waarde: str, frac: float, onder: str, coral: bool = False) -> str:
    w = max(0.0, min(1.0, frac)) * 100
    return (f'<div class="bar"><div class="top"><span><b>{E(titel)}</b></span><span>{E(waarde)}</span></div>'
            f'<div class="tr"><div class="fill{" c" if coral else ""}" style="width:{w:.0f}%"></div></div>'
            f'<small>{E(onder)}</small></div>')


def _uitslag(p: dict) -> str:
    r = p.get("result")
    return {"won": '<span class="won">gewonnen</span>', "lost": '<span class="lost">verloren</span>',
            "void": "ingetrokken"}.get(r, "open")


def _vergelijk_rijen(nu: dict, vw: dict) -> list[tuple[str, str, str, str]]:
    def clv(m, k, n):
        return f"{nl(m[k], 1, True, True)} (n = {m[n]})" if m[n] else "—"
    rijen = [
        ("A/B-runs gedraaid", f"{vw['gedraaid']} van {vw['gepland']}", f"{nu['gedraaid']} van {nu['gepland']}",
         "elke gemiste run is niet in te halen"),
        ("bets in de week", str(len(vw["bets"])), str(len(nu["bets"])), ""),
        ("resultaat bets in de week", nl(vw["week_units"], 2, True) + "u", nl(nu["week_units"], 2, True) + "u",
         "rendement over één week is ruis (rem 1)"),
        ("prijsjacht, stand totaal", nl(vw["pj_stand"], 2, True) + "u", nl(nu["pj_stand"], 2, True) + "u",
         f"verliesgrens {nl(VERLIESGRENS, 0, True)}u"),
        ("CLV prijsjacht (bets)", clv(vw, "pj_clv", "pj_clv_n"), clv(nu, "pj_clv", "pj_clv_n"),
         f"lezen vanaf {DREMPEL}"),
        ("analysebets, stand totaal", nl(vw["an_stand"], 2, True) + "u", nl(nu["an_stand"], 2, True) + "u",
         f"{nu['an_n']} beslist, met geld sinds 1 januari 2027"),
        ("CLV analysebets", clv(vw, "an_clv", "an_clv_n"), clv(nu, "an_clv", "an_clv_n"), f"lezen vanaf {DREMPEL}"),
        ("CLV meetreeks schoten-xG", clv(vw, "sxg_clv", "sxg_n"), clv(nu, "sxg_clv", "sxg_n"),
         f"lezen vanaf {DREMPEL}; backtest ≈ −1,4%"),
        ("CLV prijsjacht-schaduw", clv(vw, "pjs_clv", "pjs_n"), clv(nu, "pjs_clv", "pjs_n"), "signalen die geen bet werden"),
        ("kalibratie-uitkomsten totaal", f"{vw['kalib']:,}".replace(",", "."), f"{nu['kalib']:,}".replace(",", "."),
         f"+{nu['kalib'] - vw['kalib']} deze week, normaal ~780"),
        ("integriteit: fouten / let op", f"{vw['fout']} / {vw['letop']}", f"{nu['fout']} / {nu['letop']}", "uit meta.py"),
    ]
    return rijen


def render(nu: dict, vw: dict, prose: dict, gemaakt: date) -> str:
    b, e = nu["begin"], nu["eind"]
    besluit = prose.get("besluit")
    gemist = nu["gepland"] - nu["gedraaid"]
    clv_w = f"{nl(nu['pj_clv'], 1, True, True)}" if nu["pj_clv_n"] else "—"

    kpis = "".join([
        _kpi(f"{nu['gedraaid']}/{nu['gepland']}", f"A/B-runs gedraaid ({gemist} gemist)" if gemist else "A/B-runs gedraaid",
             "bad" if gemist else "good"),
        _kpi(f"{nl(nu['week_units'], 2, True)}u",
             f"{len(nu['bets'])} bets, {nu['bets_gewonnen']} gewonnen ({nl(nu['week_eur'], 2, True)} euro)"),
        _kpi(clv_w, f"CLV prijsjacht, {nu['pj_clv_n']} van {DREMPEL}"),
        _kpi("ja" if besluit else "nee", "besluit van jou nodig", "bad" if besluit else "good"),
    ])

    # resultaten
    rijen = "".join(
        "<tr>" + _td("dag", E(datum(date.fromisoformat(p["run_date"]))))
        + _td("duel", E(f"{p.get('home', '')} – {p.get('away', '')}") + f"<br><small class=pijl>{E(p.get('competition', ''))}</small>")
        + _td("selectie", E(p.get("selection", "")))
        + _td("odd", nl(p.get("odds"), 2), True)
        + _td("uitslag", _uitslag(p))
        + _td("eenheden", nl(meta.units(p), 2, True) if p.get("result") in meta.BESLIST else "—", True)
        + _td("CLV", nl((p.get("closing") or {}).get("clv"), 1, True, True) if "clv" in (p.get("closing") or {}) else "—", True)
        + "</tr>" for p in nu["bets"])
    bets_html = (f'<div class="scroll"><table class="stack"><thead><tr><th>dag</th><th>duel</th><th>selectie</th>'
                 f'<th>odd</th><th>uitslag</th><th>eenheden</th><th>CLV</th></tr></thead><tbody>{rijen}</tbody></table></div>'
                 if nu["bets"] else "<p>Geen bets deze week.</p>")
    meetstand = (f"<p>Meetstand (schaduw, geen geld): <b>{nu['sh_week']} rijen</b>, waarvan {nu['sh_gemarkeerd']} "
                 f"gemarkeerd voor een slotodd. {nu['sh_won']} gewonnen, {nu['sh_lost']} verloren, {nu['sh_open']} open.</p>")

    # aandacht
    wie_lbl = {"jij": "actie voor jou", "ik": "klus voor mij", "bekend": "bekend, geen actie"}
    aandacht = "".join(
        f'<div class="card"><span class="tag t-{E(a.get("wie", "bekend"))}">{E(wie_lbl.get(a.get("wie"), a.get("wie", "")))}</span>'
        f'<h3>{E(a["titel"])}</h3><p>{E(a["tekst"])}</p></div>' for a in prose.get("aandacht", []))
    if besluit:
        besl = (f'<div class="besluit"><span class="tag t-jij">besluit</span><h3>{E(besluit["vraag"])}</h3>'
                f'<p>{E(besluit.get("waarom", ""))}</p></div>')
    else:
        besl = '<p class="geen"><b>Geen besluit nodig deze week.</b> Geen reeks haalt de 30 met een standhoudend teken die nog niet is voorgelegd.</p>'

    lees_lbl = {"signaal": "signaal", "ruis": "ruis", "te vroeg": "nog te vroeg"}
    interessant = "".join(
        f'<div class="card"><span class="tag t-{E(i.get("lees", "te vroeg").split()[0])}">{E(lees_lbl.get(i.get("lees"), i.get("lees", "")))}</span>'
        f'<h3>{E(i["titel"])}</h3><p>{E(i["tekst"])}</p></div>' for i in prose.get("interessant", []))

    # voortgang
    marge = nu["pj_stand"] - VERLIESGRENS
    bars = "".join([
        _bar("Prijsjacht: stopregel", f"{nu['pj_clv_n']} van {DREMPEL}", nu["pj_clv_n"] / DREMPEL,
             f"CLV tot nu {clv_w}. Bij {DREMPEL} met een CLV onder 0: voorstel om te stoppen (regel 18)."),
        _bar("Meetreeks schoten-xG", f"{nu['sxg_n']} van {DREMPEL}", nu["sxg_n"] / DREMPEL,
             f"CLV tot nu {nl(nu['sxg_clv'], 1, True, True) if nu['sxg_n'] else '—'}. Bij {DREMPEL}: één keer de vraag wat daarna (regel 8)."),
        _bar("Analysebets met geld", f"{nu['an_clv_n']} van {DREMPEL}", nu["an_clv_n"] / DREMPEL,
             f"Stand {nl(nu['an_stand'], 2, True)}u, CLV {nl(nu['an_clv'], 1, True, True) if nu['an_clv_n'] else '—'}. Bij {DREMPEL}: stand en CLV één keer voorleggen."),
        _bar("Prijsjacht: verliesgrens", f"stand {nl(nu['pj_stand'], 2, True)}u, grens {nl(VERLIESGRENS, 0, True)}u",
             max(0.0, -nu["pj_stand"]) / -VERLIESGRENS,
             f"Nog {nl(marge, 1)} eenheden ({nl(marge * EUR_NU, 0)} euro) tot de grens. De balk vult zich bij verlies.",
             coral=True),
    ])

    # vergelijking
    vrij = "".join("<tr>" + _td("meter", E(m)) + _td(f"t/m {datum(vw['eind'])}", E(a), True)
                   + _td(f"t/m {datum(nu['eind'])}", f"<b>{E(n)}</b>", True) + _td("lees", f'<span class="pijl">{E(l)}</span>') + "</tr>"
                   for m, a, n, l in _vergelijk_rijen(nu, vw))
    vergelijk = (f'<div class="scroll"><table class="stack"><thead><tr><th>meter</th><th>t/m {E(datum(vw["eind"]))}</th>'
                 f'<th>t/m {E(datum(nu["eind"]))}</th><th>lees</th></tr></thead><tbody>{vrij}</tbody></table></div>')

    # kalender
    runs = list(meta.DAGELIJKSE_RUNS) + (["c"] if nu["c_actief"] else [])
    kal = ['<div class="h"></div>'] + [
        f'<div class="h">{DAGEN[i]} {date.fromisoformat(d).day}</div>' for i, (d, _) in enumerate(nu["kalender"])]
    tekst = {"ok": "✓", "mist": "mist", "open": "open"}
    for r in runs:
        kal.append(f'<div class="r">{r.upper()}</div>')
        for d, rij in nu["kalender"]:
            k = rij[r] if r != "c" or rij[r] != "mist" else "uit"
            kal.append(f'<div class="{k}" title="Run {r.upper()} {d}">{tekst.get(rij[r], "")}</div>')
    kal_note = "Run C draait op verzoek en telt niet als gat (besluit 7 nov 2026)."

    meld = "".join(f"<li>{E(m[0])} — {E(m[1])}</li>" for m in nu["meldingen"])
    art = prose.get("artifact")

    return f"""<title>Run D week {b.day}–{e.day} {MAANDEN[e.month - 1]}</title>
<meta name="claude:search" content="Wekelijks controlerapport van een voetbalbetsysteem. Toont in één blik de resultaten van de week, de aandachtspunten, waarnemingen om rekening mee te houden, de voortgang naar besluitpunten en een runkalender. Groene kopband met kerncijfers, daaronder kaarten, voortgangsbalken en tabellen.">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@700&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>{CSS}</style>

<header class="band hero"><div class="in">
<p class="wk">Run D · weekcontrole · {E(periode(b, e))}</p>
<h1>{E(prose.get("kop", ""))}</h1>
<p class="sam">{E(prose.get("samenvatting", ""))}</p>
<div class="kpi">{kpis}</div>
</div></header>

<section class="band"><div class="in">
<h2>Resultaten van de week</h2>
<p class="lead">Elke bet die tussen {E(datum(b))} en {E(datum(e))} is gepubliceerd, met inzet 1 eenheid (€{nl(eenheid_euro(e), 0)}). CLV vergelijkt onze odd met de slotodd van Pinnacle; positief betekent dat onze odd goed was.</p>
{bets_html}
{meetstand}
</div></section>

<section class="band alt"><div class="in">
<h2>Aandachtspunten</h2>
<p class="lead">Wat stuk is of opgelet moet worden, en bij wie het ligt.</p>
{besl}
<div class="cards">{aandacht}</div>
</div></section>

<section class="band"><div class="in">
<h2>Om rekening mee te houden</h2>
<p class="lead">Waarnemingen uit de week. Het label zegt hoe zwaar je ze moet nemen.</p>
<div class="cards">{interessant}</div>
</div></section>

<section class="band alt"><div class="in">
<h2>Op weg naar een besluit</h2>
<p class="lead">Onder de {DREMPEL} afgewikkelde gevallen zegt een reeks niets (§6d). Zo ver is elke reeks.</p>
{bars}
</div></section>

<section class="band"><div class="in">
<h2>Week tegen week</h2>
<p class="lead">Dezelfde meters op de vorige zondag en nu, uitgerekend uit de logboeken.</p>
{vergelijk}
</div></section>

<section class="band alt"><div class="in">
<h2>Runkalender</h2>
<p class="lead">Welke dagelijkse run op welke dag een afgesloten voortgangsbestand heeft. {E(kal_note)}</p>
<div class="kal">{"".join(kal)}</div>
</div></section>

<footer class="band"><div class="in voet">
<p><b>Wat is nagekeken.</b> Alle branches tegen main (inhoud per record), de integriteitscontrole van <code>meta.py</code>, de slotodds per strategie en per spoor. Run D is read-only: hij verandert geen pick, logboekregel, parameter of drempel.</p>
{f"<p>Meldingen van meta.py:</p><ul>{meld}</ul>" if meld else ""}
<p>Het technische runrapport met alle uitvoer letterlijk: <code>runs/{gemaakt.isoformat()}-run-d.md</code>.{f' Deze pagina: <a href="{E(art)}">{E(art)}</a>.' if art else ""}</p>
<p>Beslissingsondersteuning, geen winnend systeem. Na de bookmakermarge is de verwachtingswaarde negatief.</p>
</div></footer>
"""


# ------------------------------------------------------------------ Markdown (voor github.com)

def markdown(nu: dict, vw: dict, prose: dict, gemaakt: date) -> str:
    b, e = nu["begin"], nu["eind"]
    besluit = prose.get("besluit")
    L = [f"<!-- Gegenereerd door scripts/weekrapport.py. Niet met de hand bijwerken. -->", "",
         f"# Run D · week {periode(b, e)}", "", f"**{prose.get('kop', '')}**", "", prose.get("samenvatting", ""), "",
         "| A/B-runs | resultaat bets | CLV prijsjacht | besluit nodig |", "|---|---|---|---|",
         f"| {nu['gedraaid']}/{nu['gepland']} | {nl(nu['week_units'], 2, True)}u ({len(nu['bets'])} bets, {nu['bets_gewonnen']} gewonnen) "
         f"| {nl(nu['pj_clv'], 1, True, True) if nu['pj_clv_n'] else '—'} ({nu['pj_clv_n']} van {DREMPEL}) | {'ja' if besluit else 'nee'} |",
         "", "## Resultaten van de week", ""]
    if nu["bets"]:
        L += ["| dag | duel | selectie | odd | uitslag | eenheden | CLV |", "|---|---|---|---:|---|---:|---:|"]
        for p in nu["bets"]:
            c = p.get("closing") or {}
            L.append(f"| {datum(date.fromisoformat(p['run_date']))} | {p.get('home')} – {p.get('away')} | {p.get('selection')} "
                     f"| {nl(p.get('odds'), 2)} | {p.get('result')} | "
                     f"{nl(meta.units(p), 2, True) if p.get('result') in meta.BESLIST else '—'} | "
                     f"{nl(c.get('clv'), 1, True, True) if 'clv' in c else '—'} |")
    else:
        L.append("Geen bets deze week.")
    L += ["", f"Meetstand: {nu['sh_week']} rijen, {nu['sh_gemarkeerd']} gemarkeerd; {nu['sh_won']} gewonnen, "
              f"{nu['sh_lost']} verloren, {nu['sh_open']} open.", "", "## Aandachtspunten", ""]
    L.append(f"**Besluit:** {besluit['vraag']} — {besluit.get('waarom', '')}" if besluit else "**Geen besluit nodig deze week.**")
    L.append("")
    for a in prose.get("aandacht", []):
        L += [f"- **{a['titel']}** ({a.get('wie')}) — {a['tekst']}"]
    L += ["", "## Om rekening mee te houden", ""]
    for i in prose.get("interessant", []):
        L += [f"- **{i['titel']}** ({i.get('lees')}) — {i['tekst']}"]
    L += ["", "## Op weg naar een besluit", "",
          f"- Prijsjacht stopregel: {nu['pj_clv_n']} van {DREMPEL}",
          f"- Meetreeks schoten-xG: {nu['sxg_n']} van {DREMPEL}",
          f"- Analysebets met geld: {nu['an_clv_n']} van {DREMPEL}, stand {nl(nu['an_stand'], 2, True)}u",
          f"- Prijsjacht verliesgrens: stand {nl(nu['pj_stand'], 2, True)}u, grens {nl(VERLIESGRENS, 0, True)}u",
          "", "## Week tegen week", "",
          f"| meter | t/m {datum(vw['eind'])} | t/m {datum(nu['eind'])} | lees |", "|---|---:|---:|---|"]
    for m, a, n, l in _vergelijk_rijen(nu, vw):
        L.append(f"| {m} | {a} | **{n}** | {l} |")
    L += ["", "## Runkalender", "", "| run | " + " | ".join(f"{DAGEN[i]} {date.fromisoformat(d).day}" for i, (d, _) in enumerate(nu["kalender"])) + " |",
          "|---|" + "---|" * 7]
    for r in meta.DAGELIJKSE_RUNS:
        L.append(f"| {r.upper()} | " + " | ".join({"ok": "✓", "mist": "**mist**", "open": "open"}[rij[r]] for _, rij in nu["kalender"]) + " |")
    L += ["", f"Technisch runrapport: `runs/{gemaakt.isoformat()}-run-d.md`.", "",
          "> Beslissingsondersteuning, geen winnend systeem. Na de bookmakermarge is de verwachtingswaarde negatief.", ""]
    return "\n".join(L)


# ------------------------------------------------------------------ CLI

def maak(eind: date, gemaakt: date | None = None) -> tuple[Path, Path]:
    gemaakt = gemaakt or eind + timedelta(days=1)
    prose_p = RUNS / f"{gemaakt.isoformat()}-run-d.prose.json"
    prose = json.loads(prose_p.read_text()) if prose_p.exists() else {}
    for veld in ("kop", "aandacht", "interessant"):
        if veld not in prose:
            print(f"Let op: `{veld}` ontbreekt in {prose_p.name}.")
    nu, vw = meet(eind), meet(eind - timedelta(days=7))
    h = RUNS / f"{gemaakt.isoformat()}-run-d.html"
    m = RUNS / f"{gemaakt.isoformat()}-run-d.dagrapport.md"
    h.write_text(render(nu, vw, prose, gemaakt))
    m.write_text(markdown(nu, vw, prose, gemaakt))
    return h, m


def _selftest() -> int:
    eind = date(2026, 1, 11)
    states = {("2026-01-05", "a"): {"completed": True}, ("2026-01-05", "b"): {"completed": False}}
    picks = [{"id": "x", "run_date": "2026-01-06", "odds": 3.0, "result": "won", "strategie": "prijsjacht",
              "home": "A", "away": "B", "selection": "2", "closing": {"clv": 0.05}},
             {"id": "y", "run_date": "2026-01-07", "odds": 2.0, "result": "lost", "strategie": "prijsjacht",
              "closing": {"clv": -0.01}}]
    shadow = [{"date": "2026-01-06", "meten": True, "methode": "schoten_xg", "result": "won", "closing": {"clv": -0.02}}]
    m = meet(eind, states=states, picks=picks, shadow=shadow, kalib=[{"date": "2026-01-06"}])
    fouten = []
    chk = lambda c, t: fouten.append(t) if not c else None  # noqa: E731
    chk(m["gedraaid"] == 2 and m["gepland"] == 14, "runs tellen")
    chk(m["kalender"][0][1]["b"] == "open", "open voortgangsbestand")
    chk(abs(m["week_units"] - 1.0) < 1e-9, "eenheden")
    chk(m["pj_clv_n"] == 2 and abs(m["pj_clv"] - 0.02) < 1e-9, "CLV prijsjacht")
    chk(m["sxg_n"] == 1, "meetreeks")
    chk(nl(-0.0312, 1, True, True) == "−3,1%", "opmaak")
    page = render(m, m, {"kop": "<x>", "aandacht": [], "interessant": []}, eind)
    chk("&lt;x&gt;" in page, "escape")
    for f in fouten:
        print("FOUT:", f)
    print(f"Zelftest: {7 - len(fouten)} van 7 goed.")
    return 1 if fouten else 0


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "selftest":
        return _selftest()
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--end", required=True, help="de zondag waarop de week eindigt, YYYY-MM-DD")
    ap.add_argument("--date", help="rundatum (standaard de maandag erna)")
    a = ap.parse_args()
    h, m = maak(date.fromisoformat(a.end), date.fromisoformat(a.date) if a.date else None)
    print(f"{h} en {m} geschreven. Publiceer de HTML als Artifact en zet de link in de prose en de notificatie.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
