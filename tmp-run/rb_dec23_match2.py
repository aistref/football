"""Stage 1 slot, tweede poging — koppel ook op AFTRAPTIJD en niet alleen op naam.

De naamkoppeling liet acht duels staan waarvan uit de telling per competitie al vaststond dat
beide bronnen ze hebben: BetExplorer schrijft "PSV" / "Zwolle" waar The Odds API "PSV Eindhoven"
/ "FC Zwolle" schrijft, en de minimum-van-beide-kanten-maat van difflib zakt dan onder 0,72.
De aftraptijd is hier de tweede sleutel: BetExplorer geeft "Today HH:MM" in NL-tijd, en dat is
hetzelfde veld dat /events via `kickoff_nl` geeft. Een paar dat binnen dezelfde competitie op
dezelfde minuut aftrapt EN waarvan één kant op naam lijkt, is hetzelfde duel.
"""
import difflib, json, re
from scripts import teamnames

rl = json.load(open("tmp-run/rb_dec23_runlist.json"))
bx = json.load(open("tmp-run/rb_dec23_bx.json"))
TIJD = re.compile(r"(\d{1,2}):(\d{2})")


def sim(a, b):
    return difflib.SequenceMatcher(None, teamnames.norm(a), teamnames.norm(b)).ratio()


def bx_tijd(when):
    m = TIJD.search(when or "")
    return f"{int(m.group(1)):02d}:{m.group(2)}" if m else None


rijen, alleen_bx, alleen_api, hoe_tel = [], [], [], {}
for comp, oa in rl["per_comp"].items():
    bvd = [r for r in ((bx.get(comp) or {}).get("rows") or []) if r["vandaag"]]
    gebruikt = set()
    for ev in oa:
        ko = ev["kickoff_nl"][-5:]
        gekozen, hoe = None, None
        # 1. exact op naam
        for i, r in enumerate(bvd):
            if i in gebruikt:
                continue
            if (teamnames.norm(r["home"]) == teamnames.norm(ev["home"])
                    and teamnames.norm(r["away"]) == teamnames.norm(ev["away"])):
                gekozen, hoe = i, "exact"; break
        # 2. afkorting op beide kanten
        if gekozen is None:
            for i, r in enumerate(bvd):
                if i in gebruikt:
                    continue
                if (any(teamnames.is_abbreviation(x, y) for x, y in ((r["home"], ev["home"]), (ev["home"], r["home"])))
                        and any(teamnames.is_abbreviation(x, y) for x, y in ((r["away"], ev["away"]), (ev["away"], r["away"])))):
                    gekozen, hoe = i, "afkorting"; break
        # 3. aftraptijd + naamgelijkenis op minstens één kant
        if gekozen is None:
            kand = [(i, r) for i, r in enumerate(bvd)
                    if i not in gebruikt and bx_tijd(r["when"]) == ko]
            if len(kand) == 1:
                i, r = kand[0]
                s = max(sim(r["home"], ev["home"]), sim(r["away"], ev["away"]))
                if s >= 0.45:
                    gekozen, hoe = i, f"aftraptijd {ko} + naam {s:.2f}"
            elif len(kand) > 1:
                # Meer dan één duel op dezelfde minuut in dezelfde competitie (de PL speelt er
                # drie om 15:00). Dan beslist de naam binnen die groep, en alleen als de beste
                # er duidelijk bovenuit steekt — anders blijft het duel ongekoppeld.
                sc = sorted(((max(sim(r["home"], ev["home"]), sim(r["away"], ev["away"])), i)
                             for i, r in kand), reverse=True)
                if sc[0][0] >= 0.45 and (sc[0][0] - sc[1][0]) >= 0.15:
                    gekozen = sc[0][1]
                    hoe = f"aftraptijd {ko} + naam {sc[0][0]:.2f} (van {len(kand)} op dit tijdstip)"
        # 4. difflib als laatste
        if gekozen is None:
            best, score = None, 0.0
            for i, r in enumerate(bvd):
                if i in gebruikt:
                    continue
                s = min(sim(r["home"], ev["home"]), sim(r["away"], ev["away"]))
                if s > score:
                    best, score = i, s
            if score >= 0.72:
                gekozen, hoe = best, f"difflib {score:.2f}"
        if gekozen is None:
            alleen_api.append([comp, ev["home"], ev["away"], ev["kickoff_nl"]])
            rijen.append({**ev, "competition": comp, "bx": None, "hoe": "geen koppeling"})
            continue
        gebruikt.add(gekozen)
        hoe_tel[hoe.split()[0]] = hoe_tel.get(hoe.split()[0], 0) + 1
        rijen.append({**ev, "competition": comp, "bx": bvd[gekozen], "hoe": hoe})
    for i, r in enumerate(bvd):
        if i not in gebruikt:
            alleen_bx.append([comp, r["home"], r["away"], r["when"], r["odds"]])

print("koppelwijze over", len(rijen), "duels:", hoe_tel)
print("niet gekoppeld:", sum(1 for r in rijen if r["bx"] is None))
print("\nalleen bij The Odds API /events:", alleen_api or "geen")
print("alleen bij BetExplorer:", alleen_bx or "geen")
print()
for r in rijen:
    b = r["bx"]
    print(f"{r['kickoff_nl'][-5:]}  {r['competition'][:24]:24s} {r['home'][:24]:24s} - {r['away'][:24]:24s}"
          f"  <- {(b['home']+' - '+b['away'])[:40] if b else 'GEEN':40s} [{r['hoe']}]")
json.dump({"rijen": rijen, "alleen_bx": alleen_bx, "alleen_api": alleen_api, "hoe": hoe_tel},
          open("tmp-run/rb_dec23_match.json", "w"), indent=1, ensure_ascii=False)
