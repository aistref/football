"""Tel de kopjes, de AI-tells en de herhaalde vormen in de voorbeschouwingen van een run.

Hoort bij §6c, "Minder AI-tells" (7 nov 2026, op verzoek van de gebruiker, bindend vanaf 8 nov
2026). Die regel is op de vijf voorbeschouwingen van 7 november gemeten, en dit script is de
meting zelf, zodat een volgende run niet op zijn gevoel hoeft af te gaan.

**LET OP — DE KOPJESREGEL IS OP 18 NOV 2026 OMGEDRAAID** en bindt vanaf 19 nov 2026. Waar hier
eerst `"kopjes": 0` stond, staat nu `"kopjes_min": 3`: de gebruiker wil kopjes in plaats van een
lap tekst. Alle andere tellers staan onveranderd. Zie `KOPJES_OMGEDRAAID` hieronder voor het
volledige besluit en voor wat er juist níet mee verandert.

    python3 scripts/prosecheck.py --date 2026-11-08 --run a
    python3 scripts/prosecheck.py selftest        # geen netwerk, geen repo nodig

**Dit is een hulpmiddel en geen poort.** Anders dan `progress.py verify` — dat groen moet zijn
vóór de commit (§6b-5b) — blokkeert dit niets. Het kan namelijk precies het ergste geval niet
zien: vijf teksten die met ándere woorden toch hetzelfde sjabloon volgen. Een tekst die hier
groen door komt, kan nog steeds vijf keer dezelfde vorm hebben. De exitcode is 1 zodra er iets
boven de norm staat, want een controle die altijd 0 teruggeeft is makkelijk te negeren — maar
een run wordt er niet door tegengehouden en hoort er zelf naar te kijken.

Wat het meet, en waarom precies dit:

* **kopjes** — `#`-kopjes en vetgedrukte aanhefregels, en er moeten er nu **minstens drie** zijn
  (norm `kopjes_min` = 3, omgedraaid op 18 nov 2026). Tot die datum was de norm nul. Op 7 nov
  waren het er nul en zat het probleem volledig in de taal, niet in de opmaak — dat is precies
  waarom deze teller omgedraaid kón worden zonder het besluit van 7 november aan te tasten.
* **tussenkopjes in woorden** — alinea's die openen met hun eigen onderwerp als label.
* **herhaalde vormen** — dezelfde opener of dezelfde zinswending in meerdere teksten van één
  dag. Dit is de belangrijkste teller: op 7 nov kwamen twee formuleringen in **vijf van de vijf**
  teksten letterlijk voor.
* **tells** — de lijst uit §6c, met de gemeten aantallen van 7 nov als vertrekpunt.
* **rekenjargon** — de woorden die §6c sinds 17 okt al verbiedt (`procentpunt`, `drempel`,
  `edge`, …). Daar was nog geen controle op.
* **lengte** — 300 tot 600 woorden (§6c).

De norm per tekst staat in `NORM`; de nulmeting van 7 november staat in `BASELINE_7_NOV` en is
alleen bedoeld om te kunnen zien of het beter wordt.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

# --------------------------------------------------------------------------- norm

NORM = {
    "kopjes_min": 3,        # MINSTENS drie kopjes — omgedraaid op 18 nov 2026, zie KOPJES_OMGEDRAAID
    "em_dash": 2,           # per voorbeschouwing; op 7 nov was het gemiddeld 5,2
    "label_openers": 0,     # alinea's die met hun rubriek als opschrift beginnen
    "tells": 3,             # alle tells samen, per voorbeschouwing
    "jargon": 0,            # rekenwoorden die §6c sinds 17 okt verbiedt
    "woorden_min": 300,
    "woorden_max": 600,
}

#: Vanaf deze dag geldt `kopjes_min`. Vóór die dag gold het omgekeerde (`kopjes` = 0), dus een
#: hermeting van de voorbeschouwingen van 7 t/m 17 november hoort op de oude norm te lopen.
KOPJES_BINDS_FROM = "2026-11-19"

#: Vanaf deze dag gelden `SECTIE_NORM` en `TOTAAL_NORM` — de verhalende secties van het
#: prosebestand, niet alleen de voorbeschouwingen. Zie `VERHAAL_BINDT` hieronder.
VERHAAL_BINDS_FROM = "2026-12-13"

#: Woordbudget per verhalende sectie van `<datum>-run-<x>.prose.json`, en voor het geheel.
#: Gemeten op Run A van 12 dec 2026: 3843 woorden prose, 7244 woorden op de gerenderde pagina.
#: Deze norm is ongeveer een derde daarvan. Het zijn PLAFONDS en geen streefwaarden: korter mag
#: altijd, en een sectie die niets te melden heeft hoort één regel te zijn.
SECTIE_NORM = {
    "verdict": 170,
    "settled_note": 110,
    "coverage_notes": 140,
    "finding": 200,          # PER bevinding, niet voor alle bevindingen samen
    "next_best": 190,
    "todo": 80,              # PER actiepunt (titel + action + detail samen)
    "sources": 110,
}

#: Voor het hele prosebestand samen, voorbeschouwingen NIET meegerekend (die hebben hun eigen
#: norm van 300-600 woorden per bet). Plus de twee tellers die op 12 dec het hardst uit de band
#: liepen: 38 em-dashes en 19 vetgedrukte stukken over het hele bestand.
#: `woorden` moet HALEN wat `SECTIE_NORM` toestaat, anders is de norm zichzelf tegen te spreken.
#: Bij twee bevindingen en drie actiepunten is de som van de sectieplafonds
#: 170 + 110 + 140 + 190 + 110 + 2x200 + 3x80 = 1360, dus 1400 is het eerste ronde getal dat
#: een volle dag toelaat zonder dat een sectie binnen haar eigen plafond tóch te lang is. Bij de
#: eerste poging stond hier 1200 tegen een somplafond van 1480: dat is een norm die niet te
#: halen is zonder een sectie te laten vallen, en zo'n norm leert je hem te negeren.
TOTAAL_NORM = {
    "woorden": 1400,
    "em_dash": 6,
    "vet": 8,
    "tells_per_sectie": 1,
    "max_bevindingen": 3,
}

VERHAAL_BINDT = """De stijlregel geldt vanaf 13 dec 2026 voor het HELE prosebestand, niet alleen
voor de voorbeschouwingen. Besluit van de gebruiker, 12 dec 2026:

