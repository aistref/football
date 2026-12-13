"""Koppelt de /events-daglijst aan de BetExplorer-rijen van vandaag, op BEIDE ploegnamen met
`meetstand.resolve` als terugval (par. 3 Stage 1: twee bronnen, en een naamverschil is geen dekkingsgat).
"""
import json
from datetime import date
from scripts import meetstand, teamnames

DAY = date(2026, 12, 13)

# Eén handmatige alias: The Odds API noemt de Portugese club "Sporting Lisbon", BetExplorer
# "Sporting CP". `teamnames.norm` en `meetstand.resolve` koppelen die twee niet, en zonder deze
# regel leest dat als een dekkingsgat in plaats van als een naamverschil (par. 3 Stage 1).
ALIAS = {"sporting lisbon": "sporting cp", "sporting cp": "sporting lisbon",
         # 9 dec 2026: The Odds API noemt de Baskische club "Athletic Bilbao", BetExplorer
         # "Ath Bilbao". Dezelfde stille faalvorm als Sporting op 8 dec en Kasimpasa op 7 dec.
         "athletic bilbao": "ath bilbao", "ath bilbao": "athletic bilbao",
         # Drie keer hetzelfde patroon in de Champions League: BetExplorer laat het eerste
         # woord weg waar The Odds API het voluit schrijft. `meetstand.resolve` vangt alleen
         # het omgekeerde (een PLAATSNAAM erachter), dus deze vallen erbuiten. Zonder deze
         # regels leest een naamverschil als een dekkingsgat (par. 3 Stage 1).
         "real betis": "betis", "betis": "real betis",
         "rc lens": "lens", "lens": "rc lens",
         "borussia dortmund": "dortmund", "dortmund": "borussia dortmund",
         "inter milan": "inter", "inter": "inter milan",
         "psv eindhoven": "psv", "psv": "psv eindhoven",
         "atletico madrid": "atl madrid", "atl madrid": "atletico madrid",
         # 12 dec 2026: twee nieuwe gevallen van hetzelfde patroon. BetExplorer laat bij de
         # Belgische club het voorvoegsel weg en kort Standard af; bij de Turkse club schrijft
         # hij "Erzurumspor" waar The Odds API "Erzurum BB" (Büyüksehir Belediyespor) gebruikt.
         # Zonder deze regels leest een naamverschil als een dekkingsgat (par. 3 Stage 1).
         "sv zulte waregem": "waregem", "waregem": "sv zulte waregem",
         "standard liege": "st liege", "st liege": "standard liege",
         "erzurum bb": "erzurumspor", "erzurumspor": "erzurum bb",
         "kasimpasa sk": "kasimpasa", "kasimpasa": "kasimpasa sk",
         # 13 dec 2026: drie nieuwe gevallen van hetzelfde patroon, en één ervan is er GEEN —
         # "Atletico Madrid" staat hierboven al als "atl madrid" en BetExplorer schrijft vandaag
         # "Atl. Madrid", wat na `norm` op precies die vorm uitkomt. Deze drie zijn nieuw:
         # BetExplorer laat bij Brighton het achtervoegsel weg, bij PSV het eerste woord (de
         # omgekeerde richting van "psv eindhoven" hierboven, die hier dus al in staat) en bij
         # de Belgische club kort hij "Union Saint-Gilloise" af tot "Royale Union SG".
         "brighton and hove albion": "brighton", "brighton": "brighton and hove albion",
         "union saint gilloise": "royale union sg", "royale union sg": "union saint gilloise",
         "vitoria sc": "vitoria guimaraes", "vitoria guimaraes": "vitoria sc",
         "sc telstar": "telstar", "telstar": "sc telstar"}


def same(a: str, b: str) -> bool:
    na, nb = teamnames.norm(a), teamnames.norm(b)
    return na == nb or ALIAS.get(na) == nb or ALIAS.get(nb) == na
rl = json.load(open("tmp-run/ra_dec13_runlist.json"))
bx = json.load(open("tmp-run/ra_dec13_bx.json"))

n_ok = n_tot = 0
koppeling = {}
for naam, rows in rl["per_comp"].items():
    kand = [b for b in bx.get(naam, {}).get("rows", []) if b["vandaag"]]
    for r in rows:
        n_tot += 1
        hit = next((b for b in kand
                    if same(b["home"], r["home"]) and same(b["away"], r["away"])), None)
        via = "exact"
        if hit is None and kand:
            h = meetstand.resolve(r["home"], [b["home"] for b in kand])
            a = meetstand.resolve(r["away"], [b["away"] for b in kand])
            hit = next((b for b in kand if b["home"] == h and b["away"] == a), None)
            via = "resolve"
        n_ok += hit is not None
        koppeling[f"{naam}|{r['home']} – {r['away']}"] = (
            {"bx_home": hit["home"], "bx_away": hit["away"], "odds": hit["odds"],
             "books": hit["books"], "via": via} if hit else None)
        print(f"  {r['kickoff_nl'][11:]}  {naam[:24]:24s} {r['home'][:18]:18s} – {r['away'][:18]:18s} : "
              + (f"BX {hit['odds']} ({hit['books']} boeken, {via})" if hit else "NIET bij BetExplorer"))
print(f"\nbevestigd door een tweede bron: {n_ok} van {n_tot}")

# de omgekeerde richting: duels die BetExplorer vandaag heeft en /events niet
extra = []
for naam in rl["mee"]:
    kand = [b for b in bx.get(naam, {}).get("rows", []) if b["vandaag"]]
    ev = rl["per_comp"].get(naam, [])
    for b in kand:
        hit = next((r for r in ev if same(b["home"], r["home"]) and same(b["away"], r["away"])), None)
        if hit is None:
            h = meetstand.resolve(b["home"], [r["home"] for r in ev]) if ev else None
            a = meetstand.resolve(b["away"], [r["away"] for r in ev]) if ev else None
            hit = next((r for r in ev if r["home"] == h and r["away"] == a), None)
        if hit is None:
            extra.append((naam, b["home"], b["away"], b["when"], b["odds"]))
print("duels die BetExplorer vandaag heeft en /events NIET:", extra if extra else "geen")
json.dump({"koppeling": koppeling, "bevestigd": n_ok, "totaal": n_tot, "extra_bij_bx": extra},
          open("tmp-run/ra_dec13_match.json", "w"), indent=1, ensure_ascii=False)
