#!/usr/bin/env python3
"""Leesbaar dagrapport als HTML-pagina, naast het technische runrapport in markdown.

Waarom dit bestaat: het markdown-runrapport is geschreven voor iemand die de repo kent. Het
opent met bronstatus, gebruikt edge_pp, de-viggen en Brier zonder uitleg, en de bets staan als
twee regels in een tabel tussen alle andere wedstrijden. De gebruiker die de routine alleen
leest heeft daar niets aan. Deze pagina bevat dezelfde cijfers in een andere volgorde: eerst de
bets met prijs en tijd, dan wat de gebruiker zelf moet beslissen, dan de dekking, dan het
logboek, dan een woordenlijst.

    python3 scripts/report.py --run a --date 2026-08-09

Structurele data komt automatisch uit `data/picks.jsonl` en `data/run-state/`. De leesbare tekst
per run komt uit een prosebestand, `runs/<datum>-run-<id>.prose.json`; ontbreekt dat, dan levert
het script een pagina zonder de verhalende stukken en zegt het dat erbij. Werkt zo voor Run A en
Run B: de competitielijst komt uit het voortgangsbestand, niet uit dit script.

Alleen de standaardbibliotheek.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from zoneinfo import ZoneInfo
from datetime import date, datetime
from pathlib import Path

import ledger

ROOT = Path(__file__).resolve().parent.parent
RUNS_DIR = ROOT / "runs"
STATE_DIR = ROOT / "data" / "run-state"

DISCLAIMER = ("Beslissingsondersteuning, geen winnend systeem. "
              "Na de bookmakermarge is de verwachtingswaarde negatief.")

MONTHS = ["januari", "februari", "maart", "april", "mei", "juni",
          "juli", "augustus", "september", "oktober", "november", "december"]
DAYS = ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag"]

STATUS_CHIP = {
    "GEANALYSEERD": ("ok", "geanalyseerd"),
    "GEEN WEDSTRIJD": ("none", "geen wedstrijd"),
    "BUITEN DATADEKKING": ("gap", "geen cijfers"),
    "AFGEKAPT": ("gap", "afgekapt"),
    # Toegevoegd 7 dec 2026. Deze status bestaat sinds 18 nov 2026 (§5, de zes bekers in de
    # eerste seizoenshelft) maar stond hier niet, dus viel hij door de `.get(...)`-terugval heen
    # en kwam `BUITEN DE RUNLIJST` in kapitalen op de pagina te staan — precies dezelfde stille
    # vorm van jargon als de vijf poortnamen op 27 nov. De status zelf verandert NIET: §5 eist
    # die naam in de dekkingstabel van het runrapport.
    "BUITEN DE RUNLIJST": ("none", "niet op mijn lijst vandaag"),
}

GLOSSARY = [
    ("Koers / odds",
     "Wat je terugkrijgt per ingezette euro als je wint. Koers 2.48 betekent: 1 euro inzet "
     "levert 2,48 euro terug, dus 1,48 winst."),
    ("Kans van de bookmaker",
     "De koers omgerekend naar een percentage. Koers 2.48 komt neer op 40,3% — zo vaak moet het "
     "gebeuren voordat die prijs eerlijk is. <em>In de repo heet dit “implied prob”.</em>"),
    ("Voordeel in procentpunten",
     "Het verschil tussen mijn schatting en die van de bookmaker. Zeg ik 48,2% en hij 40,3%, dan "
     "is dat +7,9. Mijn lat ligt op 8 — 16 als de cijfers zwakker zijn — maar die lat snijdt "
     "sinds 20 september aan het eind: staan er meer kandidaten boven dan er plekken in de lijst "
     "zijn, dan is de lat de grens; staan er minder, dan vult de rangorde de lijst en is de lat "
     "een waarschuwing. Een bet onder de lat kan er dus staan, en dan zegt het risico erbij hoe "
     "hij gelezen hoort te worden. <em>In de repo: “edge_pp”, §5b.</em>"),
    ("Kansenkwaliteit (xG)",
     "Hoeveel doelpunten een ploeg had “moeten” maken op basis van de kwaliteit van hun kansen. "
     "Betrouwbaarder dan de echte score, omdat geluk er grotendeels uit is."),
    ("De robuustheidstoets",
     "Elke bet wordt zes keer doorgerekend met andere instellingen. Blijft het voordeel alleen "
     "bestaan bij één toevallige instelling, dan is het een rekenartefact en gaat de bet eruit."),
    ("De tweede methode",
     "Naast het xG-model rekent een tweede berekening dezelfde wedstrijd door op wat de ploegen "
     "thuis en uit werkelijk scoorden. Alleen wat beide methodes bevestigen wordt gepubliceerd."),
    ("Marge eruit rekenen",
     "Elke bookmaker rekent zijn winst in de koersen. Om eerlijk te vergelijken gaat die marge er "
     "eerst uit — anders lijkt elke bet slecht. <em>In de repo: “de-viggen”.</em>"),
    ("Volledig / beperkt / geen data",
     "Hoeveel er bekend is over een wedstrijd. Bij “geen data” — meestal een net gepromoveerde "
     "club zonder historie — komt er per definitie geen bet, hoe mooi de koers ook is."),
    ("De kalibratiescore",
     "Meet of iemands percentages op de lange duur kloppen. Lager is beter. Het punt is de "
     "vergelijking: is die van mij lager dan die van de bookmaker, dan voegt de analyse iets toe."),
]


def esc(value) -> str:
    return html.escape(str(value), quote=True)


_INLINE_TAGS = ("b", "strong", "i", "em")
_VOID_TAGS = ("br",)


def inline(value) -> str:
    """Escape, maar laat een handvol nadruk-tags staan.

    De prosevelden worden door de run zelf geschreven en `verdict`, `coverage_notes` en
    `finding.paragraphs` gaan al ongeëscaped de pagina op — daar wérkt `<b>` dus. `bets.*.why`
    en de risicozin liepen tot 5 sep 2026 wél door `esc()`, met als gevolg dat een `<b>` daar
    letterlijk als tekst op de pagina kwam te staan. Dat gebeurde voor het eerst zichtbaar op
    4 sep (één keer) en op 5 sep bij zes van de zes bets.

    Volledig ongeëscaped doorlaten zou het verschil met de andere velden wegnemen maar ook alle
    controle; deze functie escapet daarom eerst alles en zet daarna alleen de nadruk-tags terug.

    **`todo.detail` liep hier tot 16 sep 2026 niet doorheen** — die docstring beweerde het wél,
    maar `render_todo` gebruikte `esc()`. Exact dezelfde fout als bij `bets.*.why` op 5 sep, in
    het veld dat de gebruiker moet aanzetten tot een besluit: de opsomming van keuzes in de
    openstaande actie van 16 sep kwam als een blok met letterlijke `<b>` en `<br>` op de pagina.
    Daarom hoort `br` sinds vandaag ook bij de toegestane tags: een actie met drie opties heeft
    een regelafbreking nodig, en alinea's zoals bij `finding.paragraphs` bestaan hier niet.
    """
    out = esc(value)
    for tag in _INLINE_TAGS:
        out = out.replace(f"&lt;{tag}&gt;", f"<{tag}>").replace(f"&lt;/{tag}&gt;", f"</{tag}>")
    for tag in _VOID_TAGS:
        for written in (f"&lt;{tag}&gt;", f"&lt;{tag}/&gt;", f"&lt;{tag} /&gt;"):
            out = out.replace(written, f"<{tag}>")
    return out


def _emphasis(escaped: str) -> str:
    """`**vet**` en `*cursief*` omzetten in tags, op al geëscapete tekst.

    De prosevelden gebruikten tot 18 nov 2026 letterlijke `<b>`-tags, en die blijven werken
    (`inline` zet ze terug). Markdown deed het **niet** — `**zo**` kwam letterlijk met sterretjes
    op de pagina, en dat is op 18 nov in het dagrapport van Run A ook echt gebeurd. Nu werken
    beide vormen.
    """
    out = re.sub(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", r"<strong>\1</strong>", escaped, flags=re.S)
    out = re.sub(r"(?<![\*\w])\*(?=\S)([^*\n]+?)(?<=\S)\*(?!\*)", r"<em>\1</em>", out)
    return out


def prose_blocks(value, *, kop: str = "h5") -> str:
    """Een prosetekst als blokken: alinea's op een witregel, `##` als kopje.

    **Waarom dit op 18 nov 2026 nodig bleek, en dit is een echte fout en geen opmaakwens.** Elk
    prosetekstveld ging tot vandaag door `inline()` en daarna in één `<p class="prose">`. Een
    witregel in de prose werd in HTML gewone witruimte, dus **elke voorbeschouwing sinds 17
    oktober is als één ononderbroken blok op de pagina gekomen** — ongeacht hoe zorgvuldig hij in
    alinea's was geschreven. Nagemeten op het dagrapport van Run C van 17 november: de prose had
    zes alinea's, de pagina precies één `<p>`. Dat is letterlijk de "grote lap tekst" waar de
    gebruiker op 18 november over viel, en de oorzaak zat dus in de renderer en niet in de tekst.

    Daar komt bij dat markdown-nadruk nooit werkte (zie `_emphasis`): de `**`-tekens kwamen
    letterlijk op de pagina.

    Wat deze functie doet, in deze volgorde: escapen met `inline()` (dus de toegestane
    `<b>`/`<br>`-tags blijven werken), dan `**vet**` en `*cursief*` omzetten, dan splitsen op
    witregels. Een blok dat met `##` tot `######` begint wordt een kopje — dat is wat §6c sinds
    18 nov 2026 van een voorbeschouwing vraagt. Een blok dat in zijn geheel cursief is, krijgt de
    klasse `slot`, want dat is de verantwoordingsregel aan het eind (§6c punt 6).
    """
    tekst = str(value or "").strip()
    if not tekst:
        return ""
    uit = []
    for blok in re.split(r"\n\s*\n", tekst):
        blok = blok.strip()
        if not blok:
            continue
        m = re.match(r"^(#{2,6})\s+(.*)$", blok, flags=re.S)
        if m:
            uit.append(f'<{kop} class="prose-kop">{_emphasis(inline(m.group(2).strip()))}</{kop}>')
            continue
        body = _emphasis(inline(blok))
        slot = ' slot' if re.fullmatch(r"<em>.*</em>", body, flags=re.S) else ""
        uit.append(f'<p class="prose{slot}">{body}</p>')
    return "\n      ".join(uit)


def nl_date(day: date) -> str:
    return f"{DAYS[day.weekday()]} {day.day} {MONTHS[day.month - 1]} {day.year}"


def pct(value: float, digits: int = 1) -> str:
    return f"{value * 100:.{digits}f}".replace(".", ",") + "%"


def signed(value: float, digits: int = 1) -> str:
    return f"{value:+.{digits}f}".replace(".", ",")


def kickoff_time(pick: dict) -> str:
    try:
        moment = datetime.fromisoformat(pick["kickoff"].replace("Z", "+00:00"))
        if moment.tzinfo is not None:
            moment = moment.astimezone(ZoneInfo("Europe/Amsterdam"))
        return moment.strftime("%H:%M")
    except (ValueError, KeyError):
        return "tijd onbekend"


def short_competition(name: str, labels: dict) -> str:
    if name in labels:
        return labels[name]
    return name.split(" (")[0]


def exchange_note(pick: dict) -> str:
    """De bruto koers erbij zetten als de beste prijs van een BEURS komt (§5).

    Toegevoegd 28 nov 2026 (Run B), en het is een reparatie van een stille omissie. §5 eist bij een
    beurskoers met zoveel woorden dat BEIDE getallen in het rapport staan: *"de gebruiker ziet op de
    site de koers ervóór, en zonder die twee naast elkaar klopt het rapport niet met wat hij op zijn
    scherm heeft."* `edge_pp` en `selection_score` rekenen met de koers ná commissie
    (`oddsapi.net_price`), dus dat is ook de koers die in `picks.jsonl` staat en die het bet-blok
    afdrukt.

    De regel hierboven knipte `odds_source` af op " (" en gooide daarmee precies het deel weg waar
    de beurs en de bruto koers in staan. Gevolg: het dagrapport van Run B van 28 november drukte
    1,73 af voor Bodø/Glimt – KFUM terwijl Matchbook 1,74 op het bord had, zonder ergens te melden
    dat er commissie van de nettowinst af gaat. Dat is dezelfde stille faalvorm als `settled_note`
    (27 sep) en `calibration.py settle` (30 sep): het rapport slaagt, de pagina is compleet, en toch
    staat er iets anders dan de gebruiker op zijn scherm ziet. Nagekeken op de dagrapporten van
    27 november, waar dezelfde omissie een Matchbook-koers van Real Salt Lake – Vancouver raakte;
    die pagina's worden NIET opnieuw gerenderd (§6c, 7 nov 2026).

    Er wordt niets herrekend: dit is uitsluitend wat er op de pagina komt te staan.
    """
    bron = str(pick.get("odds_source") or "")
    if "beurs" not in bron.lower():
        return ""
    detail = bron.split("(", 1)[1].rsplit(")", 1)[0] if "(" in bron else bron
    return f'<span class="book exchange">{esc(detail)}</span>'


RISK_LEVELS = {"low": "low", "laag": "low",
               "med": "med", "medium": "med", "gemiddeld": "med", "mid": "med",
               "high": "high", "hoog": "high"}


def normalise_risk(level: str, pick: dict) -> str:
    """Breng een risk_level uit een prosebestand terug tot low/med/high.

    Nodig sinds 22 aug 2026: Run A schreef "med" en Run B "medium" voor hetzelfde niveau. Dat
    bleef onopgemerkt zolang de waarde alleen als CSS-klasse werd gebruikt — een onbekende klasse
    geeft geen fout, alleen een chip zonder kleur. Zodra er ook een label uit moest komen, klapte
    het rapport eruit. Een onbekende waarde valt hier terug op de kans in plaats van te falen.
    """
    return RISK_LEVELS.get(str(level).strip().lower(),
                           "high" if pick["my_prob"] < 0.35 else "med")


def risk_class(pick: dict, prose: dict) -> tuple[str, str]:
    """(css-klasse, zin). Prosebestand wint; anders afgeleid van de kans."""
    given = prose.get("risk")
    if given:
        return normalise_risk(prose.get("risk_level", ""), pick), given
    if pick["my_prob"] >= 0.45:
        return "med", "Middelmatig risico — kans rond de helft, geen gok op een stunt"
    if pick["my_prob"] >= 0.30:
        return "med", f"Verhoogd risico — dit lukt ongeveer {pick['my_prob'] * 100:.0f} keer per 100"
    return "high", (f"Hoog risico — dit lukt ongeveer {pick['my_prob'] * 100:.0f} keer per 100, "
                    "en de markt is het stevig oneens")


def max_shortlist(day: date) -> int:
    """`MAX_SHORTLIST` uit _shared-rules.md §0 — 2 op ma-do, 3 op vr, 5 op za, 4 op zo.

    **Uit `ranking` gehaald en hier niet meer uitgeschreven, om precies de reden die
    `max_deep_analyses` hieronder beschrijft.** Tot 18 nov 2026 stond hier een eigen kopie
    (`5 if day.weekday() >= 4 else 3`), en dat was al die tijd een tweede plek waar dezelfde
    parameter stond. Toen de gebruiker de lijstlengte op 18 nov per weekdag liet splitsen — 2 op
    ma-do, 3 op vrijdag, 5 op zaterdag, 4 op zondag — zou die kopie op de oude verhouding zijn
    blijven staan en zou elk dagrapport een andere lijst hebben getoond dan de run zelf had
    gepubliceerd. Dat is dezelfde stille afwijking als de cap van 30/35 in september, en nu op de
    enige manier opgelost die niet opnieuw uiteen kan lopen: er is één bron.
    """
    from ranking import max_shortlist as _cap
    return _cap(day)


def max_deep_analyses(day: date) -> int:
    """40 op ma-do, 55 op vr-zo — `MAX_DEEP_ANALYSES` uit _shared-rules.md §0.

    Dit getal wordt hier NIET meer uitgeschreven maar uit `ranking` gehaald, en dat is een
    correctie van 18 sep 2026. De waarde is op 5 september van 30/35 naar 40/55 gegaan (§0), en
    deze functie bleef op 30/35 staan — met als gevolg dat elk dagrapport sindsdien onderaan de
    dekkingstabel een cap noemde die niet de cap was waarmee gerekend is. Dat is precies het
    soort stille afwijking dat §6c wil voorkomen: twee rapporten van dezelfde run die
    verschillende getallen tonen. Een tweede plek waar hetzelfde getal staat, loopt vroeg of
    laat uiteen; daarom nu uit de bron.
    """
    from ranking import max_deep_analyses as _cap
    return _cap(day)


def selection_score(pick: dict) -> float:
    """edge_pp x my_prob x (FULL 1.0 | LIGHT 0.5) — dezelfde formule als model.selection_score.

    Hier opnieuw uitgeschreven in plaats van geimporteerd, omdat dit script alleen uit
    picks.jsonl leest en niet uit de rekenkern; de velden die de formule nodig heeft staan
    allemaal in de pick zelf.
    """
    weight = 1.0 if pick.get("data_tier") == "FULL" else 0.5
    return pick["edge_pp"] * pick["my_prob"] * weight


def rank_picks(picks: list[dict], day: date) -> tuple[list[dict], list[dict]]:
    """(topselectie, rest), gesorteerd op selection_score.

    Bestaansreden (22 aug 2026, op verzoek van de gebruiker). §5 schrijft een topselectie voor en
    `picks.jsonl` heeft er een `shortlisted`-veld voor, maar deze pagina deed er niets mee: alle
    bets stonden ongeordend onder elkaar. Op een dag met dertien bets is dat precies de vraag die
    onbeantwoord blijft — welke zou ik nou spelen. De rangschikking is die van §5 en §1, zodat de
    volgorde hier niet kan afwijken van die in het markdown-runrapport.

    Het opgeslagen `shortlisted`-veld is leidend, want dat is het besluit van de run zelf
    (inclusief `MAX_LIGHT_IN_SHORTLIST`). Staat het nergens aan — oudere runs — dan valt dit
    terug op de bovenste `max_shortlist(day)` op score.
    """
    order = sorted(picks, key=selection_score, reverse=True)
    flagged = [p for p in order if p.get("shortlisted")]
    if not flagged:
        flagged = order[:max_shortlist(day)]
    rest = [p for p in order if p not in flagged]
    return flagged, rest


def ledger_summary(picks: list[dict]) -> dict:
    settled = [p for p in picks if p.get("result") in ("won", "lost")]
    won = [p for p in settled if p["result"] == "won"]
    profit = sum(ledger.pick_units(p) for p in settled)
    own = ledger.brier([(p["my_prob"], 1 if p["result"] == "won" else 0) for p in settled])
    market = ledger.brier([(p["implied_prob"], 1 if p["result"] == "won" else 0) for p in settled])
    void = sum(1 for p in picks if p.get("result") == "void")
    return {"settled": len(settled), "won": len(won), "lost": len(settled) - len(won), "void": void,
            "profit": profit,
            "brier_own": own, "brier_market": market}


# --------------------------------------------------------------------------- rendering

def find_match(state: dict, pick: dict) -> dict | None:
    for comp in normalise_competitions(state).values():
        for m in comp.get("matches") or []:
            if isinstance(m, dict) and m.get("home") == pick["home"] and m.get("away") == pick["away"]:
                return m
    return None


def money(value) -> str:
    if not value:
        return "€ 0"
    return f"€ {value / 1e6:.1f} mln".replace(".", ",")


def render_context(match: dict | None, pick: dict) -> str:
    """De context die de run over deze wedstrijd heeft opgehaald, uit data/run-state/.

    Toegevoegd 24 sep 2026 op verzoek van de gebruiker: de bets noemden de kans maar niet wát er
    over de wedstrijd bekend was (uitvallers, selectiewaarde, vorm, rust, stadion). Uit de
    run-state en niet uit de prose, zodat het er ook staat als de prose het vergeet.
    """
    if not match:
        return ""
    ctx = match.get("context") or {}
    rows = []
    rating = match.get("landenrating") or {}
    value_txt = match.get("selectiewaarde") or {}
    for side in ("home", "away"):
        t = ctx.get(side) or {}
        name = t.get("name") or match.get(side) or side
        parts = []
        if side in rating:
            parts.append("landenrating op " + esc(rating[side].split(": ", 1)[-1]))
        if side in value_txt:
            parts.append("selectie " + esc(value_txt[side].split(": ", 1)[-1]))
        elif t.get("squad_value"):
            parts.append(f"selectiewaarde {money(t['squad_value'])}")
        names = t.get("out_names") or []
        if names:
            share = t.get("out_share")
            if share is None and t.get("squad_value"):
                share = (t.get("out_value") or 0) / ((t.get("squad_value") or 0) + (t.get("out_value") or 0))
            share_txt = f", {pct(share)} van de waarde" if share is not None else ""
            names = [n.replace("(injury, ", "(blessure, ").replace("(suspension, ", "(schorsing, ")
                     for n in names]
            parts.append(f"mist {len(names)} ({money(t.get('out_value'))}{share_txt}): "
                         + esc("; ".join(names)))
        elif t.get("out_count") == 0 or "out_names" in t:
            parts.append("geen uitvallers bekend")
        if t.get("form"):
            parts.append(f"vorm {esc(t['form'])} ({t.get('form_points', '?')} pt uit {t.get('form_matches', '?')})")
        if t.get("rest_days") is not None and ctx.get("poort7_rust_meetbaar") is not False:
            parts.append(f"{t['rest_days']:.1f} dagen rust".replace(".", ","))
        rows.append(f'<div class="ctx-row"><dt>{esc(name)}</dt><dd>{" · ".join(parts) or "niets opgehaald"}</dd></div>')
    extra = []
    venue = ctx.get("venue") or match.get("venue")
    if isinstance(venue, dict) and (venue.get("note") or venue.get("stadium")):
        extra.append(("Stadion", esc(venue.get("note") or venue.get("stadium"))
                      + (" — <b>verplaatst</b>" if venue.get("relocated") else "")))
    if ctx.get("lineup_type"):
        lineup = {"predicted": "verwacht", "confirmed": "bevestigd", "standard": "standaard"}
        extra.append(("Opstelling", esc(lineup.get(ctx["lineup_type"], ctx["lineup_type"]))))
    if ctx.get("poort7_rust_meetbaar") is False:
        extra.append(("Rust", "niet meetbaar op interlands (de bron telt sinds de vorige interland)"))
    cand = next((c for c in match.get("all_candidates") or []
                 if c.get("market") == pick["market"] and abs((c.get("odds") or 0) - pick["odds"]) < 0.01), None)
    if cand and cand.get("context_reason"):
        extra.append(("Contextcontrole", esc(cand["context_reason"])))
    rows += [f'<div class="ctx-row"><dt>{k}</dt><dd>{v}</dd></div>' for k, v in extra]
    # Geen eigen <h4> meer: dit blok staat sinds 8 nov 2026 onder het gezamenlijke kopje
    # "Hoe de ploegen er nu voor staan", samen met het weekoverzicht. Zie `render_bets` en
    # §6c, "Geen tussenkopjes en minder AI-tells" — op besluit van de gebruiker samengevoegd.
    return f'<dl class="ctx">{"".join(rows)}</dl>'


def render_marketform(match: dict | None, pick: dict) -> str:
    """Hoe vaak deze markt eerder opging, uit het `marktvorm`-blok in data/run-state/.

    Toegevoegd 17 okt 2026 op verzoek van de gebruiker: de bets noemden de doelverwachting van
    het model en de vorm als `WWDLW`, maar nooit hoe vaak er werkelijk boven een lijn werd
    gescoord of hoe vaak beide ploegen scoorden. Het model rekent met gemiddelden en een
    gemiddelde zegt niets over de verdeling — juist de grootheid waarvan §6g heeft gemeten dat
    het model haar fout heeft.

    Deze telling gaat NIET in `my_prob` (§2, §4: geen verzonnen gewicht). Ze staat ernaast, en
    waar ze de bet tegenspreekt hoort dat zichtbaar te zijn in plaats van weggelaten.
    """
    if not match:
        return ""
    mv = match.get("marktvorm") or {}
    teams = mv.get("teams") or {}
    if not teams:
        return ""

    # Op welke lijn tellen we? Die van de bet zelf, zodat de telling de bet beantwoordt en niet
    # een naburige markt. Een hele lijn (Over 3) vraagt "4 of meer", en dat is dezelfde telling
    # als 3.5, want marketform telt strikt groter dan de lijn.
    # Op welke lijn tellen we? Die van de bet zelf. Een KWARTLIJN (2.75, 3.25) is in werkelijkheid
    # twee halve bets op de twee omliggende lijnen, dus daar telt de helft die VOLLEDIG moet
    # winnen — bij Under 2.75 is dat "onder 2.5", want op precies 3 doelpunten gaat de ene helft
    # verloren en komt de andere terug. Uitwijken naar de naaste lijn zou een andere bet
    # beschrijven dan er gespeeld wordt, en dat is precies de fout die dit blok moet voorkomen.
    lijn, onder, kwart = None, False, False
    if pick.get("market") == "Over/Under":
        m = re.search(r"(\d+(?:[.,]\d+)?)", pick.get("selection") or "")
        onder = (pick.get("selection") or "").lower().startswith("under")
        if m:
            ruw = float(m.group(1).replace(",", "."))
            rest = round(ruw % 1, 2)
            kwart = rest in (0.25, 0.75)
            if kwart:
                # de strengste helft: bij Under naar beneden, bij Over naar boven
                lijn = ruw - 0.25 if onder else ruw + 0.25
            else:
                lijn = ruw
    beschikbaar = {float(x) for x in (mv.get("lines") or [])}
    if lijn is not None and lijn not in beschikbaar:
        lijn = min(beschikbaar, key=lambda x: abs(x - lijn)) if beschikbaar else None
    btts_markt = pick.get("market") == "BTTS"

    SCOPES = (("lopend_recent", "laatste 5"), ("lopend", "dit seizoen"),
              ("lopend_kant", None), ("vorig", "vorig seizoen"))
    rows = []
    for side in ("home", "away"):
        t = teams.get(side) or {}
        naam = t.get("team") or side
        parts = []
        for sleutel, label in SCOPES:
            d = t.get(sleutel) or {}
            if label is None:
                label = "thuis dit seizoen" if side == "home" else "uit dit seizoen"
            if not d.get("found", True):
                parts.append(f"{label}: speelde deze divisie niet")
                continue
            n = d.get("n") or 0
            if not n:
                continue
            stuk = []
            if lijn is not None:
                kant = (d.get("under") if onder else d.get("over")) or {}
                aantal = kant.get(str(lijn))
                if aantal is None:
                    # Een blok van vóór 17 okt 2026 heeft alleen `over`; dan is "onder" niet
                    # exact te geven (de push zou meetellen), dus liever niets dan bijna goed.
                    boven = (d.get("over") or {}).get(str(lijn))
                    aantal = None if (onder or boven is None) else boven
                if aantal is not None:
                    lijn_nl = f"{lijn:g}".replace(".", ",")
                    woord = f"onder {lijn_nl}" if onder else f"boven {lijn_nl}"
                    stuk.append(f"{woord} in {aantal}/{n}")
                    p_push = (d.get("push") or {}).get(str(lijn)) or 0
                    if p_push:
                        stuk.append(f"precies {lijn_nl} in {p_push} (inzet terug)")
            if btts_markt or lijn is None:
                stuk.append(f"beide scoorden {d.get('btts', 0)}/{n}")
            gpm = d.get("goals_per_match")
            if gpm is not None:
                stuk.append("gem. " + f"{gpm:.2f}".replace(".", ","))
            if stuk:
                parts.append(f"{label}: " + ", ".join(stuk))
        rows.append(f'<div class="ctx-row"><dt>{esc(naam)}</dt>'
                    f'<dd>{esc(" · ".join(parts)) or "niets te tellen"}</dd></div>')

    # "hierboven" stond hier tot 8 nov 2026 en wees de verkeerde kant op: de vorm-reeks (WWDLW)
    # zit in het contextblok, en dat werd ná dit blok gerenderd. Sinds de samenvoeging staat het
    # een kopje lager, dus "hieronder" — en nu klopt het ook.
    noot = ("Geteld over de afgelopen competitieduels, dus zonder beker- en Europese wedstrijden "
            "— daarom kan dit afwijken van de vorm-reeks hieronder. Deze cijfers staan náást mijn "
            "berekening en zitten er niet in verwerkt.")
    if kwart and lijn is not None:
        noot += (f" Deze weddenschap staat op een kwartlijn, die in twee halve weddenschappen "
                 f"splitst; geteld is de helft die vólledig moet winnen "
                 f"({'onder' if onder else 'boven'} {f'{lijn:g}'.replace('.', ',')}).")
    return (f'<dl class="ctx">{"".join(rows)}</dl>'
            f'\n      <p class="prose micro">{noot}</p>')


def _dag_nl(iso: str, *, jaar: bool = False) -> str:
    """"zaterdag 17 oktober" uit "2026-10-17", voor een leesbare agendaregel.

    `jaar=True` zet het jaartal erbij, en dat is bij de onderlinge duels VERPLICHT: zonder jaar
    leest "vrijdag 17 oktober" als deze week, terwijl het de ontmoeting van 2025 was — pal naast
    het blok "De week eromheen", waar de data wél van deze week zijn. Precies het soort
    verwarring dat een voorbeschouwing onbetrouwbaar maakt zonder dat er iets fout staat.
    """
    DAGEN = ("maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag")
    MAAND = ("januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus",
             "september", "oktober", "november", "december")
    try:
        d = date.fromisoformat(iso)
    except (TypeError, ValueError):
        return iso or ""
    staart = f" {d.year}" if jaar else ""
    return f"{DAGEN[d.weekday()]} {d.day} {MAAND[d.month - 1]}{staart}"


def render_h2h(match: dict | None) -> str:
    """De onderlinge duels met uitslag, uit het `voorbeschouwing`-blok in data/run-state/.

    Toegevoegd 17 okt 2026: de voorbeschouwing van §6c leunt hierop, en een blok dat `report.py`
    zelf rendert staat er ook als de prose het vergeet — dezelfde constructie als het contextblok
    (24 sep) en de marktvorm-telling (17 okt).
    """
    vb = (match or {}).get("voorbeschouwing") or {}
    h = vb.get("h2h") or {}
    duels = h.get("duels") or []
    if not duels:
        return ""
    rijen = []
    for d in duels[:5]:
        tot = d.get("total")
        extra = f" · {tot} doelp." if tot is not None else ""
        btts = " · beide scoorden" if d.get("btts") else ""
        rijen.append(f'<div class="ctx-row"><dt>{esc(_dag_nl(d.get("date", ""), jaar=True))}</dt>'
                     f'<dd>{esc(d.get("home", ""))} <strong>{esc(d.get("score", ""))}</strong> '
                     f'{esc(d.get("away", ""))}{esc(extra)}{esc(btts)}</dd></div>')
    sam = h.get("samenvatting") or {}
    staart = ""
    if sam:
        staart = (f'<p class="prose micro">Over deze {sam["n"]} duels: gemiddeld '
                  f'{str(sam["doelpunten_per_duel"]).replace(".", ",")} doelpunten, en in '
                  f'{sam["btts"]} van de {sam["n"]} scoorden beide ploegen.</p>')
    return f'<dl class="ctx">{"".join(rijen)}</dl>\n      {staart}'


def render_week(match: dict | None) -> str:
    """Wat beide ploegen vóór en ná dit duel spelen, met de Europese duels gemarkeerd.

    Dit is de "randzaak" waar een voorbeschouwing op draait en die uit rustdagen alleen niet te
    zien is: dat een ploeg woensdag in Manchester stond en dinsdag Barcelona ontvangt, maakt een
    zaterdagmiddag om kwart over vijf een andere wedstrijd.
    """
    vb = (match or {}).get("voorbeschouwing") or {}
    week = vb.get("week") or {}
    rijen = []
    for side in ("home", "away"):
        blok = week.get(side) or {}
        naam = (((match or {}).get("context") or {}).get(side) or {}).get("name") \
            or (match or {}).get(side) or side
        stukken = []
        for r in (blok.get("ervoor") or [])[-2:]:
            tegen = r["away"] if r.get("thuis") else r["home"]
            waar = "thuis" if r.get("thuis") else "uit"
            uitslag = (f" ({r['score'].replace(' ', '').replace('-', '–')})"
                       if r.get("score") else "")
            vlag = " 🇪🇺" if r.get("europees") else ""
            stukken.append(f"{_dag_nl(r['date'])} {waar} tegen {esc(tegen)}{esc(uitslag)}"
                           f"{vlag} — {esc(r.get('competition', ''))}")
        for r in (blok.get("erna") or [])[:2]:
            tegen = r["away"] if r.get("thuis") else r["home"]
            waar = "thuis" if r.get("thuis") else "uit"
            vlag = " 🇪🇺" if r.get("europees") else ""
            stukken.append(f"dan {_dag_nl(r['date'])} {waar} tegen {esc(tegen)}{vlag} — "
                           f"{esc(r.get('competition', ''))}")
        if stukken:
            rijen.append(f'<div class="ctx-row"><dt>{esc(naam)}</dt>'
                         f'<dd>{" · ".join(stukken)}</dd></div>')
    if not rijen:
        return ""
    return (f'<dl class="ctx">{"".join(rijen)}</dl>'
            f'\n      <p class="prose micro">🇪🇺 = Europees duel. Twee wedstrijden ervoor en twee '
            f'erna, voor zover de kalender ze geeft.</p>')


def bet_data(match: dict | None, pick: dict) -> str:
    """De vier gegevensblokken onder een bet, samengevoegd onder TWEE kopjes (8 nov 2026).

    **Op besluit van de gebruiker.** Tot 7 november had elke bet er vijf: `Voorbeschouwing`,
    `Onderling`, `Hoe vaak dit eerder gebeurde`, `De week eromheen` en `Context die is
    meegewogen`. Op vijf bets zijn dat 25 kopjes, en de gebruiker las dat — terecht — als een
    formulier: dezelfde feiten kwamen twee keer langs, eerst als verhaal in de voorbeschouwing en
    daarna als gelabeld blok eronder. Zijn opdracht van 7 november was "samenvoegen".

    Wat hier NIET is gebeurd, en dat is het hele punt van de constructie: er is geen enkel
    gegeven weggehaald. §4 eist het frequentieblok *"automatisch, uit de run-state en niet uit de
    prose, zodat het er ook staat als de prose het vergeet"* en §6c eist het contextblok op
    dezelfde grond. Die eis is ongewijzigd; alleen het aantal opschriften erboven gaat van vijf
    naar twee.

    **Waarom twee en niet één.** De vier blokken beantwoorden twee verschillende vragen, en die
    scheiding is de enige die een lezer werkelijk helpt:

    * *Wat er eerder gebeurde* — de onderlinge duels en hoe vaak deze markt eerder opging.
      Historie, over seizoenen heen.
    * *Hoe de ploegen er nu voor staan* — het weekprogramma, de uitvallers, de vorm, de rust en
      het stadion. De stand van vandaag.

    Alles onder één kopje zetten zou die twee door elkaar husselen, en dan staat de uitslag van
    2023 tussen de blessures van deze week. `Voorbeschouwing` is helemaal vervallen: de kop van
    het bet-blok noemt de wedstrijd al, dus dat opschrift voegde niets toe.
    """
    groepen = (
        ("Wat er eerder gebeurde", (render_h2h(match), render_marketform(match, pick))),
        ("Hoe de ploegen er nu voor staan", (render_week(match), render_context(match, pick))),
    )
    uit = []
    for kop, delen in groepen:
        body = "\n      ".join(d for d in delen if d and d.strip())
        if body:
            uit.append(f"<h4>{kop}</h4>\n      {body}")
    return "\n      ".join(uit)


def render_bets(picks: list[dict], prose: dict, labels: dict, state: dict | None = None) -> str:
    if not picks:
        # `no_bets_note` in het prosebestand overschrijft de vaste tekst hieronder.
        #
        # Aanleiding, 2 dec 2026 (Run A). Die vaste tekst zegt "geen enkele wedstrijd haalde alle
        # drempels", en dat is de gewone reden voor nul bets: er is gerekend en er kwam niets
        # door. Op een dag dat de kansbron is omgevallen is er NIETS gerekend, en dan is die zin
        # onwaar over de eigen run — dezelfde soort onware mededeling als `resumed_count` vóór
        # 16 okt 2026. Hem rechtzetten door de pagina over te typen mag niet (§6c verbiedt dat
        # met zoveel woorden), dus hoort de uitzondering hier te staan en niet in het rapport.
        eigen = (prose.get("_run") or {}).get("no_bets_note") or prose.get("no_bets_note")
        if isinstance(eigen, str) and eigen.strip():
            return (f'<div class="callout"><p class="prose"><strong>Geen bets vandaag.</strong> '
                    f'{esc(eigen.strip())}</p></div>')
        return ('<div class="callout"><p class="prose"><strong>Geen bets vandaag.</strong> '
                'Geen enkele wedstrijd haalde alle drempels. Dat is een geldige uitkomst, geen '
                'mislukte run — de lijst wordt niet aangevuld om hem voller te laten lijken.</p>'
                '</div>')
    blocks = []
    for pick in picks:
        text = prose.get(pick["id"], {})
        level, sentence = risk_class(pick, text)
        # 17 okt 2026: `why` is sinds die datum een VOORBESCHOUWING en geen rekenverslag (§6c).
        # `preview` mag als eigen sleutel worden geschreven; `why` blijft werken, want tientallen
        # oudere prosebestanden gebruiken hem en die pagina's moeten blijven renderen.
        why = text.get("preview") or text.get("why") or (
            "Voorbeschouwing niet in het prosebestand gezet; de feiten over dit duel staan in de "
            "blokken hieronder en de rekenkundige verantwoording in het markdown-runrapport.")
        blocks.append(f'''<div class="bet">
    <div class="bet-top">
      <div class="bet-id">
        <span class="bet-meta">{esc(short_competition(pick["competition"], labels))} · aftrap {esc(kickoff_time(pick))}</span>
        <span class="bet-match">{esc(pick["home"])} – {esc(pick["away"])}</span>
        <span class="bet-pick">{esc(pick["selection"])}</span>
      </div>
      <div class="price">
        <span class="odds num">{pick["odds"]:.2f}</span>
        <span class="book">bij {esc(text.get("book") or pick["odds_source"].split(" (")[0])}</span>
        {exchange_note(pick)}
      </div>
    </div>
    <div class="probrow">
      <div class="prob"><span class="l">De bookmaker zegt</span><span class="v num">{pct(pick["implied_prob"])}</span></div>
      <div class="prob"><span class="l">Ik schat</span><span class="v num">{pct(pick["my_prob"])}</span></div>
      <div class="prob hl"><span class="l">Verschil in mijn voordeel</span><span class="v num">{signed(pick["edge_pp"])}</span></div>
    </div>
    <div class="why">
      {prose_blocks(why)}
      {bet_data(find_match(state or {}, pick), pick)}
      <span class="risk"><span class="dot {level}"></span>{inline(sentence)}</span>
    </div>
  </div>''')
    return "\n".join(blocks)


def normalise_competitions(state: dict) -> dict:
    """Maak van elke competitiewaarde een dict, ook als een run er een platte string van maakte.

    `progress.mark()` documenteert {"status": ..., "matches": [...]}, maar Run B van 10 aug 2026
    schreef "GEANALYSEERD (FULL, 2 van 2; 0 bets - ...)" als kale string. Dit script klapte daar
    op stuk, en een rapportgenerator die omvalt op de invoer van een andere run is zelf het
    probleem: de status staat vooraan, de rest is toelichting, dus dat is prima te lezen.
    """
    out = {}
    for name, value in state.get("competitions", {}).items():
        if isinstance(value, dict):
            out[name] = value
            continue
        text = str(value)
        status = next((s for s in ("GEANALYSEERD", "BUITEN DATADEKKING", "AFGEKAPT",
                                    "GEEN WEDSTRIJD") if text.startswith(s)), text)
        note = text[len(status):].strip(" ()") or None
        out[name] = {"status": status, "matches": [], **({"note": note} if note else {})}
    return out


def render_toplists(state: dict, labels: dict, day: date) -> str:
    """De dagelijkse top-N, twee keer: met en zonder de herijking van §1g.

    Toegevoegd 6 sep 2026 op verzoek van de gebruiker. De linkerlijst is de gewone rangorde
    waarop bets worden bepaald; de rechter laat zien wat de routine zónder de correctie zou
    hebben gezien. Die tweede is met opzet géén tweede bettenlijst: elke regel die alleen door
    de herijking is tegengehouden gaat als schaduwpick het logboek in en wordt afgerekend, zodat
    over enkele weken met cijfers vaststaat wie er gelijk had.
    """
    try:
        from . import toplist
    except ImportError:
        import toplist                                    # type: ignore[no-redef]
    try:
        res = toplist.build(state)
    except Exception:
        return ""
    if not res["herijkt"] and not res["ruw"]:
        return ""

    def tabel(rows: list[dict], ruw: bool) -> str:
        if not rows:
            return '<p class="prose">Geen enkele doorgerekende selectie.</p>'
        out = []
        for i, r in enumerate(rows, 1):
            if r["is_bet"]:
                chip = '<span class="chip ok">gespeeld</span>'
            elif ruw and r["zou_bet_zijn_ruw"]:
                chip = '<span class="chip gap">nu tegengehouden</span>'
            else:
                chip = '<span class="chip">geen bet</span>'
            out.append(f'''<tr>
          <td class="num rank">{i}</td>
          <td>
            <span class="sl-match">{esc(r["match"])}</span>
            <span class="sl-pick">{esc(r["market"])} — {esc(r["selection"])} · {esc(short_competition(r["competition"], labels))} · aftrap {esc(r["kickoff_nl"] or "")}</span>
          </td>
          <td class="num">{r["odds"]:.2f}</td>
          <td class="num">{r["prob"]*100:.1f}%</td>
          <td class="num">{r["edge_pp"]:+.1f}</td>
          <td>{chip}<br><span class="sl-pick">{esc(r["status"])}</span></td>
        </tr>''')
        return f'''<div class="tablewrap">
    <table>
      <thead><tr><th class="num">#</th><th>Wedstrijd en selectie</th><th class="num">Koers</th>
      <th class="num">Mijn kans</th><th class="num">Voordeel</th><th>Status</th></tr></thead>
      <tbody>{"".join(out)}</tbody>
    </table>
  </div>'''

    n = res["n"]
    dagsoort = "vrijdag t/m zondag" if day.weekday() >= 4 else "maandag t/m donderdag"
    n_raw = sum(r["zou_bet_zijn_ruw"] and not r["is_bet"] for r in res["ruw"])
    return f'''
<section>
  <div class="sectionhead">
    <span class="eyebrow">De dagelijkse top {n}</span>
    <h2>Mijn {n} beste, op twee manieren gerekend</h2>
  </div>
  <p class="prose measure" style="margin-bottom:22px">Op {dagsoort} laat ik er {n} zien. De eerste
  lijst is hoe ik het nu doe: ik trek van elke kansschatting af hoeveel ik er de afgelopen maand
  structureel naast bleek te zitten. De tweede lijst is dezelfde dag zonder die aftrek — wat ik
  vóór 5 september zou hebben gezien. <strong>De tweede lijst is geen advies.</strong> Ik houd hem
  bij omdat ik wil kunnen nagaan of die aftrek klopt: alles wat er alleen daardoor uit valt, boek
  ik mee in mijn logboek en reken ik af alsof ik het had gespeeld. Over een paar weken zeggen de
  cijfers wie er gelijk had.</p>

  <h3 class="prose" style="margin:0 0 10px">Zoals ik het nu doe — hier komen de weddenschappen uit</h3>
  {tabel(res["herijkt"], False)}

  <h3 class="prose" style="margin:26px 0 10px">Zonder de correctie — puur ter vergelijking</h3>
  {tabel(res["ruw"], True)}
  <p class="prose measure" style="margin-top:14px">{
    f"Hiervan zou{'' if n_raw == 1 else 'den'} er <strong>{n_raw}</strong> zonder de correctie "
    f"een weddenschap zijn geweest." if n_raw else
    "Geen van deze zou ook zonder de correctie een weddenschap zijn geweest."} Over de hele run
  gaat het om <strong>{res["alleen_herijking"]}</strong> mogelijkheden die alleen op de correctie
  strandden; die staan allemaal in mijn logboek.</p>
</section>'''

def render_shortlist(picks: list[dict], prose: dict, labels: dict, day: date) -> str:
    """De topselectie als tabel: welke bets zou je spelen als je er maar een paar speelt."""
    if not picks:
        return ""
    top, rest = rank_picks(picks, day)
    cap = max_shortlist(day)
    dagsoort = "vrijdag t/m zondag" if day.weekday() >= 4 else "maandag t/m donderdag"

    rows = []
    for i, pick in enumerate(top, 1):
        text = prose.get(pick["id"], {})
        level, _ = risk_class(pick, text)
        risk_label = {"low": "laag", "med": "gemiddeld", "high": "hoog"}[level]
        rows.append(f'''<tr>
          <td class="num rank">{i}</td>
          <td>
            <span class="sl-match">{esc(pick["home"])} – {esc(pick["away"])}</span>
            <span class="sl-pick">{esc(pick["selection"])} · {esc(short_competition(pick["competition"], labels))} · aftrap {esc(kickoff_time(pick))}</span>
          </td>
          <td class="num">{pick["odds"]:.2f}</td>
          <td class="num">{pct(pick["my_prob"])}</td>
          <td class="num">+{pick["edge_pp"]:.1f}</td>
          <td class="num">{selection_score(pick):.2f}</td>
          <td><span class="chip {level}">{risk_label}</span></td>
        </tr>''')

    if len(top) < cap:
        tail = (f'<p class="prose measure" style="margin-top:18px">Er waren maar {len(top)} '
                f'{"bet" if len(top) == 1 else "bets"}, dus de lijst is korter dan de {cap} plekken '
                f'die er op {dagsoort} zijn. Hij wordt niet aangevuld om hem voller te laten lijken.</p>')
    elif rest:
        nxt = rest[0]
        tail = (f'<p class="prose measure" style="margin-top:18px">Er staan er {len(rest)} '
                f'buiten deze lijst. De eerste die net afviel is '
                f'<strong>{esc(nxt["home"])} – {esc(nxt["away"])}</strong> '
                f'({esc(nxt["selection"])}, score {selection_score(nxt):.2f}).</p>')
    else:
        tail = ""

    return f'''<section>
  <div class="sectionhead">
    <span class="eyebrow">Topselectie</span>
    <h2>{"De bet" if len(top) == 1 else f"De beste {len(top)}"} als u er maar een paar speelt</h2>
  </div>

  <p class="prose measure" style="margin-bottom:22px">Op {dagsoort} houd ik maximaal
  <strong>{cap}</strong> bets in de topselectie. De volgorde is die van de score hieronder: het
  voordeel in procentpunten maal de kans dat het lukt, en gehalveerd als de cijfers zwakker zijn.
  Dat weegt een hogere trefkans dus zwaarder dan een paar procentpunt extra voordeel.
  <strong>De score rangschikt, het risico waarschuwt</strong> — een bet kan bovenaan staan én hoog
  risico zijn.</p>

  <div class="tablewrap">
    <table class="shortlist">
      <thead><tr>
        <th class="num">#</th><th>Bet</th><th class="num">Koers</th>
        <th class="num">Mijn kans</th><th class="num">Voordeel</th>
        <th class="num">Score</th><th>Risico</th>
      </tr></thead>
      <tbody>
        {"".join(rows)}
      </tbody>
    </table>
  </div>
  {tail}
</section>'''


def match_suitability(match: dict) -> tuple[float, dict] | None:
    """De geschiktheid van een wedstrijd om op te betten, plus de selectie die hem bepaalt.

    Dit is **dezelfde formule** als `selection_score` in §1a en §5 — voordeel in procentpunten x
    kans x (FULL 1.0 | LIGHT 0.5) — toegepast op de sterkste kandidaat van de wedstrijd. Een
    wedstrijd zonder kandidaten (`tier = NONE`, geen prijzen, niets doorgerekend) geeft `None`:
    die heeft geen onderkant en hoort niet met een nul te worden gevuld, net zoals §3 Stage 4 dat
    voor de datarijkdom van een lege lijst voorschrijft.
    """
    tier = match.get("tier")
    weight = 1.0 if tier == "FULL" else 0.5
    best: tuple[float, dict] | None = None
    for cand in match.get("all_candidates") or []:
        edge, prob = cand.get("edge_pp"), cand.get("my_prob")
        if edge is None or prob is None:
            continue
        score = edge * prob * weight
        if best is None or score > best[0]:
            best = (score, cand)
    if best is None:
        nm = match.get("near_miss") or {}
        if nm.get("edge_pp") is not None and nm.get("my_prob") is not None:
            best = (nm["edge_pp"] * nm["my_prob"] * weight, nm)
    return best


def _qualified_not_published(match: dict) -> dict | None:
    """De selectie die alle poorten EN zijn drempel haalde en alleen niet in de lijst paste.

    Twee vormen, omdat §5b er twee voorschrijft: het blok
    `gekwalificeerd_niet_gepubliceerd` op de wedstrijd, en een `near_miss` met
    `failed_gate = "lijstlengte"`. Beide betekenen hetzelfde en beide horen groen.
    """
    blok = match.get("gekwalificeerd_niet_gepubliceerd")
    if blok:
        return blok[0] if isinstance(blok, list) else blok
    nm = match.get("near_miss") or {}
    if nm.get("failed_gate") == "lijstlengte":
        return nm
    for cand in match.get("all_candidates") or []:
        if cand.get("failed_gate") == "lijstlengte":
            return cand
    return None


def render_coverage_ranked(state: dict, labels: dict) -> str:
    """De bekeken wedstrijden op GESCHIKTHEID gerangschikt, niet op competitie gegroepeerd.

    **Toegevoegd 18 nov 2026, op besluit van de gebruiker**, en het is de tweede helft van
    dezelfde wijziging als de kortere lijst in §0:

    > *"Daarnaast wil ik, in de dekkingsrapportage, dat je de overige wedstrijden die je ook hebt
    > bekeken rangschikt op geschiktheid om te betten (nu groepeer je ze volgens mij op
    > competitie). Dus als je op donderdag 3 bets hebt, en er maar twee mag publiceren, dan staat
    > die derde bet waar geen enkel filter iets op tegen had en die ook genoeg voordeel toonde,
    > bovenaan in de dekkingsrapportage, met daarbij een groene markering. Daarna rangschik je de
    > rest, zonder een markering. Zo zie ik tenminste wat er buiten valt."*

    Waarom dit nodig werd: met `MAX_SHORTLIST` op 2 op doordeweekse dagen valt er vaker een
    selectie buiten de lijst waar **geen enkele poort** iets op tegen had. Die stond tot nu toe
    alleen als regel in "Net niet" en in het schaduwlogboek onder `lijstlengte`, tussen de
    kandidaten die wél op iets afvielen — en dat is een andere soort. Groen betekent hier dus
    precies één ding: *dit was een volwaardige weddenschap en alleen de lengte van de lijst hield
    hem tegen.*

    De wedstrijden met een bet staan hier niet in; die staan in de topselectie erboven.
    """
    rijen: list[tuple[int, float | None, dict, dict | None]] = []
    for result in normalise_competitions(state).values():
        for match in result.get("matches") or []:
            if match.get("bet"):
                continue
            gekwal = _qualified_not_published(match)
            suit = match_suitability(match)
            score = suit[0] if suit else None
            sel = gekwal or (suit[1] if suit else None)
            # groep 0 = groen (gekwalificeerd, alleen de lijstlengte hield hem tegen),
            # 1 = doorgerekend met een score, 2 = niets doorgerekend (geen onderkant).
            groep = 0 if gekwal else (1 if score is not None else 2)
            rijen.append((groep, score, match, sel))
    if not rijen:
        # LEEG IS EEN ANTWOORD EN GEEN REDEN OM DE SECTIE WEG TE LATEN (19 nov 2026).
        # Tot vandaag gaf deze functie bij nul rijen een lege string terug en verdween de
        # rangschikking stilzwijgend van de pagina. Dat is precies het bezwaar dat §5 bij "Net
        # niet" maakt: een dag zonder kandidaten en een dag waarop de tabel niet is gebouwd zien
        # er dan hetzelfde uit — en de gebruiker kan niet zien óf er gerangschikt is. Zeg dus met
        # zoveel woorden dat er niets afviel, en waaróm.
        return ('<p class="prose measure" style="margin:26px 0 14px">'
                '<strong>Er viel vandaag niets buiten de boot.</strong> Hieronder hoort de '
                'rangschikking van alle wedstrijden die ik wél heb bekeken maar die geen '
                'weddenschap werden, van meest naar minst geschikt — zodat je ziet wat er afvalt '
                'en waarop. Die lijst is vandaag leeg omdat er geen enkele wedstrijd te bekijken '
                'was: geen van de competities op mijn lijst speelt in het venster waarin je kunt '
                'inzetten. Er is dus niets doorgerekend, niets afgewezen en niets afgekapt. Dat '
                'is iets anders dan een dag waarop ik tientallen wedstrijden doorreken en er '
                'niets overblijft — dan staat deze lijst vol.</p>')
    rijen.sort(key=lambda r: (r[0], -(r[1] if r[1] is not None else 0.0),
                              r[2].get("match") or ""))

    groen = sum(1 for r in rijen if r[0] == 0)
    out = []
    for i, (groep, score, match, sel) in enumerate(rijen, 1):
        klas = ' class="qualified"' if groep == 0 else ""
        markering = ('<span class="chip ok">haalde alles — alleen de lijst was vol</span>'
                     if groep == 0 else "")
        if sel:
            markt = sel.get("market") or ""
            keuze = sel.get("selection")
            wat = f"{markt} — {keuze}" if keuze and keuze not in markt else markt
            koers = sel.get("odds")
            detail = esc(wat) + (f" @ {koers:.2f}" if isinstance(koers, (int, float)) else "")
            if groep != 0 and sel.get("failed_gate"):
                detail += (f' · viel af op <strong>'
                           f'{esc(GATE_LABEL.get(sel["failed_gate"], sel["failed_gate"]))}</strong>')
        else:
            detail = esc(match.get("reason") or "niets doorgerekend")
        out.append(
            f'<tr{klas}><td class="num rank">{i}</td>'
            f'<td><span class="sl-match">{esc(match.get("match") or "?")}</span>'
            f'<span class="sl-pick">{esc(short_competition(match.get("competition") or "", labels))}'
            f' · {esc(match.get("tier") or "?")}</span></td>'
            f'<td class="note">{detail} {markering}</td>'
            f'<td class="num">{f"{score:.2f}" if score is not None else "—"}</td></tr>')

    inleiding = (
        f'<p class="prose measure" style="margin:26px 0 14px">En dit zijn de <strong>'
        f'{len(rijen)}</strong> overige wedstrijden die ik heb bekeken, op geschiktheid '
        f'gerangschikt in plaats van per competitie — de rechterkolom is dezelfde score waarmee '
        f'ik de topselectie ordende. '
        + (f'De <strong>bovenste {groen}</strong> {"is" if groen == 1 else "zijn"} groen '
           f'gemarkeerd: daar had geen enkel filter iets op tegen en er was genoeg voordeel, '
           f'alleen was de lijst al vol. Dat is wat er vandaag buiten viel.'
           if groen else
           'Geen daarvan is groen gemarkeerd: er was vandaag geen wedstrijd die alles haalde en '
           'alleen op de lengte van de lijst strandde.')
        + ' Een streepje in de rechterkolom betekent dat er niets te scoren was — geen bruikbare '
          'cijfers of geen prijzen, dus geen enkele doorgerekende selectie.</p>')

    return inleiding + f'''
  <div class="tablewrap">
    <table class="shortlist">
      <thead><tr>
        <th class="num">#</th><th>Wedstrijd</th><th>Beste mogelijkheid</th>
        <th class="num">Score</th>
      </tr></thead>
      <tbody>
        {"".join(out)}
      </tbody>
    </table>
  </div>'''


def render_coverage_intro(notes: dict) -> str:
    """De `_intro`-sleutel van `coverage_notes`, boven de dekkingstabel.

    Toegevoegd 30 nov 2026. `coverage_notes` werd uitsluitend per COMPETITIENAAM uitgelezen
    (`notes.get(name)`), dus de sleutel `_intro` — die elke run netjes vulde met de uitleg bij de
    dekking — kwam op geen enkele pagina terecht. Nagerekend: het dagrapport van 29 november mist
    de volledige intro over de drie stilliggende toernooien, de zes bekers en de drie duels op
    `NONE`, en het is niet te zien dat er iets ontbreekt. Dat is de VIERDE prosesleutel die stil
    wegviel (`bets.*.why` op 5 sep, `todo.detail` op 16 sep, `settled_note` op 27 sep) en precies
    de faalvorm die §6c beschrijft: `report.py` slaagt, de pagina rendert, en de tekst is weg.

    De sleutel is met opzet `_intro` met een onderstreepje, zodat hij nooit met een
    competitienaam kan botsen. Oude dagrapporten worden NIET opnieuw gerenderd (§6c): wat
    gepubliceerd is blijft zoals het gepubliceerd is, en dit geldt vanaf de eerstvolgende run.
    """
    intro = (notes or {}).get("_intro")
    if not intro:
        return ""
    paras = [p.strip() for p in str(intro).split("\n\n") if p.strip()]
    return "\n  ".join(
        f'<p class="prose measure" style="margin-bottom:14px">{esc(p)}</p>' for p in paras)


def render_coverage(state: dict, notes: dict, labels: dict) -> str:
    order = {"GEANALYSEERD": 0, "BUITEN DATADEKKING": 1, "AFGEKAPT": 2, "GEEN WEDSTRIJD": 3}
    rows = sorted(normalise_competitions(state).items(),
                  key=lambda kv: (order.get(kv[1].get("status"), 9), kv[0]))
    out = []
    for name, result in rows:
        css, label = STATUS_CHIP.get(result.get("status"), ("none", result.get("status", "?")))
        note = notes.get(name) or result.get("note")
        if note is None:
            count = len(result.get("matches", []))
            if count:
                note = f"{count} wedstrijd{'en' if count != 1 else ''} bekeken"
            elif result.get("status") == "BUITEN DE RUNLIJST":
                # 21 nov 2026 — NOOIT "niets op de kalender" BIJ DEZE STATUS. §5 zegt met zoveel
                # woorden: "Een beker die buiten de lijst valt, is géén `GEEN WEDSTRIJD` ... Een
                # toernooi dat buiten de lijst valt als 'niets op de kalender' opschrijven is
                # hetzelfde probleem als een stille truncatie in Stage 4." De statuschip stond
                # goed en de toelichting ernaast sprak hem tegen, wat de hele reden dat deze
                # status bestaat weer ongedaan maakt. De run-state draagt de volle reden onder
                # `reden` (cups.reason); die is te lang voor deze kolom, dus hier de korte vorm.
                note = "staat vandaag niet op de runlijst — er wordt wel gespeeld"
            else:
                note = "niets op de kalender"
        out.append(f'<tr><td class="comp">{esc(short_competition(name, labels))}</td>'
                   f'<td><span class="chip {css}">{esc(label)}</span></td>'
                   f'<td class="note">{note}</td></tr>')
    return "\n        ".join(out)


GATE_LABEL = {
    "edge": "voordeel te klein",
    "robuustheid": "verdwijnt bij andere rekeninstellingen",
    "tweede_methode": "tweede rekenmethode is het oneens",
    "odds": "koers buiten de toegestane band",
    "data": "te weinig onafhankelijke cijfers",
    # Aangevuld 27 nov 2026. Deze vijf vielen tot die datum door de `.get(...)`-terugval heen en
    # kwamen met hun interne naam op de pagina te staan: `herijking_omgekeerd` stond die ochtend
    # letterlijk zo in de tabel "Wat er wél in beeld was". §6c verbiedt jargon in het dagrapport
    # ("schrijf de prose voor iemand die de repo niet kent en het jargon niet spreekt"), en een
    # terugval die de interne sleutel afdrukt is precies de stille vorm daarvan: er klaagt niets,
    # de pagina rendert, en de lezer krijgt een poortnaam uit de code te zien. De namen zelf
    # veranderen NIET — ze blijven zoals ze in `data/shadow.jsonl` en in `meta.py` staan, want
    # daar zijn ze de sleutel van een meetreeks (§1e, §5a, §5b).
    "context": "blessures of rust spreken de bet tegen",
    "underdog": "staat op de mindere ploeg, en die kant staat scheef",
    "doelpunten_onder": "weinig doelpunten vraagt bij mij meer marge",
    "herijking": "haalt het alleen zonder mijn correctie op uitslagen",
    "herijking_omgekeerd": "haalt het alleen mét mijn correctie op uitslagen",
    "lijstlengte": "goed genoeg, maar de lijst was al vol",
    # Aangevuld 7 dec 2026, de eerste dag van de meetstand (§3). Zelfde reden als de vijf namen
    # hierboven: zonder label komt de interne sleutel op de pagina te staan, en §6c verbiedt
    # jargon in het dagrapport. De sleutels zelf veranderen NIET — ze zijn de naam van een
    # meetreeks in `data/shadow.jsonl`.
    # INGEKORT 12 DEC 2026. Dit label stond als zeven woorden in elke regel van de
    # rangschikking van §5, en onder de meetstand is dat de reden waarop vrijwel ALLES
    # afvalt: op 12 dec 37 van de 50 regels, samen 259 woorden van dezelfde zeven. De
    # tabel is een rangschikking en geen uitleg; wat de meetlat is, staat in "Wat al dat
    # jargon betekent". Zie §6c, "Minder tekst".
    "meetstand_lat": "onder de meetlat",
    "meetstand": "gemeten, niet gespeeld — de meetstand publiceert niets",
}


def render_near_misses(state: dict, labels: dict) -> str:
    """De afgewezen kandidaten, met per poort het cijfer waarop ze sneuvelden.

    Toegevoegd 10 aug 2026 op verzoek van de gebruiker. Zonder dit leest een run met nul bets als
    "er was niets", terwijl het verschil tussen "geen enkele wedstrijd kwam in de buurt" en "drie
    kandidaten vielen op een haar af" precies is wat je over meerdere dagen wilt kunnen zien —
    onder meer om te merken of één poort structureel alles wegvangt.

    De cijfers komen uit `data/run-state/`, niet uit het prosebestand: overtypen is precies hoe
    twee rapporten van dezelfde run uiteen gaan lopen.
    """
    rows = []
    for comp, result in sorted(normalise_competitions(state).items()):
        for match in result.get("matches", []):
            nm = match.get("near_miss")
            if not nm:
                continue
            gate = GATE_LABEL.get(nm.get("failed_gate"), nm.get("failed_gate", "—"))
            cells = []
            for key, head in (("edge_xg", "xG-model"), ("edge_split", "2e methode"),
                              ("edge_robust_min", "zwakste stand")):
                v = nm.get(key)
                cls = "num" + (" below" if isinstance(v, (int, float)) and v < 3.0 else "")
                cells.append(f'<td class="{cls}">{signed(v) + " pp" if isinstance(v, (int, float)) else "—"}</td>')
            odds = nm.get("odds")
            # De selectie zelf (bv. "Under 3.5", "Draw No Bet +0 — Israel"): zonder die staat er
            # alleen een markt en een koers, en is niet te zien wát er is afgewezen.
            sel = (f'<strong>{esc(nm["selection"])}</strong><br>' if nm.get("selection") else "")
            price = (f'<br><span class="note">koers {odds:.2f}</span>'
                     if isinstance(odds, (int, float)) else "")
            rows.append(
                f'<tr><td class="comp">{esc(match.get("match", "?"))}<br>'
                f'<span class="note">{esc(short_competition(comp, labels))}</span></td>'
                f'<td>{sel}<span class="note">{esc(nm.get("market", "—"))}</span>{price}</td>'
                + "".join(cells)
                + f'<td><span class="chip gap">{esc(gate)}</span></td></tr>')
    if not rows:
        # §5 eist deze sectie "ook (juist) bij nul bets", om te kunnen zien of er GEEN ENKELE
        # kandidaat was of er drie op een haar afvielen. Tot 19 nov 2026 gaf deze functie bij nul
        # rijen een lege string terug en viel de hele sectie van de pagina — waarmee die twee
        # gevallen er van buiten af identiek uitzagen. Dat is de faalvorm die de regel beschrijft.
        #
        # 26 nov 2026 — DE LEGE STAND DEED EEN UITSPRAAK DIE NIET ALTIJD WAAR IS. Hij schreef
        # "er stond geen wedstrijd op mijn lijst in het venster", en dat is maar één van de twee
        # manieren waarop deze tabel leeg kan zijn. De tweede deed zich die ochtend voor: Run B
        # had één wedstrijd met vijftien doorgerekende selecties, en geen ervan haalde de
        # NEAR-drempel waarboven een afgewezen kandidaat een `near_miss` krijgt. De pagina zei
        # toen dat er niets te bekijken was gewéést, terwijl er wel degelijk was gerekend — een
        # onware mededeling op precies de plek die het verschil tussen twee soorten stilte moet
        # laten zien. De tekst leidt daarom nu af wat er werkelijk is gebeurd.
        doorgerekend = sum(1 for _c, _r in normalise_competitions(state).items()
                           for m in (_r.get("matches") or [])
                           if m.get("all_candidates"))
        if doorgerekend:
            n_sel = sum(len(m.get("all_candidates") or [])
                        for _c, _r in normalise_competitions(state).items()
                        for m in (_r.get("matches") or []))
            # 7 dec 2026 — DE SLOTBIJZIN DEED EEN UITSPRAAK OVER DE ADMINISTRATIE DIE NIET ALTIJD
            # WAAR IS. Hij zei "onder die ondergrens bewaar ik ze niet eens voor mijn eigen
            # metingen", en dat gold zolang een kandidaat zonder `near_miss` ook nergens anders
            # werd vastgelegd. Op de eerste dag van de meetstand (§3) is dat niet zo: die run legt
            # alle 77 doorgerekende selecties volledig in `all_candidates` vast en schrijft met
            # opzet géén `near_miss`, omdat `shadow.py collect` daar een schaduwrij van maakt en
            # een kandidaat van ÉÉN methode dan in de reeksen van TWEE methodes belandt (§1e,
            # §5b). De pagina beweerde dus dat de cijfers weg waren terwijl ze er stonden — een
            # onware mededeling op precies de plek die twee soorten stilte moet scheiden, en de
            # prose erboven sprak haar twee alinea's later tegen. De tekst leidt nu af wat er
            # werkelijk bewaard is in plaats van het aan te nemen.
            waarom = (f'ik heb {n_sel} mogelijkheden doorgerekend over '
                      f'{doorgerekend} wedstrijd{"en" if doorgerekend > 1 else ""}, en geen ervan '
                      'liet genoeg voordeel zien om hier als afgewezen kandidaat te worden '
                      f'opgeschreven. De cijfers van alle {n_sel} staan wel bewaard, dus er is '
                      'niets verloren — ze haalden alleen de ondergrens niet waarboven ik een '
                      'afgewezen kandidaat apart meeweeg in mijn metingen')
        else:
            waarom = ('er is vandaag niets doorgerekend, dus er is ook niets dat ergens op '
                      'afgewezen kón worden')
        return f'''
<section>
  <div class="sectionhead">
    <span class="eyebrow">Net niet</span>
    <h2>Wat er wél in beeld was</h2>
  </div>

  <p class="prose measure"><strong>Vandaag niets — en dat betekent hier iets heel precies.</strong>
  In deze sectie staan normaal de weddenschappen die een echt voordeel lieten zien en toch zijn
  afgewezen, met per rij het cijfer van elke toets en de reden waarop ze afvielen. Vandaag is er
  geen enkele kandidaat geweest: {waarom}.</p>

  <p class="prose measure">Ik laat deze sectie met opzet staan in plaats van hem weg te halen. Een
  dag waarop er niets te kiezen viel en een dag waarop drie kandidaten op een haar afvielen, zien
  er anders allebei uit als stilte — en juist het verschil daartussen is wat je over meerdere dagen
  wilt kunnen zien.</p>
</section>'''
    return f'''
<section>
  <div class="sectionhead">
    <span class="eyebrow">Net niet</span>
    <h2>Wat er wél in beeld was</h2>
  </div>

  <p class="prose measure" style="margin-bottom:22px">Kandidaten die een echt voordeel lieten zien
  en alsnog zijn afgewezen. De grens ligt sinds 31 augustus op <strong>8,0 procentpunt</strong>
  (16,0 als de cijfers zwakker zijn), verhoogd van 3,0 omdat alles daaronder over 179 afgerekende
  weddenschappen geld bleek te kosten.
  Staat er in één rij een hoog én een laag getal, dan zijn twee rekenmethodes het oneens over
  dezelfde wedstrijd — en dan hoort er geen bet uit te komen.</p>

  <div class="tablewrap">
    <table>
      <thead><tr><th>Wedstrijd</th><th>Selectie</th><th>xG-model</th><th>2e methode</th>
        <th>zwakste stand</th><th>Valt af op</th></tr></thead>
      <tbody>
        {chr(10).join(rows)}
      </tbody>
    </table>
  </div>
</section>'''


def render_finding(finding) -> str:
    """Rendert één bevinding, of een lijst bevindingen achter elkaar.

    De lijstvorm is toegevoegd op 18 aug 2026: die dag had de run twee losstaande dingen uit te
    leggen (waarom een bet met voldoende voordeel toch niet is aanbevolen, en wat het kost dat een
    databron definitief geblokkeerd is). Die in één blok proppen maakt beide verhalen slechter, en
    ze in `todo` zetten is fout — het zijn geen handelingen voor de gebruiker maar uitleg.
    """
    if isinstance(finding, list):
        items = [f for f in finding if f]
        # Alleen de eerste is "de belangrijkste bevinding"; die kop twee keer op één pagina zetten
        # is niet waar. Een bevinding mag zijn eigen `eyebrow` meegeven.
        for i, f in enumerate(items):
            f.setdefault("eyebrow", "De belangrijkste bevinding" if i == 0 else "Ook uit deze run")
        return "\n".join(render_finding(f) for f in items)
    if not finding:
        return ""
    # `paragraphs` is de conventie (80 van de 82 gevallen), maar op 6 sep 2026 schreven Run A en
    # Run B onafhankelijk van elkaar `body` — en dat verdween spoorloos van de pagina, net als
    # `body` bij `todo` hieronder. Twee sessies die dezelfde dag dezelfde fout maken is geen
    # toeval maar een schema dat makkelijk mis te lezen is; stilzwijgend tekst weggooien is
    # daarbij de ergste reactie. Beide vormen worden nu geaccepteerd.
    _paras = finding.get("paragraphs") or ([finding["body"]] if finding.get("body") else [])
    # `_emphasis` erbij op 18 nov 2026: deze alinea's gaan met opzet ONGEËSCAPEERD de pagina op
    # (zie de docstring van `inline`), dus `<b>` werkte hier al — maar markdown niet, en `**zo**`
    # kwam letterlijk met sterretjes op de pagina. Dat gebeurde die dag in de bevinding van Run A.
    paragraphs = "\n    ".join(f'<p class="prose">{_emphasis(p)}</p>' for p in _paras)
    table = ""
    if finding.get("table"):
        head = "".join(f"<th>{esc(h)}</th>" for h in finding["table"]["head"])
        body = "\n        ".join(
            "<tr>" + "".join(
                f'<td class="{"comp" if i == 0 else "num"}">{cell}</td>' if i < len(row) - 1
                else f"<td>{cell}</td>"
                for i, cell in enumerate(row)) + "</tr>"
            for row in finding["table"]["rows"])
        table = f'''
  <div class="tablewrap" style="margin-top:24px">
    <table>
      <thead><tr>{head}</tr></thead>
      <tbody>
        {body}
      </tbody>
    </table>
  </div>'''
    return f'''
<section>
  <div class="sectionhead">
    <span class="eyebrow">{esc(finding.get("eyebrow", "De belangrijkste bevinding"))}</span>
    <h2>{esc(finding.get("title", "Wat deze run opleverde"))}</h2>
  </div>
  <div class="stack g16 measure">
    {paragraphs}
  </div>{table}
</section>'''


# Wie er aan zet is, en met welk opschrift dat op de pagina komt. `jij` is de enige waarde die
# werkelijk iets van de gebruiker vraagt; `besluit` vraagt een keuze en `ik` vraagt niets.
TODO_OWNERS = {
    "jij": ("act you", "Wat jij moet doen"),
    "besluit": ("act decide", "Jouw besluit"),
    "ik": ("act me", "Van jou is hier niets nodig"),
}


def render_todo_action(item: dict) -> str:
    """De regel die zegt wat de gebruiker moet doen (§6c, op verzoek van de gebruiker 27 sep 2026).

    Tot die datum heette deze sectie "Wat jij nog moet doen" en stond er onder elk punt alleen
    een uitleg. De gebruiker las vijftien van die punten over drie runs en kon bij geen enkele
    zien wát hij moest doen -- en terecht: veertien van de vijftien waren werk voor de routine
    zelf, en het ééne dat wel van hem was (de ontbrekende API-sleutel) stond als constatering en
    niet als opdracht. Vandaar twee velden per punt:

    `owner`  -- `jij` (een handeling buiten Claude), `besluit` (een keuze die bij hem hoort en niet
                bij de data, vgl. §5) of `ik` (werk voor een volgende run). Ontbreekt hij, dan
                geldt `jij`: dat is de veilige kant, want een punt dat ten onrechte bij de
                gebruiker belandt valt op en een punt dat stil bij de routine belandt niet.
    `action` -- één gebiedende zin. Bij `owner = "ik"` is dat de zin die zegt dat er niets van hem
                nodig is, plus wanneer ik het doe. Nooit leeglaten "omdat het vanzelf spreekt".

    **Een ontbrekende `action` wordt zichtbaar gemeld en niet stil overgeslagen.** Dat is met opzet
    en het is de les van dezelfde ochtend: `settled_note` stond op 26 sep netjes in het
    prosebestand en werd door deze module nooit gelezen, en dat was van buitenaf niet te zien.
    Een nieuw verplicht veld dat stil kan wegvallen is hetzelfde probleem in wording.
    """
    owner = (item.get("owner") or "jij").strip().lower()
    cls, label = TODO_OWNERS.get(owner, TODO_OWNERS["jij"])
    action = (item.get("action") or "").strip()
    if not action:
        return ('<span class="act act-missing"><strong>Actie ontbreekt</strong> — dit punt heeft '
                'geen <code>action</code> in het prosebestand, dus hier hoort een regel te staan '
                'die zegt wat je moet doen (§6c).</span>')
    if owner not in TODO_OWNERS:
        label = "Wat jij moet doen"
    return f'<span class="{cls}"><strong>{esc(label)}:</strong> {inline(action)}</span>'


def render_todo(items: list[dict]) -> str:
    if not items:
        return ""
    blocks = []
    for i, item in enumerate(items, 1):
        done = item.get("done")
        mark = "✓" if done else str(i)
        when = f'<span class="when">{esc(item["when"])}</span>' if item.get("when") else ""
        blocks.append(f'''<div class="task">
      <span class="tick{' done' if done else ''}">{mark}</span>
      <span class="body">
        <span class="t">{esc(item["title"])}</span>
        <span class="d">{inline(item.get("detail") or item.get("body") or "")}</span>
        {render_todo_action(item)}
        {when}
      </span>
    </div>''')
    n_you = sum(1 for it in items if (it.get("owner") or "jij").strip().lower() != "ik")
    if n_you == 0:
        intro = ('<p class="prose">Van deze punten is er <strong>geen enkele</strong> iets voor '
                 'jou — het is allemaal werk voor mij in een volgende run. Ze staan er zodat je '
                 'kunt zien waar ik mee bezig ben, niet omdat er iets van je gevraagd wordt.</p>')
    elif n_you == len(items):
        intro = ""
    else:
        intro = (f'<p class="prose">Van de {len(items)} punten hieronder '
                 f'{"is er 1" if n_you == 1 else f"zijn er {n_you}"} iets voor jou; bij de rest '
                 f'staat erbij dat je niets hoeft te doen.</p>')
    return f'''
<section>
  <div class="sectionhead">
    <span class="eyebrow">Actie</span>
    <h2>Wat er nog moet gebeuren</h2>
  </div>
  {intro}
  <div class="todo">
    {"".join(blocks)}
  </div>
</section>'''


def auto_settled(all_picks: list[dict], day: date) -> list[dict]:
    """De afrekening van gisteren, rechtstreeks uit picks.jsonl (4 okt 2026).

    `prose["settled"]` is handwerk, en de run die als eerste afwikkelt (Run A, ~04:20 NL) is
    ook de enige die het invult: Run B en C vonden niets meer open en lieten het veld leeg,
    dus hun dagrapport toonde de afrekening van gisteren niet. Is `settled` in de prose leeg,
    dan komt het hier uit het logboek: elke pick van vóór `day` die op `day` (UTC) is
    afgewikkeld, ongeacht welke run hem publiceerde.
    """
    out = []
    for p in all_picks:
        at = (p.get("settled_at") or "")[:10]
        if at != day.isoformat() or p.get("run_date", "") >= day.isoformat():
            continue
        if p.get("result") not in ("won", "lost", "void"):
            continue
        score = (p.get("settled_score") or "–").replace("-", "–")
        # De komma hoort ALLEEN bij de koers. `.replace(".", ",")` over het hele label maakte
        # van "1. FC Köln" een "1, FC Köln" en van "Union St.Gilloise" een "Union St,Gilloise"
        # (gezien 12 okt 2026 op de pagina van Run A); een punt in een clubnaam is geen
        # decimaalteken. Zelfde soort fout als de handicapregex die een jaartal in "US Catanzaro
        # 1929" voor de lijn aanzag.
        label = (f'{p["home"]} – {p["away"]} · {p["market"]}: {p["selection"]} '
                 f'({p["odds"]:.2f}) · Run {p["run"]}')
        # Alleen een punt TUSSEN TWEE CIJFERS is een decimaalteken: "3.5" -> "3,5" en
        # "1.88" -> "1,88", maar "1. FC Köln" en "Union St.Gilloise" blijven heel.
        out.append({"label": re.sub(r"(?<=\d)\.(?=\d)", ",", label),
                    "score": score, "result": p["result"]})
    return out


def render_settled(entries: list[dict], stats: dict, note: str = "") -> str:
    """De afrekening van gisteren, met de reflectie eronder.

    `note` is `prose["settled_note"]` (§6c, 12 okt 2026): twee tot vier zinnen over hoe de dag
    afliep — lagen de uitslagen in de buurt van wat er was voorgerekend, wat deden de poorten,
    zat er een patroon in. De tabel zegt gewonnen/verloren/void en de uitslag; de vraag die de
    gebruiker op 12 oktober stelde is of de wedstrijd líep zoals voorgerekend, en dat staat niet
    in een tabel.

    **Deze parameter sluit de derde stille prosesleutel.** `settled_note` stond op 26 september
    netjes in het prosebestand en werd door deze module NOOIT gelezen; de tekst kwam die dag
    alleen op de pagina omdat dezelfde alinea's ook in `verdict` stonden. De docstring van
    `render_todo` noemt dat als de les waarom een ontbrekende `action` luidruchtig wordt gemeld —
    en liet de sleutel zelf ondertussen stil weg. Nu wordt hij gerenderd, en een ontbrekende
    `note` op een dag MET afgewikkelde bets wordt zichtbaar gemeld in plaats van stil
    overgeslagen, net als bij `action`.
    """
    # Een push (inzet terug) is geen verlies. Tot 31 aug 2026 rendeerde elke uitkomst die niet
    # 'won' was als "verloren", en dat maakte van een teruggegeven inzet stilzwijgend een nederlaag.
    chip = {"won": ("ok", "gewonnen"), "lost": ("gap", "verloren"), "void": ("", "inzet terug")}
    rows = "\n        ".join(
        f'<tr><td class="comp">{esc(e["label"])}</td><td class="num">{esc(e["score"])}</td>'
        f'<td><span class="chip {chip.get(e.get("result"), ("gap", "verloren"))[0]}">'
        f'{chip.get(e.get("result"), ("gap", "verloren"))[1]}</span></td></tr>'
        for e in entries)
    table = f'''
  <div class="tablewrap" style="margin-bottom:22px">
    <table>
      <thead><tr><th>Afgewikkelde bet</th><th>Uitslag</th><th>Resultaat</th></tr></thead>
      <tbody>
        {rows}
      </tbody>
    </table>
  </div>''' if entries else ""

    if not stats["settled"]:
        verdict = ('<p class="prose">Er is nog geen enkele bet afgewikkeld, dus over de kwaliteit '
                   'valt nog niets te zeggen.</p>')
    else:
        own, market = stats["brier_own"], stats["brier_market"]
        if own is None or market is None:
            verdict = ""
        elif own < market:
            verdict = (f'<div class="callout"><p class="prose"><strong>De cijferregel om op te '
                       f'letten.</strong> Er is één getal dat op termijn zegt of dit werkt: of mijn '
                       f'kansinschatting scherper is dan die van de bookmaker. Op dit moment is die '
                       f'van mij beter ({own:.3f} tegen {market:.3f} — lager is beter). Bij '
                       f'{stats["settled"]} wedstrijden is dat nog geen bewijs, maar het staat de '
                       f'goede kant op.</p></div>')
        else:
            verdict = (f'<div class="callout warn"><p class="prose"><strong>De cijferregel om op te '
                       f'letten.</strong> Er is één getal dat op termijn zegt of dit werkt: of mijn '
                       f'kansinschatting scherper is dan die van de bookmaker. Op dit moment is die '
                       f'van de bookmaker beter ({market:.3f} tegen mijn {own:.3f} — lager is beter). '
                       f'Bij {stats["settled"]} wedstrijden is dat ruis, maar het is de goede meter, '
                       f'en hij staat nu in het rood.</p></div>')
    note = (note or "").strip()
    if note:
        reflectie = f'<div class="callout"><p class="prose">{inline(note)}</p></div>'
    elif entries:
        reflectie = ('<span class="act act-missing"><strong>Reflectie ontbreekt</strong> — er zijn '
                     'bets afgewikkeld, dus hier hoort <code>settled_note</code> in het '
                     'prosebestand te staan: liepen die wedstrijden zoals voorgerekend, wat deden '
                     'de poorten, zat er een patroon in (§3 Stage 0).</span>')
    else:
        reflectie = ""
    return f'''
<section>
  <div class="sectionhead">
    <span class="eyebrow">Eerlijke stand</span>
    <h2>Hoe het tot nu toe gaat</h2>
  </div>{table}
  <div class="stack g16 measure">
    {reflectie}
    {verdict}
  </div>
</section>'''


def render(run_id: str, day: date, picks: list[dict], all_picks: list[dict],
           state: dict, prose: dict) -> str:
    labels = prose.get("coverage_labels", {})
    stats = ledger_summary(all_picks)
    comps = normalise_competitions(state)
    # 25 nov 2026 — DEZE TELLER IS GEREPAREERD EN HET WAS EEN STILLE ONWAARHEID. Hij luidde
    # `status != "GEEN WEDSTRIJD"` en dat klopte zolang er VIER statussen waren. Sinds §5 op
    # 19 nov 2026 een vijfde kreeg (`BUITEN DE RUNLIJST`, voor de zes bekers die van 1 juli t/m
    # 31 december niet op de runlijst staan) telde hij die zes mee als "actief": op 25 november
    # stond er "8 competities actief" bovenaan het dagrapport terwijl er TWEE speelden. Dat is
    # dezelfde faalvorm als de overige stille administratiefouten van §9 — niets klaagt, en het
    # getal leest als een meting. Een competitie die niet op de runlijst staat, is per definitie
    # niet actief; een competitie met duels die buiten het dagbudget vielen of zonder kansbron
    # bleven, is dat wél (er is naar gekeken).
    NIET_ACTIEF = {"GEEN WEDSTRIJD", "BUITEN DE RUNLIJST"}
    active = sum(1 for r in comps.values() if r.get("status") not in NIET_ACTIEF)
    matches = sum(len(r.get("matches", [])) for r in comps.values())
    # De bets zelf ook op score tonen, zodat de volgorde daar niet afwijkt van de topselectie.
    ranked_picks = [p for group in rank_picks(picks, day) for p in group] if picks else picks
    # Winst / verlies / inzet terug, op verzoek van de gebruiker (15 nov 2026): "228/492" liet
    # niet zien dat de picks met inzet terug buiten de noemer vallen.
    record = (f'{stats["won"]} / {stats["lost"]} / {stats["void"]}'
              if stats["settled"] or stats["void"] else "–")
    record_colour = ' style="color:var(--neg)"' if stats["settled"] and not stats["won"] else ""
    started = prose.get("started")
    verdict = prose.get("verdict") or (
        f'Van <b>{matches} wedstrijden</b> in <b>{active} competities</b> '
        f'{"blijft er <b>1 bet</b> over" if len(picks) == 1 else f"blijven er <b>{len(picks)} bets</b> over"}.')

    gloss = "\n    ".join(
        f'<div class="term"><dt>{esc(t)}</dt><dd>{d}</dd></div>' for t, d in GLOSSARY)

    truncated = prose.get("truncated", 0)
    # De cap is dagafhankelijk (30 op ma-do, 35 op vr-zo, _shared-rules.md §0). Tot 4 sep 2026
    # stond hier hard "30", waardoor het dagrapport op een vrijdag met 35 toegestane analyses
    # een ander getal noemde dan de run zelf had gebruikt.
    cap = max_deep_analyses(day)
    trunc_line = (f'<p class="prose measure" style="margin-top:20px">Er is <strong>niets weggelaten '
                  f'wegens tijdgebrek</strong>: er mogen er {cap} per run diep worden bekeken en het '
                  f'waren er {matches}.</p>') if not truncated else (
        f'<p class="prose measure" style="margin-top:20px"><strong>{truncated} wedstrijden zijn '
        f'afgekapt</strong> omdat er per run maximaal {cap} diep bekeken kunnen worden.</p>')

    # DOCTYPE en `claude:search` zijn op 26 dec 2026 bijgeschreven. De Artifact-server eist een
    # document dat als HTML leest en vraagt om een korte beschrijving vlak na de <title>; tot die
    # datum begon de pagina met <title> en had ze geen beschrijving, waardoor de Artifact in de
    # galerij en in een linkvoorbeeld naamloos bleef. De tekst noemt alleen wat de pagina zelf ook
    # toont — geen namen, geen bedragen, geen persoonsgegevens.
    zoektekst = (f"Dagrapport van Run {run_id.upper()} over de voetbalwedstrijden van "
                 f"{nl_date(day)}. Toont de gepubliceerde weddenschappen met hun koers en "
                 f"onderbouwing, een dekkingstabel per competitie, wat net geen weddenschap werd, "
                 f"en de lopende stand van het logboek. Een leesbaar dagrapport, geen advies.")
    return f'''<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Run {run_id.upper()} — {nl_date(day)}</title>
<meta name="claude:search" content="{esc(zoektekst)}">
<style>{CSS}</style>
</head>
<body>

<div class="wrap">

<header>
  <div class="masthead">
    <h1>Run {run_id.upper()}</h1>
    <span class="date">{nl_date(day)}{f" · gedraaid om {esc(started)}" if started else ""}</span>
  </div>

  <div class="verdict">{prose_blocks(verdict, kop="h3")}</div>

  <div class="facts">
    <div class="fact"><span class="v num">{len(picks)}</span><span class="l">bets gepubliceerd</span></div>
    <div class="fact"><span class="v num">{matches}</span><span class="l">wedstrijden bekeken</span></div>
    <div class="fact"><span class="v num">{active}</span><span class="l">competities actief</span></div>
    <div class="fact"><span class="v num">{truncated}</span><span class="l">wedstrijden afgekapt</span></div>
    <div class="fact"><span class="v num"{record_colour}>{record}</span><span class="l">record tot nu toe</span><span class="s">(winst / verlies / inzet terug)</span></div>
  </div>
</header>

<section>
  <div class="sectionhead">
    <span class="eyebrow">Het antwoord</span>
    <h2>{"De bet" if len(picks) == 1 else f"De {len(picks)} bets" if picks else "Geen bets vandaag"}</h2>
  </div>
  {render_bets(ranked_picks, prose.get("bets", {}), labels, state)}
</section>
{render_shortlist(picks, prose.get("bets", {}), labels, day)}
{render_toplists(state, labels, day)}
{f'<div class="wrap-callout"><div class="callout"><p class="prose">{prose["next_best"]}</p></div></div>' if prose.get("next_best") else ""}
{render_near_misses(state, labels)}
{render_todo(prose.get("todo", []))}
{render_finding(prose.get("finding"))}
<section>
  <div class="sectionhead">
    <span class="eyebrow">Dekkingsrapportage</span>
    <h2>Wat er is bekeken, en wat niet</h2>
  </div>

  <p class="prose measure" style="margin-bottom:22px">Alle {len(comps)} competities uit de opdracht, elk met één status.</p>
  {render_coverage_intro(prose.get("coverage_notes", {}))}

  <div class="tablewrap">
    <table>
      <thead><tr><th>Competitie</th><th>Status</th><th>Toelichting</th></tr></thead>
      <tbody>
        {render_coverage(state, prose.get("coverage_notes", {}), labels)}
      </tbody>
    </table>
  </div>
  {render_coverage_ranked(state, labels)}
  {trunc_line}
</section>
{render_settled(prose.get("settled") or auto_settled(all_picks, day), stats, prose.get("settled_note") or "")}
<section>
  <div class="sectionhead">
    <span class="eyebrow">De termen</span>
    <h2>Wat al dat jargon betekent</h2>
  </div>
  <dl class="gloss">
    {gloss}
  </dl>
</section>

<footer>
  <p class="disc">{DISCLAIMER}</p>
  <p class="meta">Run {run_id.upper()} · {nl_date(day)} · {len(picks)} bets uit {matches} wedstrijden{f" · {esc(prose['sources'])}" if prose.get("sources") else ""}</p>
</footer>

</div>

</body>
</html>
'''


CSS = """
:root{
  --ground:#EBEEF2; --surface:#FFFFFF; --surface-2:#F4F6F9;
  --ink:#141A21; --ink-2:#3D4854; --muted:#68737F; --line:#D3DAE2; --line-soft:#E3E8EE;
  --accent:#96620F; --accent-ink:#7A4F0B; --accent-wash:#F6EDDC;
  --pos:#256B4E; --pos-wash:#E2EFE8;
  --neg:#9E3B33; --neg-wash:#F6E5E3;
  --hold:#5C6672; --hold-wash:#E7EBEF;
  --shadow:0 1px 2px rgba(20,26,33,.06), 0 8px 24px -12px rgba(20,26,33,.18);
}
@media (prefers-color-scheme:dark){
  :root:not([data-theme="light"]){
    --ground:#0C1117; --surface:#141B23; --surface-2:#1A222B;
    --ink:#E6EBF1; --ink-2:#B9C3CE; --muted:#8593A2; --line:#2A343F; --line-soft:#212A34;
    --accent:#D6A44B; --accent-ink:#E8BC6C; --accent-wash:#2A2313;
    --pos:#5FB48C; --pos-wash:#16281F;
    --neg:#D77A70; --neg-wash:#2B1917;
    --hold:#8B98A6; --hold-wash:#1D252E;
    --shadow:0 1px 2px rgba(0,0,0,.4), 0 8px 24px -12px rgba(0,0,0,.7);
  }
}
:root[data-theme="dark"]{
  --ground:#0C1117; --surface:#141B23; --surface-2:#1A222B;
  --ink:#E6EBF1; --ink-2:#B9C3CE; --muted:#8593A2; --line:#2A343F; --line-soft:#212A34;
  --accent:#D6A44B; --accent-ink:#E8BC6C; --accent-wash:#2A2313;
  --pos:#5FB48C; --pos-wash:#16281F;
  --neg:#D77A70; --neg-wash:#2B1917;
  --hold:#8B98A6; --hold-wash:#1D252E;
  --shadow:0 1px 2px rgba(0,0,0,.4), 0 8px 24px -12px rgba(0,0,0,.7);
}

