"""Koppelt de daglijst aan de BetExplorer-rijen van vandaag, op BEIDE ploegnamen met
`meetstand.resolve` als terugval (par. 3 Stage 1: twee bronnen, en een naamverschil is geen
dekkingsgat). Nieuw vandaag: de vier bekerslugs die vanochtend aan `betexplorer.KNOWN_LEAGUE_URLS`
zijn toegevoegd, en de aliassen voor de Spaanse bekerronde.
"""
import json
from datetime import date
from scripts import meetstand, teamnames

DAY = date(2026, 12, 16)

ALIAS = {"sporting lisbon": "sporting cp", "sporting cp": "sporting lisbon",
         "athletic bilbao": "ath bilbao", "ath bilbao": "athletic bilbao",
         "real betis": "betis", "betis": "real betis",
         "rc lens": "lens", "lens": "rc lens",
         "borussia dortmund": "dortmund", "dortmund": "borussia dortmund",
         "inter milan": "inter", "inter": "inter milan",
         "psv eindhoven": "psv", "psv": "psv eindhoven",
         "atletico madrid": "atl madrid", "atl madrid": "atletico madrid",
         "sv zulte waregem": "waregem", "waregem": "sv zulte waregem",
         "standard liege": "st liege", "st liege": "standard liege",
         "erzurum bb": "erzurumspor", "erzurumspor": "erzurum bb",
         "kasimpasa sk": "kasimpasa", "kasimpasa": "kasimpasa sk",
         "brighton and hove albion": "brighton", "brighton": "brighton and hove albion",
         "union saint gilloise": "royale union sg", "royale union sg": "union saint gilloise",
         "vitoria sc": "vitoria guimaraes", "vitoria guimaraes": "vitoria sc",
         "sc telstar": "telstar", "telstar": "sc telstar",
         # 16 dec 2026, eerste bekerdag: The Odds API schrijft de Spaanse clubs met hun
         # voorvoegsel (CD/UE) of voluit, BetExplorer kort af. Zonder deze regels leest een
         # naamverschil als een dekkingsgat (par. 3 Stage 1) — zeven van de elf Spaanse rijen.
         "cd castellon": "castellon", "castellon": "cd castellon",
         "cd mirandes": "mirandes", "mirandes": "cd mirandes",
         "deportivo la coruna": "dep a coruna", "dep a coruna": "deportivo la coruna",
         "reus fc reddis": "reus fcr", "reus fcr": "reus fc reddis",
         "ue sant andreu": "sant andreu", "sant andreu": "ue sant andreu",
         "arosa": "arosa sc", "arosa sc": "arosa",
         "ca osasuna": "osasuna", "osasuna": "ca osasuna",
         "alaves": "deportivo alaves", "deportivo alaves": "alaves",
         "jagiellonia bialystok": "jagiellonia", "jagiellonia": "jagiellonia bialystok",
         "pogon szczecin": "pogon szczecin",
         # KNVB Beker: de namen komen van de ESPN site-API.
         "feyenoord rotterdam": "feyenoord", "feyenoord": "feyenoord rotterdam",
         "hsv hoek": "hoek", "hoek": "hsv hoek"}


def same(a: str, b: str) -> bool:
    na, nb = teamnames.norm(a), teamnames.norm(b)
    return na == nb or ALIAS.get(na) == nb or ALIAS.get(nb) == na


rl = json.load(open("tmp-run/ra_dec16_runlist.json"))
bx = json.load(open("tmp-run/ra_dec16_bx.json"))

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
        print(f"  {r['kickoff_nl'][11:]}  {naam[:22]:22s} {r['home'][:20]:20s} – {r['away'][:20]:20s} : "
              + (f"BX {hit['odds']} ({hit['books']} boeken, {via})" if hit else "NIET bij BetExplorer"))
print(f"\nbevestigd door een tweede bron: {n_ok} van {n_tot}")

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
print("duels die BetExplorer vandaag heeft en de daglijst NIET:", extra if extra else "geen")
json.dump({"koppeling": koppeling, "bevestigd": n_ok, "totaal": n_tot, "extra_bij_bx": extra},
          open("tmp-run/ra_dec16_match.json", "w"), indent=1, ensure_ascii=False)
