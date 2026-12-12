"""Koppeling daglijst <-> BetExplorer, voor twee dingen die NIET de prijs van de bet zijn (§1a):
het marktgemiddelde voor het kalibratieblok van §6e, en het marktoordeel. De bet zelf gaat op de
BESTE prijs uit de bulk-aanroep; dit is het GEMIDDELDE over de getoonde boeken.
"""
import json, re
from scripts import teamnames

rl = json.load(open("tmp-run/rb_dec12_runlist.json"))
bx = json.load(open("tmp-run/rb_dec12_bx.json"))
probs = json.load(open("tmp-run/rb_dec12_probs.json"))
TODAY = re.compile(r"^(today|12\.12\.)", re.I)


def lijkt(a, b):
    na, nb = teamnames.norm(a), teamnames.norm(b)
    if BX_PAAR.get(na) == nb or BX_PAAR.get(nb) == na:
        return True
    return na == nb or teamnames.is_abbreviation(a, b) or teamnames.is_abbreviation(b, a)


# Drie expliciete paren: BetExplorer hanteert een DERDE naamruimte, naast die van The Odds API
# (de daglijst) en football-data.co.uk (de stand). `teamnames.ALIASES` gaat van de daglijst naar
# de stand en helpt hier dus niet — "Celta Fortuna" staat daar sinds vandaag op "Celta B", en
# BetExplorer schrijft "Celta Vigo B". Een expliciet paar is hier het juiste antwoord en geen
# versoepeling van de drempels: "Celta Vigo B" moet juist NIET aan "Celta Vigo" blijven hangen.
BX_PAAR = {
    "celta fortuna": "celta vigo b",       # Segunda División
    "rapid wien": "sk rapid",              # Austrian Bundesliga (alleen de splitsmethode)
    "milton keynes dons": "mk dons",       # English League One
    "cambridge united": "cambridge utd",
}

kop, mis = {}, []
for key, rec in probs.items():
    comp = rec["competition"]
    b = bx.get(comp, {})
    if b.get("status") != "ok":
        mis.append((key, b.get("status", "geen slug")))
        continue
    vd = [r for r in b["rows"] if r["is_today"] or TODAY.match((r["when"] or "").strip())]
    hit = next((r for r in vd if lijkt(rec["home"], r["home"]) and lijkt(rec["away"], r["away"])), None)
    if hit is None:
        # woordverzameling als terugval, dezelfde regel als meetstand.resolve
        def ok(x, y):
            xw, yw = set(teamnames.norm(x).split()), set(teamnames.norm(y).split())
            return bool(xw and yw and (xw <= yw or yw <= xw) and any(len(w) >= 4 for w in xw & yw))
        kand = [r for r in vd if ok(rec["home"], r["home"]) and ok(rec["away"], r["away"])]
        hit = kand[0] if len(kand) == 1 else None
    if hit is None:
        # Laatste terugval, per KANT losgetoetst in plaats van op één gezamenlijke score.
        # Nodig omdat de twee faalvormen verschillend zijn en een gezamenlijke difflib-score ze
        # door elkaar haalt: "Aris" tegen "Aris Thessaloniki" is een DEELVERZAMELING (ratio maar
        # 0,38) en "Iraklis 1908" tegen "Iraklis FC" een SPELLING (ratio 0,73). Per kant mag dus
        # óf de woordverzameling óf difflib het antwoord geven; de rem blijft dat er precies één
        # rij in de daglijst aan beide kanten mag passen.
        # Dit raakt de BET niet — die gaat op de beste prijs uit de bulk — maar wel het
        # KALIBRATIEBLOK van §6e, en een stil gemiste waarneming is precies de faalvorm waar
        # §6b-5c voor waarschuwt.
        import difflib as _dl

        def _kant(x, y):
            xw, yw = set(teamnames.norm(x).split()), set(teamnames.norm(y).split())
            if xw and yw and (xw <= yw or yw <= xw) and any(len(w) >= 4 for w in xw & yw):
                return True
            return _dl.SequenceMatcher(None, teamnames.norm(x), teamnames.norm(y)).ratio() >= 0.70
        kand2 = [r for r in vd if _kant(rec["home"], r["home"]) and _kant(rec["away"], r["away"])]
        if len(kand2) == 1:
            hit = kand2[0]
    if hit is None:
        mis.append((key, "geen BetExplorer-rij"))
        continue
    kop[key] = {"odds": [float(x) for x in hit["odds"]], "books": hit["books"],
                "home": hit["home"], "away": hit["away"], "when": hit["when"]}

print(f"{len(kop)} van {len(probs)} duels gekoppeld aan een BetExplorer-marktgemiddelde")
for k, r in mis:
    print("   NIET GEKOPPELD:", k, "—", r)
json.dump({"koppeling": kop, "niet_gekoppeld": mis},
          open("tmp-run/rb_dec12_match.json", "w"), indent=1, ensure_ascii=False)