*{box-sizing:border-box}
body{
  margin:0; background:var(--ground); color:var(--ink);
  font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
  font-size:17px; line-height:1.5; -webkit-font-smoothing:antialiased;
}
.prose{font-family:ui-serif,Georgia,"Iowan Old Style","Times New Roman",serif; font-size:1.02rem; line-height:1.62; color:var(--ink-2)}
.num{font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace; font-variant-numeric:tabular-nums}

.wrap{max-width:920px; margin:0 auto; padding:0 20px 80px}
section{margin-top:56px}
h1,h2,h3{text-wrap:balance; margin:0}
h2{font-size:1.5rem; font-weight:750; letter-spacing:-.018em}
p{margin:0}
.stack{display:flex; flex-direction:column}
.g16{gap:16px}
.measure{max-width:64ch}

.eyebrow{font-size:.7rem; font-weight:700; letter-spacing:.13em; text-transform:uppercase; color:var(--accent)}
.sectionhead{display:flex; flex-direction:column; gap:6px; padding-bottom:16px; border-bottom:2px solid var(--ink); margin-bottom:24px}

header{padding:44px 0 0}
.masthead{display:flex; flex-wrap:wrap; align-items:baseline; gap:12px 18px; padding-bottom:20px; border-bottom:1px solid var(--line)}
.masthead h1{font-size:clamp(1.9rem,5vw,2.6rem); font-weight:800; letter-spacing:-.032em; line-height:1.05}
.masthead .date{font-size:.95rem; color:var(--muted); font-weight:500}
.verdict{margin-top:22px; font-size:clamp(1.15rem,2.9vw,1.42rem); line-height:1.42; font-weight:600; letter-spacing:-.014em; max-width:34ch}
.verdict b{color:var(--accent-ink); font-weight:800}
/* 18 nov 2026: `verdict` en de voorbeschouwingen gaan door `prose_blocks`, dus een witregel in de
   prose is nu echt een alinea. Daarvoor liep alles in één <p> en stond er dus één lap tekst. */