> *"Kun je vanaf morgen in alle runs minder tekst gebruiken. Ik vind het veel om te lezen, maar
> lees ook veel AI-tells. Lukt het je om de rapporten in te korten en beter leesbaar te maken?"*

**Waarom dit script het tot nu toe niet zag.** `check_bestand` las uitsluitend `bets[*].why`.
Op een dag met nul bets - en onder de meetstand zijn dat ALLE dagen - meette het dus niets en gaf
het "geen voorbeschouwingen (nul bets)" met afsluitcode 0. De stijlregel van 7 november bestond,
de controle erop bestond, en samen dekten ze precies de tekst die er op zo'n dag niet is. Alles
wat de gebruiker wél las - verdict, settled_note, coverage_notes, finding, next_best, todo,
sources - viel buiten elke norm en buiten elke meting. Dezelfde stille faalstand als
`calibration.py settle` (§6b-5c) en als `why` naast `preview` op 8 november.

**De nulmeting waarop deze norm is geschreven** is Run A van 12 december 2026: 3843 woorden
prose over zeven secties, 7244 woorden op de gerenderde pagina, 38 em-dashes, 19 vetgedrukte
stukken, 7x "precies", 7x "en dat is", 4x "dat is geen", 4 meta-aankondigingen. Nul bets, dus
nul voorbeschouwingen en dus niets dat de oude controle kon tellen.

**Wat de norm NIET mag worden.** Korter is geen reden om een ongemakkelijk cijfer weg te laten.
De harde inhoudelijke eisen van §5 en §6c staan er nog allemaal: de dekkingsrapportage mag niet
doen alsof de dekking volledig is, "Net niet" moet ook bij nul kandidaten een uitgeschreven lege
stand hebben, een reeks onder ~30 gevallen mag niet gelezen worden, en een actiepunt draagt een
`owner` en een `action`. Schrappen doe je in de TOELICHTING, niet in de waarneming. Wie onder het
budget wil komen door een voorbehoud te laten vallen, heeft het budget verkeerd begrepen.
"""

KOPJES_OMGEDRAAID = """De kopjesregel is op 18 nov 2026 OMGEDRAAID, op besluit van de gebruiker.

> *"Daarnaast wil ik dat je, vanaf dat je weer weddenschappen hebt, in de voorbeschouwing werkt
> met kopjes, in plaats van een grote lap tekst."*

Van 8 t/m 18 november gold hier `"kopjes": 0` — geen `#`-kopje en geen vetgedrukte aanhef. Die
norm kwam uit het besluit van 7 november, en dat besluit ging over iets anders dan het nu lijkt:
op die dag stonden er NUL markdown-kopjes in de vijf teksten en zat het probleem volledig in de
TAAL (vijf van de vijf teksten openden hun alinea's met hun eigen rubriek als label, en twee
formuleringen kwamen letterlijk in alle vijf voor). De teller op 0 was er alleen om te voorkomen
dat het via de opmaak terug zou komen.

Het gevolg was een tekst van 300 tot 600 woorden zonder enige structuur, en dat is waar de
gebruiker nu over valt. Kopjes zijn de oplossing voor de LAP TEKST; ze waren nooit de oorzaak van
de sjabloonklacht.

**Wat hiermee verandert:** alleen de kopjes. `kopjes_min` = 3.

**Wat NIET verandert, en dat is het grootste deel van 7 november:**

* `label_openers` blijft 0, en wordt er strenger van in plaats van losser. Een kopje draagt nu het
  onderwerp, dus de alinea eronder hoeft het niet te herhalen — *"Teamnieuws"* als kopje met
  daaronder *"Het teamnieuws is..."* is het invulveld in het kwadraat.
* `em_dash` blijft 2, `tells` blijft 3, `jargon` blijft 0, de lengte blijft 300-600 woorden.
* De harde inhoudelijke eisen van §6c blijven onverkort: een frequentie die de bet TEGENSPREEKT
  staat vooraan, er staat één alinea over wat de bet kan slopen, en de cursieve verantwoording
  sluit af. Een kopjesstructuur mag nooit een vaste kopjesstructuur worden — vijf teksten op één
  ochtend met dezelfde vijf kopjes in dezelfde volgorde is precies het sjabloon waar 7 november
  over ging, nu met opschriften erboven.