.verdict p{margin:0 0 .5em; font-size:inherit; line-height:inherit; font-weight:inherit; max-width:none}
.verdict p:last-child{margin-bottom:0}
.verdict strong{color:var(--accent-ink); font-weight:800}
.verdict h3{margin:.7em 0 .3em; font-size:.8em; letter-spacing:-.01em}
/* De kopjes in een voorbeschouwing (§6c, besluit gebruiker 18 nov 2026: kopjes in plaats van een
   lap tekst). Ze staan in de tekst zelf en zijn iets anders dan de twee kopjes die `bet_data`
   boven de gegevensblokken zet. */
.why .prose-kop{margin:14px 0 -2px; font-size:.95rem; font-weight:700; letter-spacing:-.01em;
  text-transform:none; color:var(--ink)}
.why .prose-kop:first-child{margin-top:0}
.why p.slot{color:var(--muted); font-size:.92rem}

.facts{display:grid; grid-template-columns:repeat(auto-fit,minmax(132px,1fr)); gap:1px; background:var(--line-soft); border:1px solid var(--line-soft); border-radius:10px; overflow:hidden; margin-top:30px}
.fact{background:var(--surface); padding:14px 16px; display:flex; flex-direction:column; gap:3px}
.fact .v{font-size:1.5rem; font-weight:780; letter-spacing:-.03em}
.fact .l{font-size:.74rem; color:var(--muted); font-weight:600; letter-spacing:.02em}
.fact .s{font-size:.66rem; color:var(--muted); font-weight:500}

.bet{background:var(--surface); border:1px solid var(--line); border-radius:12px; box-shadow:var(--shadow); overflow:hidden}
.bet + .bet{margin-top:20px}
.bet-top{padding:20px 22px 18px; display:flex; flex-wrap:wrap; gap:14px 20px; align-items:flex-start; justify-content:space-between}
.bet-id{display:flex; flex-direction:column; gap:5px; min-width:min(100%,260px)}
.bet-meta{font-size:.78rem; color:var(--muted); font-weight:600; letter-spacing:.03em; text-transform:uppercase}
.bet-match{font-size:1.22rem; font-weight:760; letter-spacing:-.02em; line-height:1.25}
.bet-pick{display:inline-flex; align-items:center; gap:8px; align-self:flex-start; margin-top:4px;
  background:var(--accent-wash); color:var(--accent-ink); border:1px solid color-mix(in srgb,var(--accent) 30%,transparent);
  padding:5px 11px; border-radius:6px; font-size:.9rem; font-weight:700}
.price{text-align:right; display:flex; flex-direction:column; gap:2px; margin-left:auto}
.price .odds{font-size:2.1rem; font-weight:800; letter-spacing:-.04em; line-height:1}
.price .book{font-size:.8rem; color:var(--muted); font-weight:600}
/* 28 nov 2026 — de bruto koers bij een beurskoers (§5 eist beide getallen). Zie exchange_note. */
.price .book.exchange{font-weight:500; max-width:17rem; line-height:1.25; text-wrap:balance}