"""

# De nulmeting waarop de regel is geschreven (vijf teksten, 2843 woorden).
BASELINE_7_NOV = {
    "teksten": 5, "woorden": 2843, "em_dash": 26, "precies": 8,
    "en_dat_is": 6, "meta": 6, "verboden_zinnen": 10,
}

# Formuleringen die op 7 nov in vijf van de vijf teksten stonden. De INHOUD die ze uitdrukken
# blijft verplicht (§6c punt 5 en 6); de woorden mogen niet elke dag dezelfde zijn.
VERBODEN_ZINNEN = {
    "slopen-formule": r"[Ww]at deze (weddenschap|bet) kan slopen",
    # Het is de OPENER die zich herhaalt, niet het woord 'omdat': op 7 nov openden vier van de
    # vijf slotregels met "Hij staat <positie> omdat…" en de vijfde met "Hij staat onderaan de
    # lijst van vijf, maar…". Vijf van de vijf begonnen dus met "Hij staat". Vandaar dat 'omdat'
    # hier optioneel is — anders meet de teller 4 waar de herhaling 5 is.
    "slotregel-formule": r"\bHij staat (bovenaan|onderaan|eerste|tweede|derde|vierde|vijfde|"
                         r"op de lijst|\d+e?)\b",
    "opener-tijd-stadion": r"^(Om |Kwart |Half |Tien voor |Vijf voor )[^.]{0,80}"
                           r"(, en dit is|en dit is) (de|het) (wedstrijd|weddenschap|duel)",
    "wat-pleit-ervoor": r"[Ww]at er v(oor|óór) pleit, (is|zit)|[Ww]at deze (weddenschap|bet) "
                        r"dan wél draagt",
}

# De tells uit §6c. Sleutel = hoe hij in het rapport heet.
TELLS = {
    "dat-is-precies-waarom": r"dat is precies waarom|dat is de hele vraag|en dat is precies",
    "dat-is-geen-X": r"[Dd]at is geen (detail|toeval|slap voorbehoud|pech|curiositeit|"
                     r"formaliteit|randgeval)",
    "antithese-als-afsluiter": r"\bniet \w+ maar \w+\b|\bis geen [^.]{1,30} maar [^.]{1,30}\b",
    "meta-aankondiging": r"dus laat ik daarmee beginnen|laat ik daarmee beginnen|"
                         r"hoort vooraan en niet in een voetnoot|hier moet ik eerlijk|"
                         r"ik wil daar niet overdreven|dus ook dat eerst|[Bb]egin bij de",
    "nadruk-fragment": r"(?<=[.!] )(?:[A-ZÉÁÍÓÚ][\w'’é]*(?: [\w'’é]+){0,2})\.(?=\s)",
    "gemanieerde-versterker": r"bijna komisch|griezelig|onaangenaam precies|vernietigend|"
                              r"ongebruikelijk eenduidig",
    "precies-als-stopwoord": r"\bprecies\b",
    # Bijgeschreven 12 dec 2026 op de meting van Run A van die dag. Alle vier zijn vormen van
    # dezelfde tic: de tekst vertelt de lezer hoe hij de volgende zin moet wegen in plaats van
    # hem gewoon op te schrijven.
    "en-dat-is-als-afsluiter": r"[,.] en dat is (de|het|geen|precies|dus|waarom)",
    "zelf-aangekondigde-eerlijkheid": r"dat ik niet mooier ga maken|niet mooier ga maken|"
                                      r"hoort hier te staan|zet ik hier|en dat is de moeite|"
                                      r"dat is het eerlijke verhaal|eerlijk gezegd",
    "lees-dit-erbij": r"[Ll]ees dit erbij|[Ll]ees dat erbij|[Ll]ees (dit|dat) naast|"
                      r"[Ll]ees dit voordat|[Mm]aar lees dit",
    "kern-van-de-zaak": r"dat is de kern|dat is de hele|is de kern van de zaak|"
                        r"en dat is het punt",
}

# Woorden die §6c sinds 17 okt 2026 uit een voorbeschouwing verbiedt (rekenverslag-taal).
JARGON = [
    "procentpunt", "drempel", "lat van", "edge", "scheefstand", "rangorde",
    "selection_score", "robuustheidstoets", "poort 7", "poort 8", "poort 9",
    "bet_beide", "herijking", "kalibratie", "brier", "shrink", "rho",
]

# Woorden waarmee een alinea niet mag openen: dan is de eerste zin een opschrift.
LABEL_OPENERS = [
    r"^Het teamnieuws\b", r"^Over de bezetting\b", r"^Qua bezetting\b",
    r"^Het weer\b", r"^De onderlinge historie (is|zegt|geeft)\b",
    r"^De vorm\b", r"^De cijfers\b", r"^De bezetting\b", r"^Teamnieuws\b",
    r"^De week eromheen\b", r"^Het tweede voorbehoud\b", r"^Het eerste voorbehoud\b",
]


# ----------------------------------------------------------------------- hulpjes

def _norm(t: str) -> str:
    """Kleinletters zonder accenten en zonder interpunctie, voor het vergelijken van openers."""
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", t)).strip()


def _alineas(tekst: str) -> list[str]:
    return [a.strip() for a in tekst.split("\n\n") if a.strip()]


def _is_slotregel(alinea: str) -> bool:
    """De cursieve verantwoording aan het eind (§6c punt 6) is geen gewone alinea."""
    return alinea.startswith("*") and alinea.rstrip().endswith("*")


def meet(tekst: str) -> dict:
    """Alle tellingen voor één voorbeschouwing."""
    alineas = _alineas(tekst)
    body = [a for a in alineas if not _is_slotregel(a)]

    kopjes = len(re.findall(r"(?m)^#{1,6} ", tekst))
    # Een vetgedrukte aanhef: vet aan het begin van een alinea. Vet midden in een zin is nadruk
    # en geen kopje, dus daar kijken we niet naar.
    vet_aanhef = sum(1 for a in alineas if re.match(r"\*\*[^*]{2,80}\*\*", a))

    labels = []
    for a in body:
        eerste = a.split(". ")[0]
        for pat in LABEL_OPENERS:
            if re.search(pat, eerste):
                labels.append(eerste[:60])
                break

    tells = {}
    for naam, pat in TELLS.items():
        n = len(re.findall(pat, tekst))
        if n:
            tells[naam] = n

    jargon = {}
    laag = tekst.lower()
    for w in JARGON:
        # OP HELE WOORDEN ZOEKEN, NIET OP LETTERREEKSEN (gerepareerd 8 nov 2026). `laag.count(w)`
        # vond `rho` in "voorhoede" en "achterhoede" en meldde twee volstrekt normale
        # voetbalwoorden als rekenjargon. Dezelfde val ligt klaar voor `edge` (in een Engelse
        # clubnaam) en `lat van`. Een controle die bij gewoon taalgebruik alarm slaat, leert je
        # hem te negeren, en dan vangt hij ook het echte geval niet meer.
        # `\b` werkt hier omdat elke term uit letters, cijfers of een underscore bestaat; bij
        # een term met een spatie erin (`lat van`, `poort 8`) staat de grens om het geheel.
        n = len(re.findall(r"\b" + re.escape(w) + r"\b", laag))
        if n:
            jargon[w] = n

    verboden = {}
    for naam, pat in VERBODEN_ZINNEN.items():
        n = len(re.findall(pat, tekst, re.M))
        if n:
            verboden[naam] = n

    return {
        "woorden": len(tekst.split()),
        "alineas": len(alineas),
        "kopjes": kopjes + vet_aanhef,
        "markdown_kopjes": kopjes,
        "vet_aanhef": vet_aanhef,
        "em_dash": tekst.count("—"),
        "label_openers": labels,
        "tells": tells,
        "tells_totaal": sum(tells.values()),
        "jargon": jargon,
        "verboden_zinnen": verboden,
        "openers": [_norm(a.split(". ")[0])[:48] for a in body],
    }


def herhaalde_vormen(metingen: dict[str, dict]) -> dict:
    """Welke openers en welke verboden formules in MEER DAN EEN tekst van de dag voorkomen.

    Dit is de belangrijkste teller van het script: een vorm die in één tekst staat is een keuze,
    dezelfde vorm in vijf teksten is een sjabloon.
    """
    per_opener: dict[str, list[str]] = {}
    for naam, m in metingen.items():
        for o in set(m["openers"]):
            if len(o.split()) >= 3:
                per_opener.setdefault(o, []).append(naam)
    herhaald = {o: v for o, v in per_opener.items() if len(v) > 1}

    per_formule: dict[str, list[str]] = {}
    for naam, m in metingen.items():
        for f in m["verboden_zinnen"]:
            per_formule.setdefault(f, []).append(naam)

    return {"openers": herhaald, "formules": per_formule}


# ------------------------------------------------------------------------ rapport

def rapport(metingen: dict[str, dict], herhaald: dict) -> tuple[list[str], list[str]]:
    """Geeft (regels om af te drukken, overtredingen)."""
    uit, fout = [], []
    n = len(metingen)
    tot_w = sum(m["woorden"] for m in metingen.values())
    tot_dash = sum(m["em_dash"] for m in metingen.values())

    uit.append(f"VOORBESCHOUWINGEN — {n} tekst(en), {tot_w} woorden")
    uit.append("§6c, 'Minder AI-tells' (8 nov 2026) plus de kopjesregel die op 18 nov 2026 is "
               "OMGEDRAAID: minstens "
               f"{NORM['kopjes_min']} kopjes per tekst in plaats van nul. Hulpmiddel, geen poort.")
    uit.append("")
    uit.append(f"  {'tekst':46s} {'woorden':>7s} {'—':>4s} {'kop':>4s} {'label':>6s} "
               f"{'tells':>6s} {'jargon':>7s}")
    uit.append("  " + "-" * 86)
    for naam, m in metingen.items():
        uit.append(f"  {naam[:46]:46s} {m['woorden']:7d} {m['em_dash']:4d} {m['kopjes']:4d} "
                   f"{len(m['label_openers']):6d} {m['tells_totaal']:6d} "
                   f"{sum(m['jargon'].values()):7d}")

        if m["kopjes"] < NORM["kopjes_min"]:
            fout.append(f"{naam}: {m['kopjes']} kopje(s) in de tekst "
                        f"({m['markdown_kopjes']} markdown, {m['vet_aanhef']} vetgedrukte aanhef) "
                        f"— norm is MINSTENS {NORM['kopjes_min']} (besluit 18 nov 2026: kopjes "
                        f"in plaats van een lap tekst)")
        if m["em_dash"] > NORM["em_dash"]:
            fout.append(f"{naam}: {m['em_dash']} em-dashes — norm {NORM['em_dash']}")
        for lab in m["label_openers"]:
            fout.append(f"{naam}: alinea opent met zijn rubriek als opschrift — \"{lab}…\"")
        if m["tells_totaal"] > NORM["tells"]:
            detail = ", ".join(f"{k}×{v}" for k, v in sorted(m["tells"].items()))
            fout.append(f"{naam}: {m['tells_totaal']} tells — norm {NORM['tells']} ({detail})")
        for w, c in m["jargon"].items():
            fout.append(f"{naam}: rekenjargon '{w}' ×{c} — §6c verbiedt dit in een "
                        f"voorbeschouwing")
        if not (NORM["woorden_min"] <= m["woorden"] <= NORM["woorden_max"]):
            fout.append(f"{naam}: {m['woorden']} woorden — norm "
                        f"{NORM['woorden_min']}–{NORM['woorden_max']}")

    uit.append("")
    if herhaald["formules"]:
        uit.append("  VERBODEN FORMULERINGEN (de inhoud blijft verplicht, de woorden niet):")
        for f, waar in sorted(herhaald["formules"].items()):
            uit.append(f"    {f:24s} in {len(waar)} van de {n}")
            fout.append(f"verboden formulering '{f}' in {len(waar)} van de {n} teksten")
    else:
        uit.append("  verboden formuleringen: geen")

    if herhaald["openers"]:
        uit.append("  HERHAALDE ALINEA-OPENERS (zelfde vorm in meerdere teksten van één dag):")
        for o, waar in sorted(herhaald["openers"].items(), key=lambda x: -len(x[1])):
            uit.append(f"    \"{o}…\" in {len(waar)} van de {n}")
            fout.append(f"herhaalde opener \"{o}…\" in {len(waar)} van de {n} teksten")
    else:
        uit.append("  herhaalde alinea-openers: geen")

    uit.append("")
    if n:
        uit.append(f"  em-dash gemiddeld {tot_dash / n:.1f} per tekst "
                   f"(7 nov 2026, de nulmeting: {BASELINE_7_NOV['em_dash'] / 5:.1f})")
    uit.append("")
    uit.append("  LEESWIJZER. Dit vangt de opmaak en de letterlijke herhaling. Het kan NIET zien")
    uit.append("  of vijf teksten met andere woorden toch hetzelfde sjabloon volgen — dat is")
    uit.append("  precies waar de klacht van 7 november over ging, en daar is geen teller voor.")
    uit.append("  Lees de vijf openers hierboven naast elkaar en vraag of het vijf verschillende")
    uit.append("  stukken zijn of één stuk met andere namen erin.")
    return uit, fout


def _tekst_van(waarde) -> str:
    """Plat de prose-waarde naar tekst: str, lijst of dict (een bevinding heeft `paragraphs`)."""
    if isinstance(waarde, str):
        return waarde
    if isinstance(waarde, list):
        return "\n\n".join(_tekst_van(x) for x in waarde)
    if isinstance(waarde, dict):
        return "\n\n".join(_tekst_van(v) for k, v in waarde.items() if k != "_doc")
    return ""


def verhalende_secties(prose: dict) -> dict[str, str]:
    """De secties die de gebruiker leest, elk als één stuk tekst.

    `finding` en `todo` worden per ITEM uitgesplitst, want hun norm geldt per item. De sleutels
    die geen proza zijn (`_doc`, `coverage_labels`, de twee links, `truncated`, `bets`) blijven
    buiten de meting: `bets` heeft zijn eigen norm van 300-600 woorden per voorbeschouwing.
    """
    uit: dict[str, str] = {}
    for naam in ("verdict", "settled_note", "coverage_notes", "next_best", "sources"):
        if prose.get(naam):
            uit[naam] = _tekst_van(prose[naam])
    for i, b in enumerate(prose.get("finding") or [], 1):
        uit[f"finding[{i}]"] = (b.get("title", "") + "\n\n" + _tekst_van(b.get("paragraphs", ""))
                                if isinstance(b, dict) else _tekst_van(b))
    for i, t in enumerate(prose.get("todo") or [], 1):
        if isinstance(t, dict):
            uit[f"todo[{i}]"] = "\n\n".join(str(t.get(k, "")) for k in ("title", "action", "detail"))
        else:
            uit[f"todo[{i}]"] = _tekst_van(t)
    return uit


def _norm_voor(naam: str) -> int | None:
    """Het woordplafond voor een sectienaam; `finding[2]` valt onder `finding`."""
    return SECTIE_NORM.get(naam.split("[")[0])


def check_verhaal(prose: dict, *, datum: str | None = None) -> tuple[list[str], list[str]]:
    """Meet de verhalende secties tegen SECTIE_NORM en TOTAAL_NORM.

    Geeft (regels om af te drukken, overtredingen). Net als de rest van dit script is het een
    hulpmiddel en geen poort: het telt woorden en letterlijke formuleringen, en het kan niet zien
    of een korte tekst ook een leesbare tekst is.
    """
    secties = verhalende_secties(prose)
    uit = ["", "VERHALENDE SECTIES (§6c, 'Minder tekst', bindt vanaf "
           f"{VERHAAL_BINDS_FROM})"]
    if datum and datum < VERHAAL_BINDS_FROM:
        uit.append(f"  LET OP: {datum} ligt vóór de ingangsdatum — gemeten, niet bindend.")
    if not secties:
        uit.append("  Geen verhalende secties in dit bestand.")
        return uit, []

    fout: list[str] = []
    tot_w = tot_em = tot_vet = 0
    bevindingen = sum(1 for k in secties if k.startswith("finding["))
    uit.append(f"  {'sectie':18s} {'woorden':>8s} {'norm':>6s} {'em':>4s} {'vet':>4s}  tells")
    for naam, tekst in secties.items():
        m = meet(tekst)
        vet = len(re.findall(r"\*\*[^*]+\*\*", tekst))
        norm = _norm_voor(naam)
        tot_w += m["woorden"]
        tot_em += m["em_dash"]
        tot_vet += vet
        vlag = ""
        if norm and m["woorden"] > norm:
            vlag = "  <-- TE LANG"
            fout.append(f"{naam}: {m['woorden']} woorden — norm {norm}")
        if m["tells_totaal"] > TOTAAL_NORM["tells_per_sectie"]:
            fout.append(f"{naam}: {m['tells_totaal']} tells "
                        f"({', '.join(sorted(m['tells']))}) — norm "
                        f"{TOTAAL_NORM['tells_per_sectie']}")
        uit.append(f"  {naam:18s} {m['woorden']:8d} {str(norm or '—'):>6s} {m['em_dash']:4d} "
                   f"{vet:4d}  {', '.join(sorted(m['tells'])) or '-'}{vlag}")

    uit.append(f"  {'TOTAAL':18s} {tot_w:8d} {TOTAAL_NORM['woorden']:6d} {tot_em:4d} {tot_vet:4d}")
    if tot_w > TOTAAL_NORM["woorden"]:
        fout.append(f"totaal: {tot_w} woorden — norm {TOTAAL_NORM['woorden']}")
    if tot_em > TOTAAL_NORM["em_dash"]:
        fout.append(f"totaal: {tot_em} em-dashes — norm {TOTAAL_NORM['em_dash']}")
    if tot_vet > TOTAAL_NORM["vet"]:
        fout.append(f"totaal: {tot_vet} vetgedrukte stukken — norm {TOTAAL_NORM['vet']}")
    if bevindingen > TOTAAL_NORM["max_bevindingen"]:
        fout.append(f"{bevindingen} bevindingen — norm {TOTAAL_NORM['max_bevindingen']}")
    return uit, fout


def check_bestand(pad: Path) -> int:
    prose = json.loads(pad.read_text())
    bets = prose.get("bets") or {}
    metingen = {}
    for pid, blok in bets.items():
        # `why` ERBIJ OP 8 NOV 2026 (Run B), EN DIT IS DE REDEN. Dit script las alleen
        # `preview`, en geen enkel prosebestand van Run A, B of C gebruikt die sleutel voor de
        # tekst: alle 404 gepubliceerde bets staan onder `why` (88 oudere onder `preview`).
        # `report.py` accepteert sinds 17 okt beide (`text.get("preview") or text.get("why")`),
        # dit script niet — dus gaf het op élke run met bets "geen voorbeschouwingen (nul bets)"
        # terug, met afsluitcode 0. Een hulpmiddel dat niet kan afgaan is erger dan geen
        # hulpmiddel: het staat groen in het runrapport en §6b-5j eist die uitvoer juist als
        # controle op de stijlregel van 7 november. Dezelfde stille faalstand als
        # `calibration.py settle` (§6b-5c), het Serie B-id (`run-b.md`) en `settled_note` (§6c).
        # De zelftest ving het niet: die voedt de tekst rechtstreeks aan `meet()` en komt nooit
        # langs deze lus.
        #
        # `no_bets_note` IS GEEN BET-BLOK, EN DAAROP LIEP DIT SCRIPT STUK (31 dec 2026, Run A).
        # `render_bets` leest die sleutel uit ditzelfde `bets`-object (§6c, ingevoerd 2 dec 2026
        # om de onware zin "geen enkele wedstrijd haalde alle drempels" te kunnen vervangen op
        # een dag waarop er niets te rekenen viel), en de waarde is een STRING en geen dict met
        # `preview`/`why`. Deze lus riep er `.get()` op en gaf `AttributeError: 'str' object has
        # no attribute 'get'`. Dat raakte nooit een dag mét bets en ook geen dag vóór 12 dec,
        # want toen stond er bij nul voorbeschouwingen nog een `return 0` vóór deze lus — het is
        # precies de combinatie van de uitbreiding van 2 dec met die van 12 dec. §6b-5j eist deze
        # uitvoer élke run, ook bij nul bets, dus een afsluitcode 1 op een lege dag is hier niet
        # "geen meting" maar een kapot hulpmiddel. Sla daarom alles over wat geen blok is.
        if not isinstance(blok, dict):
            continue
        tekst = (blok or {}).get("preview") or (blok or {}).get("why")
        if not tekst:
            continue
        metingen[pid] = meet(tekst)
    # DE VERHALENDE SECTIES ERBIJ OP 12 DEC 2026 (zie `VERHAAL_BINDT`). Hier stond een
    # `return 0` bij nul voorbeschouwingen, en dat maakte dit script op elke dag zonder bets
    # blind voor precies de tekst die de gebruiker wél leest.
    datum = None
    m_datum = re.search(r"(\d{4}-\d{2}-\d{2})", pad.name)
    if m_datum:
        datum = m_datum.group(1)
    v_uit, v_fout = check_verhaal(prose, datum=datum)

    uit, fout = ([], [])
    if metingen:
        uit, fout = rapport(metingen, herhaalde_vormen(metingen))
    else:
        uit = [f"{pad}: geen voorbeschouwingen (nul bets) — niets te meten aan de bets."]
    print("\n".join(uit + v_uit))
    fout = fout + v_fout
    if fout:
        print(f"  BOVEN DE NORM — {len(fout)} punt(en):")
        for f in fout:
            print(f"    - {f}")
        return 1
    print("  Alles binnen de norm.")
    return 0


# ----------------------------------------------------------------------- zelftest

def _selftest() -> int:
    """Geen netwerk en geen repo: de tellers op verzonnen teksten."""
    fouten = []

    def eis(naam, gekregen, verwacht):
        if gekregen != verwacht:
            fouten.append(f"{naam}: {gekregen!r} != {verwacht!r}")

    # 1. De vorm van 7 november: labelopener, slopen-formule, slotregel-formule, veel em-dashes.
    slecht = (
        "Om twee uur 's middags, als eerste van de dag, en dit is de wedstrijd waar het "
        "om gaat — en dat is precies waarom hij hier staat.\n\n"
        "Het teamnieuws is aan beide kanten mild — twee uitvallers, geen aanvallers — en "
        "dat is geen detail.\n\n"
        "Wat deze weddenschap kan slopen is een zakelijke thuisploeg.\n\n"
        "*Hij staat bovenaan omdat het verschil met de prijs het grootst is.*"
    )
    m = meet(slecht)
    eis("slopen-formule gezien", "slopen-formule" in m["verboden_zinnen"], True)
    eis("slotregel-formule gezien", "slotregel-formule" in m["verboden_zinnen"], True)
    eis("opener tijd+stadion gezien", "opener-tijd-stadion" in m["verboden_zinnen"], True)
    eis("labelopener gezien", len(m["label_openers"]), 1)
    eis("dat-is-geen-X gezien", m["tells"].get("dat-is-geen-X"), 1)
    eis("em-dash geteld", m["em_dash"], 3)
    eis("em-dash boven de norm", m["em_dash"] > NORM["em_dash"], True)
    eis("de vorm van 7 nov had nul kopjes — en haalt de norm van 18 nov dus niet", m["kopjes"], 0)

    # 2. Een vetgedrukte aanhef is een kopje; vet MIDDEN in een zin is nadruk en dus geen kopje.
    eis("vetgedrukte aanhef is een kopje",
        meet("**Teamnieuws, en nu wordt het lastig.** Twee spelers eruit.")["kopjes"], 1)
    eis("vet midden in de zin is geen kopje",
        meet("Straatsburg hield in **twintig** duels de nul niet.")["kopjes"], 0)
    eis("markdown-kopje geteld", meet("## Teamnieuws\n\nTwee spelers eruit.")["kopjes"], 1)

    # 3. Rekenjargon dat §6c verbiedt.
    mj = meet("De bet haalt zijn drempel met vier procentpunt edge over de lat van 8,0.")
    eis("jargon gevonden", sorted(mj["jargon"]), ["drempel", "edge", "lat van", "procentpunt"])

    # 4. Een schone tekst hoort nul te scoren op alles.
    schoon = (
        "Sporting ontvangt Moreirense in een stadion dat de laatste vijf thuisduels gemiddeld "
        "drie en een half doelpunt zag vallen. De bezoekers hielden acht wedstrijden op rij de "
        "nul niet, en dat cijfer draagt deze weddenschap meer dan de onderlinge historie, die "
        "op 0-3, 3-0, 3-1 en 2-1 staat.\n\n"
        "Zeno Debast ontbreekt bij de thuisploeg en Miguel Silva bij de bezoekers; allebei "
        "verdedigers, geen van beiden een aanvaller. Moreirense had zeven dagen rust, Sporting "
        "vier, na een uitwedstrijd in Oekraere op dinsdag.\n\n"
        "Een zakelijke thuisploeg die na een kwartier met 2-0 voor staat en de bal gaat "
        "rondtikken, maakt hier een einde aan. Dat is bij drie Europese duels in acht dagen "
        "geen ver gezocht scenario."
    )
    ms = meet(schoon)
    eis("schoon: geen labelopeners", ms["label_openers"], [])
    eis("schoon: geen verboden formules", ms["verboden_zinnen"], {})
    eis("schoon: geen jargon", ms["jargon"], {})
    eis("schoon: em-dash binnen de norm", ms["em_dash"] <= NORM["em_dash"], True)
    # Deze tekst heeft geen kopjes, en dat is sinds 18 nov 2026 juist een TEKORT in plaats van
    # een verdienste: de norm is omgedraaid naar minstens drie (KOPJES_OMGEDRAAID).
    eis("schoon maar zonder kopjes: haalt de nieuwe norm NIET",
        ms["kopjes"] < NORM["kopjes_min"], True)

    # 4b. Dezelfde tekst MET kopjes haalt de norm wel — en de kopjes mogen het onderwerp niet
    # in de alinea eronder herhalen, want dan is `label_openers` terug.
    met_kopjes = (
        "## Acht duels zonder de nul\n\n"
        + schoon.split("\n\n")[0] + "\n\n"
        "## Debast en Silva ontbreken\n\n"
        + schoon.split("\n\n")[1] + "\n\n"
        "## Wat hier misgaat\n\n"
        + schoon.split("\n\n")[2]
    )
    mk = meet(met_kopjes)
    eis("met kopjes: drie kopjes geteld", mk["kopjes"], 3)
    eis("met kopjes: haalt de nieuwe norm", mk["kopjes"] >= NORM["kopjes_min"], True)
    eis("met kopjes: nog steeds geen labelopeners", mk["label_openers"], [])
    eis("met kopjes: nog steeds geen jargon", mk["jargon"], {})

    # 5. Herhaalde openers over MEERDERE teksten — de belangrijkste teller.
    a = "De bezoekers scoorden in acht duels op rij. Dat draagt de weddenschap.\n\nTwee uitvallers."
    b = "De bezoekers scoorden in acht duels op rij. Hier geldt hetzelfde.\n\nGeen uitvallers."
    h = herhaalde_vormen({"a": meet(a), "b": meet(b)})
    eis("herhaalde opener over twee teksten", len(h["openers"]), 1)
    # Eén tekst alleen kan per definitie geen herhaling opleveren.
    eis("een tekst geeft geen herhaling", herhaalde_vormen({"a": meet(a)})["openers"], {})

    # 6. De cursieve slotregel is geen gewone alinea en mag geen labelopener-alarm geven.
    eis("slotregel wordt overgeslagen",
        meet("Een gewone alinea.\n\n*De vorm van de dag was anders.*")["label_openers"], [])

    # --- de verhalende secties (toegevoegd 12 dec 2026, zie VERHAAL_BINDT) ---
    # Dit blok dekt de faalstand die het script tot vandaag had: een prosebestand met NUL bets
    # kwam er met afsluitcode 0 door, terwijl alle tekst die de gebruiker leest ongemeten bleef.
    _, fout = check_verhaal({"verdict": " ".join(["woord"] * 400), "bets": {}})
    eis("nul bets: verdict wordt nu wel gemeten", any("verdict" in f for f in fout), True)
    eis("te lange verdict valt op", any("400 woorden" in f for f in fout), True)

    # Een bestand dat de norm haalt, komt schoon door.
    _, fout = check_verhaal({"verdict": " ".join(["woord"] * 100),
                             "settled_note": " ".join(["woord"] * 50),
                             "sources": " ".join(["woord"] * 50),
                             "finding": [{"title": "kop",
                                          "paragraphs": [" ".join(["woord"] * 150)]}],
                             "todo": [{"title": "kop", "owner": "u", "action": "doe iets",
                                       "detail": " ".join(["woord"] * 50)}],
                             "bets": {}})
    eis("binnen de norm: geen overtreding", fout, [])

    # `finding` en `todo` worden PER ITEM gemeten en niet als som.
    _, fout = check_verhaal({"finding": [{"title": "a", "paragraphs": [" ".join(["w"] * 150)]},
                                         {"title": "b", "paragraphs": [" ".join(["w"] * 150)]}],
                             "bets": {}})
    eis("twee bevindingen van 150 woorden zijn elk binnen de norm", fout, [])

    # Het totaalplafond moet HALEN wat de sectieplafonds toestaan, anders is de norm niet te
    # halen zonder een sectie te laten vallen. Dat is de fout die bij de eerste poging is
    # gemaakt: 1200 totaal tegen 1480 aan sectieplafonds.
    som = (SECTIE_NORM["verdict"] + SECTIE_NORM["settled_note"] + SECTIE_NORM["coverage_notes"]
           + SECTIE_NORM["next_best"] + SECTIE_NORM["sources"]
           + 2 * SECTIE_NORM["finding"] + 3 * SECTIE_NORM["todo"])
    eis(f"totaalnorm haalt de som van de sectieplafonds ({som})",
        TOTAAL_NORM["woorden"] >= som, True)

    # De em-dashnorm moet de nulmeting van 12 dec afkeuren (die stond op 38).
    _, fout = check_verhaal({"verdict": "a — b — c — d — e — f — g — h "
                                        + " ".join(["w"] * 50), "bets": {}})
    eis("acht em-dashes boven de norm", any("em-dash" in f for f in fout), True)

    # De vier tells die op 12 dec zijn bijgeschreven moeten ook echt tellen.
    eis("en-dat-is-als-afsluiter telt",
        "en-dat-is-als-afsluiter" in meet("Het werd 1-0, en dat is de hele vraag.")["tells"], True)
    eis("zelf-aangekondigde-eerlijkheid telt",
        "zelf-aangekondigde-eerlijkheid" in meet("Een getal dat ik niet mooier ga maken.")["tells"],
        True)

    for f in fouten:
        print("FOUT:", f)
    print(f"{35 - len(fouten)} van 35 controles goed.")
    return 1 if fouten else 0


# ------------------------------------------------------------------ het rapport vanaf 2027 (§6h)

NIEUW_BINDS_FROM = "2027-01-01"
#: plafonds in woorden; analyse, prijs, todo en bevindingen gelden PER stuk.
NIEUW_NORM = {"inleiding": 110, "analyse": 220, "prijs": 30, "netniet": 45, "todo": 50,
              "bevindingen": 60, "dekking": 70, "stand": 60}
NIEUW_VERBODEN = {
    "'koers' (schrijf 'odd')": r"\b(slot)?koers(en)?\b",
    "aankondiging": r"dat moet (hier )?(als )?eerst|(hier )?moet ik (eerlijk|geven|zeggen|toegeven)|"
                    r"hoort (hier|vooraan)|(moet|dient) als eerste? (worden )?(benoemd|genoemd)|laat ik beginnen|"
                    r"het hoort hier te staan|lees (dit|dat) (erbij|ernaast)",
    "nadruk-afsluiter": r"en dat is (precies|de kern|het punt|geen toeval|de hele)|dat is geen (toeval|detail)|dat is de kern",
    "jargon": r"\b(edge|procentpunt(en)?|CLV|lambda|shrink|Brier|kalibratie|herijking|poort \d|meetstand|schaduwrij(en)?|"
              r"slotkoers|selection_score|drempel)\b",
    "gedachtestreep": r"—|\s–\s",
}


def check_nieuw(prose: dict) -> list[str]:
    """Meldingen over het prosebestand van het vereenvoudigde rapport. Leeg is goed."""
    fout, stukken = [], []
    for veld in ("inleiding", "dekking", "stand"):
        if not prose.get(veld):
            fout.append(f"{veld}: ontbreekt")
    for veld, plafond in NIEUW_NORM.items():
        v = prose.get(veld)
        if not v:
            continue
        if isinstance(v, dict):
            delen = [(f"{veld} {k[-40:]}", str(x)) for k, x in v.items() if not k.startswith("_")]
        elif isinstance(v, list):
            delen = [(f"{veld} {i}", " ".join(str(x.get(k) or "") for k in ("titel", "tekst", "title", "action", "detail")))
                     for i, x in enumerate(v, 1)]
        else:
            delen = [(veld, str(v))]
        for naam, tekst in delen:
            stukken.append((naam, tekst))
            n = len(tekst.replace("#", " ").split())
            if n > plafond:
                fout.append(f"{naam}: {n} woorden, maximaal {plafond}")
            if veld == "analyse":
                k = len(re.findall(r"^##+ ", tekst, flags=re.M))
                if not 2 <= k <= 4:
                    fout.append(f"{naam}: {k} kopjes, het moeten er 2 tot 4 zijn")
                if n < 100:
                    fout.append(f"{naam}: {n} woorden, minimaal 100")
    if len(prose.get("bevindingen") or []) > 3:
        fout.append("bevindingen: maximaal 3")
    for naam, tekst in stukken:
        for wat, patroon in NIEUW_VERBODEN.items():
            m = re.search(patroon, tekst, flags=re.I)
            if m:
                fout.append(f"{naam}: {wat}: '{m.group(0)}'")
    return fout


def _check_nieuw_bestand(pad: Path) -> int:
    fout = check_nieuw(json.loads(pad.read_text(encoding="utf-8")))
    print(f"STIJLCONTROLE (rapport vanaf 2027, §6h): {pad.name}")
    print("\n".join(f"  - {f}" for f in fout) if fout else "  alles binnen de norm")
    return 1 if fout else 0


def _selftest_nieuw() -> int:
    goed = {"inleiding": "Drie bets vandaag.", "dekking": "Alles bekeken.", "stand": "Rustige dag.",
            "analyse": {"x": "## Een\n\n" + "woord " * 60 + "\n\n## Twee\n\n" + "woord " * 60}}
    checks = {
        "goede tekst is schoon": check_nieuw(goed) == [],
        "koers wordt gezien": any("odd" in f for f in check_nieuw({**goed, "stand": "De koers zakte."})),
        "aankondiging wordt gezien": any("aankondiging" in f for f in check_nieuw({**goed, "stand": "Dat moet hier eerst."})),
        "te lang wordt gezien": any("maximaal 110" in f for f in check_nieuw({**goed, "inleiding": "a " * 120})),
        "uitslag 2-1 is geen gedachtestreep": check_nieuw({**goed, "stand": "Het werd 2-1 en 0–0."}) == [],
        "ontbrekend veld wordt gezien": any("ontbreekt" in f for f in check_nieuw({})),
    }
    for k, ok in checks.items():
        print(("ok   " if ok else "FOUT ") + k)
    return 0 if all(checks.values()) else 1


def main() -> int:
    if "selftest" in sys.argv:
        return _selftest() | _selftest_nieuw()
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--date", required=True, help="rundag, YYYY-MM-DD")
    ap.add_argument("--run", required=True, choices=list("abc"))
    ap.add_argument("--file", help="een prose.json rechtstreeks, in plaats van --date/--run")
    a = ap.parse_args([x for x in sys.argv[1:] if x != "selftest"])
    pad = Path(a.file) if a.file else Path(f"runs/{a.date}-run-{a.run}.prose.json")
    if not pad.exists():
        print(f"niet gevonden: {pad}", file=sys.stderr)
        return 2
    if a.date >= NIEUW_BINDS_FROM:
        return _check_nieuw_bestand(pad)
    return check_bestand(pad)


if __name__ == "__main__":
    raise SystemExit(main())