.probrow{display:grid; grid-template-columns:repeat(3,1fr); gap:1px; background:var(--line-soft); border-top:1px solid var(--line-soft); border-bottom:1px solid var(--line-soft)}
.prob{background:var(--surface-2); padding:13px 16px; display:flex; flex-direction:column; gap:2px}
.prob .l{font-size:.72rem; color:var(--muted); font-weight:650; letter-spacing:.02em}
.prob .v{font-size:1.28rem; font-weight:750; letter-spacing:-.025em}
.prob.hl .v{color:var(--accent-ink)}

.why{padding:18px 22px 22px; display:flex; flex-direction:column; gap:12px}
.why h4{margin:0; font-size:.72rem; font-weight:700; letter-spacing:.13em; text-transform:uppercase; color:var(--muted)}
.ctx{margin:0; display:grid; gap:6px; font-size:.86rem}
.ctx-row{display:grid; grid-template-columns:minmax(90px,max-content) 1fr; gap:10px}
.ctx dt{font-weight:650; color:var(--ink-2)}
.ctx dd{margin:0; color:var(--ink-2); overflow-wrap:anywhere}
@media (max-width:520px){.ctx-row{grid-template-columns:1fr; gap:0}}
/* De voetnoot onder de marktvorm-telling (17 okt 2026): kleiner dan de telling zelf, want ze
   zegt wat de cijfers NIET zijn en hoort de telling niet te overschreeuwen. */
.prose.micro{font-size:.78rem; color:var(--muted); margin:2px 0 0}
.risk{display:inline-flex; align-items:center; gap:7px; font-size:.82rem; font-weight:650; color:var(--ink-2)}
.dot{width:8px; height:8px; border-radius:50%; flex:none}
.dot.med{background:var(--accent)} .dot.high{background:var(--neg)}

.chip{display:inline-block; padding:3px 9px; border-radius:5px; font-size:.73rem; font-weight:700; white-space:nowrap}
.chip.ok{background:var(--pos-wash); color:var(--pos)}
/* De groene markering van §5: deze wedstrijd haalde alle poorten en zijn drempel, en alleen de
   lengte van de lijst hield hem tegen (besluit van de gebruiker, 18 nov 2026). */
tr.qualified{background:var(--pos-wash)}
tr.qualified td{border-top-color:var(--pos)}
tr.qualified .sl-match{color:var(--pos)}
.chip.none{background:var(--hold-wash); color:var(--hold)}
.chip.gap{background:var(--neg-wash); color:var(--neg)}
.chip.low{background:var(--pos-wash); color:var(--pos)}
.chip.med{background:var(--accent-wash); color:var(--accent-ink)}
.chip.high{background:var(--neg-wash); color:var(--neg)}
/* een getal onder de drempel: de reden dat de bet er niet is, dus visueel te vinden */
.num.below{color:var(--neg); font-weight:600}

.tablewrap{overflow-x:auto; border:1px solid var(--line); border-radius:10px; background:var(--surface)}
table{border-collapse:collapse; width:100%; font-size:.9rem; min-width:520px}
th{text-align:left; font-size:.7rem; text-transform:uppercase; letter-spacing:.08em; color:var(--muted); font-weight:700;
   padding:11px 16px; background:var(--surface-2); border-bottom:1px solid var(--line); white-space:nowrap}
td{padding:11px 16px; border-bottom:1px solid var(--line-soft); vertical-align:top}
tr:last-child td{border-bottom:0}
td.comp{font-weight:640; white-space:nowrap}
td.note{color:var(--ink-2); font-size:.86rem}

/* Topselectie: de rangschikking van §5, zodat "welke zou ik spelen" een antwoord krijgt. */
table.shortlist{min-width:640px}
table.shortlist td{vertical-align:middle}
td.rank{font-size:1.05rem; font-weight:700; color:var(--accent-ink); width:1%}
.sl-match{display:block; font-weight:660; letter-spacing:-.01em}
.sl-pick{display:block; font-size:.82rem; color:var(--muted); margin-top:3px}
.wrap-callout{max-width:var(--measure, 68ch); margin:24px auto 0}

.todo{display:flex; flex-direction:column; gap:1px; background:var(--line-soft); border:1px solid var(--line-soft); border-radius:10px; overflow:hidden}
.task{background:var(--surface); padding:16px 18px; display:flex; gap:14px; align-items:flex-start}
.tick{width:22px; height:22px; border-radius:5px; border:2px solid var(--line); flex:none; margin-top:1px; display:grid; place-items:center; color:var(--muted); font-size:.72rem; font-weight:800}
.tick.done{background:var(--pos-wash); border-color:var(--pos); color:var(--pos)}
.task .body{display:flex; flex-direction:column; gap:4px}
.task .t{font-weight:680; letter-spacing:-.008em}
.task .d{font-size:.88rem; color:var(--ink-2)}
.when{font-size:.74rem; font-weight:700; color:var(--accent-ink); background:var(--accent-wash); padding:2px 8px; border-radius:4px; align-self:flex-start; margin-top:2px}
.act{font-size:.87rem; margin-top:8px; padding:9px 12px; border-radius:7px; border-left:3px solid var(--line); background:var(--surface-2); color:var(--ink)}
.act strong{font-weight:800}
.act.you{border-left-color:var(--accent); background:var(--accent-wash); color:var(--accent-ink)}
.act.you strong{color:var(--accent-ink)}
.act.decide{border-left-color:var(--accent); background:var(--accent-wash); color:var(--accent-ink)}
.act.me{border-left-color:var(--line); background:var(--surface-2); color:var(--muted)}
.act.act-missing{border-left-color:var(--neg); background:var(--neg-wash); color:var(--neg)}

.gloss{display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,290px),1fr)); gap:1px; background:var(--line-soft); border:1px solid var(--line-soft); border-radius:10px; overflow:hidden}
.term{background:var(--surface); padding:16px 18px; display:flex; flex-direction:column; gap:6px}
.term dt{font-weight:720; font-size:.95rem; letter-spacing:-.01em}
.term dd{margin:0; font-size:.88rem; color:var(--ink-2); line-height:1.55}
.term dd em{color:var(--muted); font-style:normal}

.callout{border-left:3px solid var(--accent); background:var(--surface); padding:18px 20px; border-radius:0 10px 10px 0; display:flex; flex-direction:column; gap:10px}
.callout.warn{border-left-color:var(--neg)}

footer{margin-top:64px; padding-top:24px; border-top:1px solid var(--line); display:flex; flex-direction:column; gap:10px}
footer .disc{font-size:.92rem; color:var(--ink-2); font-style:italic; max-width:62ch}
footer .meta{font-size:.78rem; color:var(--muted)}
a{color:var(--accent-ink)}
:focus-visible{outline:2px solid var(--accent); outline-offset:2px}
"""


# ---------------------------------------------------------------------------
# Markdown-uitvoer (toegevoegd 14 okt 2026, na een onbereikbare Artifact)
# ---------------------------------------------------------------------------
#
# WAAROM DIT BESTAAT. Het dagrapport van §6c wordt als Artifact gepubliceerd, en die pagina wordt
# niet op claude.ai zelf gerenderd maar in een sandbox op een eigen subdomein per pagina onder
# `claudeusercontent.com`. Op 14 oktober 2026 bleek dat subdomein voor Run A tweemaal niet te
# resolven in de browser van de gebruiker (`DNS_PROBE_FINISHED_NXDOMAIN`), terwijl het dagrapport
# van Run B van diezelfde dag — zelfde account, zelfde bovendomein, zelfde vorm van hostnaam — wél
# opende. Een tweede, verse Artifact met een nieuw intern id gaf dezelfde fout, dus "opnieuw
# publiceren" is geen oplossing en de oorzaak is van buiten de repo niet vast te stellen.
#
# Het dagrapport is het enige dat de gebruiker werkelijk leest (§6c), dus een route die alleen
# werkt zolang die sandbox-host resolved is één route te weinig. Deze functie zet de ál gerenderde
# HTML om naar Markdown, zodat GitHub hem op github.com kan weergeven — geen sandbox, geen extra
# host, en bereikbaar met niets meer dan een gewone browser.
#
# DE OMZETTING GAAT OPZETTELIJK VIA DE HTML EN NIET VIA DE DATA. §6c verbiedt het dagrapport over
# te typen, omdat twee rapporten van dezelfde run dan uiteen gaan lopen. Een tweede renderer die
# uit `picks.jsonl` en `data/run-state/` zijn eigen Markdown bouwt is precies dat: twee paden die
# los van elkaar bijgewerkt moeten worden. Door `render()` te nemen en die uitvoer te vertalen is
# er één bron van inhoud en kan het verschil tussen de twee bestanden nooit meer zijn dan opmaak.
# Het HTML is bovendien ons eigen, gegenereerde HTML met een vaste vorm, dus een kleine, op die
# vorm toegesneden omzetter is hier betrouwbaar waar een algemene converter dat niet zou zijn.

import html as _html
from html.parser import HTMLParser as _HTMLParser


class _MarkdownWriter(_HTMLParser):
    """Zet de HTML van `render()` om naar Markdown. Alleen de tags die daarin voorkomen."""

    SKIP = {"style", "script", "title"}
    HEADING = {"h1": "# ", "h2": "## ", "h3": "### ", "h4": "#### ", "h5": "##### ",
               "h6": "###### "}
    #: spans die in de HTML elk op hun eigen regel of in hun eigen vakje staan (een cijfer met
    #: zijn label, de kop van een bet, een regel uit de topselectie). Zonder scheiding plakken ze
    #: in Markdown aan elkaar: "3bets gepubliceerd" in plaats van "3 bets gepubliceerd".
    BLOCK_SPANS = {"v", "l", "odds", "book", "bet-meta", "bet-match", "bet-pick",
                   "sl-match", "sl-pick", "date", "risk", "t", "d", "when", "tick"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.buf: list[str] = []
        self.skip_depth = 0
        self.classes: list[set[str]] = []
        # tabelstaat: rijen verzamelen tot </table>, dan in één keer uitschrijven
        self.table: list[list[str]] | None = None
        self.row: list[str] | None = None
        self.in_header_row = False
        self.header_len = 0
        # definitielijsten (de contextblokken onder elke bet)
        self.dl_depth = 0
        self.dt_text = ""
        self.in_dt = False

    # -- hulpjes ----------------------------------------------------------
    def _flush(self, prefix: str = "") -> None:
        text = "".join(self.buf).strip()
        self.buf = []
        if not text:
            return
        # losse witruimte binnen een alinea platslaan, maar expliciete regeleindes behouden
        parts = [" ".join(seg.split()) for seg in text.split("\n")]
        text = "\n".join(p for p in parts)
        self.out.append(prefix + text)

    def _cell(self, text: str) -> str:
        # een pipe in een cel breekt de Markdown-tabel; een regeleinde ook
        return " ".join(text.split()).replace("|", "\\|")

    # -- tags -------------------------------------------------------------
    def handle_starttag(self, tag, attrs):
        if self.skip_depth:
            self.skip_depth += 1
            return
        if tag in self.SKIP:
            self.skip_depth = 1
            return
        attr = dict(attrs)
        cls = set((attr.get("class") or "").split())
        self.classes.append(cls)

        if tag == "br":
            self.buf.append("\n")
        elif tag in ("b", "strong"):
            self.buf.append("**")
        elif tag in ("i", "em"):
            self.buf.append("*")
        elif tag == "table":
            self._flush()
            self.table = []
        elif tag == "tr":
            self.row = []
        elif tag in ("th", "td"):
            self.buf = []
            self.in_header_row = self.in_header_row or tag == "th"
        elif tag == "dl":
            self._flush()
            self.dl_depth += 1
        elif tag == "dt":
            self.buf = []
            self.in_dt = True
        elif tag == "dd":
            self.buf = []
        elif tag in self.HEADING or tag in ("p", "section", "header", "footer", "div", "span"):
            if tag in self.HEADING or tag in ("p", "section", "header", "footer"):
                self._flush()

    def handle_endtag(self, tag):
        if self.skip_depth:
            self.skip_depth -= 1
            return
        cls = self.classes.pop() if self.classes else set()

        if tag in ("b", "strong"):
            self.buf.append("**")
        elif tag in ("i", "em"):
            self.buf.append("*")
        elif tag in ("th", "td"):
            if self.row is not None:
                self.row.append(self._cell("".join(self.buf)))
            self.buf = []
        elif tag == "tr":
            if self.table is not None and self.row:
                self.table.append(self.row)
                if self.in_header_row and self.header_len == 0:
                    self.header_len = len(self.row)
            self.row = None
            self.in_header_row = False
        elif tag == "table":
            self._write_table()
        elif tag == "dt":
            self.dt_text = self._cell("".join(self.buf))
            self.buf = []
            self.in_dt = False
        elif tag == "dd":
            body = " ".join("".join(self.buf).split())
            self.buf = []
            if self.dt_text or body:
                self.out.append(f"- **{self.dt_text}** — {body}" if self.dt_text else f"- {body}")
            self.dt_text = ""
        elif tag == "dl":
            self.dl_depth = max(0, self.dl_depth - 1)
        elif tag in self.HEADING:
            # een `eyebrow`-span is een bovenkopje; die is al als losse regel weggeschreven
            self._flush(self.HEADING[tag])
        elif tag in ("p", "section", "header", "footer"):
            self._flush("> " if "disc" in cls else "")
        elif tag == "div" and "task" in cls:
            self._flush()
        elif tag == "span":
            if "eyebrow" in cls:
                # bovenkopje boven een sectiekop: als cursieve regel, niet als kale tekst
                self._flush()
                if self.out and not self.out[-1].startswith("*"):
                    self.out[-1] = f"*{self.out[-1]}*"
            elif cls & self.BLOCK_SPANS:
                self.buf.append(" ")

    def handle_data(self, data):
        if self.skip_depth:
            return
        if self.table is not None and self.row is None:
            return                      # witruimte tussen de rijen van een tabel
        self.buf.append(data)

    # -- tabellen ---------------------------------------------------------
    def _write_table(self):
        rows, self.table = self.table or [], None
        n = max((len(r) for r in rows), default=0)
        if not rows or not n:
            self.header_len = 0
            return
        head = rows[0] if self.header_len else [""] * n
        body = rows[1:] if self.header_len else rows
        pad = lambda r: r + [""] * (n - len(r))
        lines = ["| " + " | ".join(pad(head)) + " |",
                 "| " + " | ".join(["---"] * n) + " |"]
        lines += ["| " + " | ".join(pad(r)) + " |" for r in body]
        self.out.append("\n".join(lines))
        self.header_len = 0

    def result(self) -> str:
        self._flush()
        blocks, prev = [], None
        for block in self.out:
            if not block or block == prev:
                continue
            blocks.append(block)
            prev = block
        return "\n\n".join(blocks) + "\n"


def to_markdown(page: str, *, bron: str = "") -> str:
    """De HTML van `render()` als Markdown, voor weergave op github.com.

    `bron` komt bovenaan als regel met de herkomst, zodat een lezer die dit bestand los
    tegenkomt weet dat de HTML-pagina het origineel is en dit de omzetting ervan.
    """
    writer = _MarkdownWriter()
    writer.feed(page)
    body = writer.result()
    kop = f"<!-- Automatisch omgezet uit {bron} door scripts/report.py --markdown. Niet met de hand bijwerken. -->\n\n" if bron else ""
    return kop + body


def _selftest() -> int:
    """Controles op de gerangschikte dekkingstabel van §5 (besluit gebruiker, 18 nov 2026).

    Geen netwerk, geen repo nodig. Wat hier wordt vastgepind is precies wat de gebruiker heeft
    gevraagd en wat anders stil kan wegvallen: dat een gekwalificeerde-niet-gepubliceerde
    selectie **bovenaan** staat en **groen** is, dat de rest daarna op score staat, en dat een
    wedstrijd zonder doorgerekende selectie onderaan komt met een streepje in plaats van een nul.
    """
    from datetime import date as _date
    state = {"competitions": {"Testcompetitie": {"status": "GEANALYSEERD", "matches": [
        # Lager dan de eerste op score, maar hij haalde alles -> moet tóch bovenaan, groen.
        {"match": "Groen – Gekwalificeerd", "competition": "Testcompetitie", "tier": "FULL",
         "bet": False,
         "all_candidates": [{"market": "1X2", "selection": "1", "odds": 2.0, "edge_pp": 9.0,
                             "my_prob": 0.50, "failed_gate": "lijstlengte"}]},
        # Hoogste score van de run, maar viel op een poort af -> geen markering.
        {"match": "Hoog – Afgevallen", "competition": "Testcompetitie", "tier": "FULL",
         "bet": False,
         "all_candidates": [{"market": "Over/Under", "selection": "Over 2.5", "odds": 1.9,
                             "edge_pp": 20.0, "my_prob": 0.60,
                             "failed_gate": "tweede_methode"}]},
        {"match": "Laag – Afgevallen", "competition": "Testcompetitie", "tier": "LIGHT",
         "bet": False,
         "all_candidates": [{"market": "1X2", "selection": "2", "odds": 3.0, "edge_pp": 4.0,
                             "my_prob": 0.30, "failed_gate": "edge"}]},
        # Niets doorgerekend -> onderaan, streepje, geen nul.
        {"match": "Geen – Cijfers", "competition": "Testcompetitie", "tier": "NONE",
         "bet": False, "reason": "geen onafhankelijke kansbron", "all_candidates": []},
        # Een gepubliceerde bet hoort hier NIET in; die staat in de topselectie.
        {"match": "Gepubliceerd – Bet", "competition": "Testcompetitie", "tier": "FULL",
         "bet": True,
         "all_candidates": [{"market": "1X2", "selection": "1", "odds": 2.0, "edge_pp": 30.0,
                             "my_prob": 0.60}]},
    ]}}}
    html = render_coverage_ranked(state, {})
    volgorde = re.findall(r'class="sl-match">([^<]+)<', html)
    assert volgorde == ["Groen – Gekwalificeerd", "Hoog – Afgevallen", "Laag – Afgevallen",
                        "Geen – Cijfers"], volgorde
    assert "Gepubliceerd – Bet" not in html, "een gepubliceerde bet hoort in de topselectie"
    groen = re.findall(r'<tr class="qualified">.*?class="sl-match">([^<]+)<', html, re.S)
    assert groen == ["Groen – Gekwalificeerd"], groen
    assert html.count('chip ok') == 1, "precies één groene markering"
    assert "alleen de lijst was vol" in html
    assert ">—<" in html, "een wedstrijd zonder selectie krijgt een streepje, geen nul"
    assert "De <strong>bovenste 1</strong>" in html

    # Zonder gekwalificeerde selectie: geen enkele markering, en de tekst zegt dat met zoveel
    # woorden in plaats van de alinea weg te laten.
    state2 = {"competitions": {"T": {"status": "GEANALYSEERD", "matches": [
        {"match": "A – B", "competition": "T", "tier": "FULL", "bet": False,
         "all_candidates": [{"market": "1X2", "selection": "1", "odds": 2.0, "edge_pp": 5.0,
                             "my_prob": 0.4, "failed_gate": "edge"}]}]}}}
    html2 = render_coverage_ranked(state2, {})
    assert 'class="qualified"' not in html2 and "chip ok" not in html2
    assert "Geen daarvan is groen gemarkeerd" in html2

    # Nul bekeken wedstrijden -> GEEN lege string, maar een uitgeschreven lege stand.
    # Gewijzigd 19 nov 2026, op aanwijzing van de gebruiker: de rangschikking verdween op een dag
    # zonder wedstrijden stilzwijgend van de pagina, en dan is van buiten af niet te zien of er
    # niets afviel of dat de tabel niet is gebouwd. Zelfde eis als §5 aan "Net niet" stelt.
    leeg = render_coverage_ranked({"competitions": {}}, {})
    assert leeg and "Er viel vandaag niets buiten de boot" in leeg, leeg
    assert "<table" not in leeg, "geen lege tabel, wel een uitleg"
    # En de sectie "Net niet" blijft óók staan bij nul kandidaten (§5: verplicht, juist dan).
    nm_leeg = render_near_misses({"competitions": {}}, {})
    assert "Net niet" in nm_leeg and "Wat er wél in beeld was" in nm_leeg, nm_leeg
    assert "geen enkele kandidaat" in nm_leeg, nm_leeg
    assert "<tbody" not in nm_leeg, "geen lege tabel, wel een uitleg"

    # De scoreformule is die van §1a: edge x kans x (FULL 1.0 | LIGHT 0.5).
    s_full = match_suitability({"tier": "FULL", "all_candidates": [
        {"edge_pp": 10.0, "my_prob": 0.5}]})
    s_light = match_suitability({"tier": "LIGHT", "all_candidates": [
        {"edge_pp": 10.0, "my_prob": 0.5}]})
    assert s_full and abs(s_full[0] - 5.0) < 1e-9, s_full
    assert s_light and abs(s_light[0] - 2.5) < 1e-9, s_light
    assert match_suitability({"tier": "NONE", "all_candidates": []}) is None

    # De lijstlengte komt uit ranking en nergens anders meer (18 nov 2026).
    assert max_shortlist(_date(2026, 11, 18)) == 3
    assert [max_shortlist(_date(2026, 11, d)) for d in (19, 20, 21, 22)] == [2, 3, 5, 4]

    # --- prose_blocks: de fout die op 18 nov 2026 is gevonden -----------------------------
    # Een witregel MOET een alinea worden. Dat deed de pagina tot die datum niet: zes alinea's
    # prose kwamen als één <p> op de pagina, en dat was de "grote lap tekst".
    drie = prose_blocks("Eerste alinea.\n\nTweede alinea.\n\nDerde alinea.")
    assert drie.count("<p class=\"prose\">") == 3, drie
    assert prose_blocks("Eén alinea.").count("<p") == 1
    assert prose_blocks("") == "" and prose_blocks(None) == ""

    # Een `##`-kopje wordt een kopje en geen alinea met sterretjes of hekjes erin.
    mk = prose_blocks("## Acht duels zonder de nul\n\nDe bezoekers hielden de nul niet.")
    assert '<h5 class="prose-kop">Acht duels zonder de nul</h5>' in mk, mk
    assert "##" not in mk and mk.count("<p") == 1
    assert '<h3 class="prose-kop">Kop</h3>' in prose_blocks("### Kop\n\nTekst.", kop="h3")

    # Markdown-nadruk werkte NIET en kwam letterlijk op de pagina (ook in het dagrapport van
    # Run A van 18 nov zelf). Beide vormen horen nu te werken.
    assert "<strong>vet</strong>" in prose_blocks("Dit is **vet** in een zin.")
    assert "<em>schuin</em>" in prose_blocks("Dit is *schuin* in een zin.")
    assert "**" not in prose_blocks("**Helemaal vet.** En verder.")
    # De letterlijke <b>-tags van de oude prosebestanden blijven werken.
    assert "<b>oud</b>" in prose_blocks("Een <b>oud</b> nadrukveld.")
    # Een los sterretje en een getal als 2*3 mogen geen cursief maken.
    assert "<em>" not in prose_blocks("Een * los sterretje en 2*3 blijven staan.")
    # HTML uit de prose wordt nog steeds geëscapet — `inline` blijft de poort.
    assert "&lt;script&gt;" in prose_blocks("Een <script> tag.")

    # Een blok dat helemaal cursief is, is de verantwoordingsregel van §6c punt 6.
    slot = prose_blocks("Gewone alinea.\n\n*Hij staat hier omdat het verschil het grootst is.*")
    assert 'class="prose slot"' in slot, slot
    assert slot.count('class="prose"') == 1

    print("Zelftest geslaagd — 36 controles.")
    return 0


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "selftest":
        return _selftest()
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--run", required=True, choices=["A", "B", "C", "a", "b", "c"])
    parser.add_argument("--date", required=True, help="YYYY-MM-DD")
    parser.add_argument("-o", "--output", help="standaard runs/<datum>-run-<id>.html")
    parser.add_argument("--markdown", action="store_true",
                        help="schrijf ook runs/<datum>-run-<id>.dagrapport.md, omgezet uit "
                             "dezelfde HTML, voor weergave op github.com (zie to_markdown)")
    parser.add_argument("--nieuw", action="store_true",
                        help="de opmaak van 2027 op een oudere dag; alleen voor een proef, met -o en --prose")
    parser.add_argument("--prose", help="ander prosebestand dan runs/<datum>-run-<id>.prose.json")
    args = parser.parse_args()

    run_id = args.run.lower()
    day = date.fromisoformat(args.date)

    state_path = STATE_DIR / f"{day.isoformat()}-run-{run_id}.json"
    if not state_path.exists():
        raise SystemExit(f"Geen voortgangsbestand: {state_path}. Draai eerst de run.")
    state = json.loads(state_path.read_text())

    all_picks = ledger.load_picks()
    # `void` staat voor een pick die is teruggetrokken vóór aftrap (10 aug 2026: een bet die was
    # gepubliceerd onder een regelset waar poort 5 nog uit ontbrak). Zo'n regel blijft in het
    # logboek staan omdat hij wél is verstuurd, maar hij mag niet als speelbare bet op de pagina
    # komen — dan leest de lezer een advies dat is ingetrokken.
    picks = [p for p in all_picks
             if p.get("run", "").lower() == run_id and p.get("run_date") == day.isoformat()
             and p.get("result") != "void"]

    prose_path = Path(args.prose) if args.prose else RUNS_DIR / f"{day.isoformat()}-run-{run_id}.prose.json"
    if prose_path.exists():
        prose = json.loads(prose_path.read_text())
    else:
        prose = {}
        print(f"Let op: geen {prose_path.name} — de pagina komt zonder de verhalende stukken.")

    out = Path(args.output) if args.output else RUNS_DIR / f"{day.isoformat()}-run-{run_id}.html"
    # Vanaf 1 jan 2027 het vereenvoudigde rapport (besluit van de gebruiker, 30 dec 2026; §6h).
    import dagrapport
    nieuw = day >= dagrapport.BINDS_FROM or args.nieuw
    page = (dagrapport if nieuw else sys.modules[__name__]).render(run_id, day, picks, all_picks, state, prose)
    out.write_text(page)
    print(f"{out} geschreven — {len(picks)} bet(s), "
          f"{len(state.get('competitions', {}))} competities.")
    if args.markdown:
        md = out.with_suffix("").with_suffix(".dagrapport.md") \
            if out.suffix == ".html" else Path(str(out) + ".dagrapport.md")
        if not args.output:
            md = RUNS_DIR / f"{day.isoformat()}-run-{run_id}.dagrapport.md"
        md.write_text(to_markdown(page, bron=out.name))
        print(f"{md} geschreven — zelfde inhoud, omgezet uit de HTML (§6c: niet overtypen).")
    print("Publiceer hem daarna als Artifact en zet de link in de notificatie.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
