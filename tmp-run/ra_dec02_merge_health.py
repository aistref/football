"""Verenig data/source-health.json van Run A en Run B van 2 dec 2026 (§3 Stage -2).

Beide runs hebben dezelfde dag gemeten en botsten op dit bestand. De vereniging is het
antwoord: 18 bronnen zijn door precies een van beide gewijzigd (die versie nemen), 3 door
beide (dan beide waarnemingen naast elkaar bewaren), en elk bracht een nieuwe sleutel mee.
"""
import json, sys

SP = sys.argv[1]
o = json.load(open(f"{SP}/ours.json"))
t = json.load(open(f"{SP}/theirs.json"))
b = json.load(open(f"{SP}/base.json"))

m = json.loads(json.dumps(t))          # basis: Run B, later en met zijn eigen nieuwe sleutel
OS, TS, BS, MS = o["sources"], t["sources"], b["sources"], m["sources"]

samen = []
for k in set(OS) | set(TS):
    ob, tb, bb = OS.get(k), TS.get(k), BS.get(k)
    if ob is None:
        continue                       # alleen bij Run B: staat er al
    if tb is None or tb == bb:
        MS[k] = ob                     # alleen door Run A gewijzigd
        continue
    if ob == bb:
        continue                       # alleen door Run B gewijzigd
    samen.append(k)                    # beide gewijzigd

def verenig(k, status, kop):
    MS[k] = dict(TS[k])
    MS[k]["status"] = status
    MS[k]["detail"] = kop
    MS[k]["waarnemingen_2_dec_2026"] = {"run_a": OS[k].get("detail", ""),
                                        "run_b": TS[k].get("detail", "")}

verenig("fotmob", "http_401_x_mas_vereist_extern_bevestigd",
    "2 dec: TWEE METINGEN VAN DEZELFDE DAG, VERENIGD (par. 3 Stage -2). Run A stelde de oorzaak "
    "vast en kreeg die extern bevestigd: Fotmob heeft de verplichte x-mas-controle aangezet op de "
    "publieke /api/data/-endpoints per 2026-12-02 00:00 UTC. Run B mat later op de dag ONVERANDERD "
    "OM en voegde een feit toe dat Run A niet had: ook de oude padvorm /api/matches?date=... geeft "
    "404, dus er is geen tweede pad dat zonder token werkt. Beide runs: lege 401 met "
    "x-mas-rejected: missing, homepage 200. Geen van beide heeft de tokencontrole omzeild. De "
    "volledige tekst van beide metingen staat onder waarnemingen_2_dec_2026.")

verenig("understat", "site_offline_onderhoudspagina",
    "2 dec: TWEE METINGEN VAN DEZELFDE DAG, VERENIGD (par. 3 Stage -2). Run B mat het foutbeeld "
    "(200, 26.719 bytes, geen JSON - zestiende aaneengesloten meting) en noteerde dat Understat "
    "geen enkele competitie van de Run B-runlijst dekt. Run A stelde daarna de OORZAAK vast, en "
    "die is fundamenteel anders dan 'geen JSON': elke url geeft hetzelfde antwoord, md5 "
    "7942487b2c, ook een pad dat niet bestaat, met als enige zichtbare tekst 'Understat.com We "
    "will come back soon'. Een onderhouds-/offlinepagina voor de hele site; van onze kant niets "
    "te repareren. Beide teksten staan onder waarnemingen_2_dec_2026.")

verenig("xgscore", "LEEFT_parser_was_stuk_en_is_gerepareerd",
    "2 dec: TWEE METINGEN VAN DEZELFDE DAG, EN DE TWEEDE ACHTERHAALT DE EERSTE - maar beide "
    "blijven staan, want ze zijn beide echt gemeten (par. 3 Stage -2). Run B mat 'fetch_today() "
    "geeft 0 regels, onveranderd sinds 20 sep' en dat was op dat moment waar: hij draaide met de "
    "GEBROKEN parser. Run A ging daarna op verzoek van de gebruiker zoeken WAAROM, en de bron "
    "bleek nooit dicht te zijn geweest: de dagpagina gaf 200 met elf fixtureblokken, en twee van "
    "de zes patronen braken op een jsaction-attribuut dat xGscore had bijgeschreven. Na de "
    "reparatie geeft fetch_today() weer elf voorspellingen. De status is daarom die van Run A; de "
    "nulmeting van Run B is de laatste waarneming met de oude parser. Beide staan onder "
    "waarnemingen_2_dec_2026.")

m["updated"] = max(o["updated"], t["updated"])
m["last_run"] = max(o.get("last_run", ""), t.get("last_run", ""))
for k in ("last_run_run_a", "last_run_run_b"):
    if k in o and k not in m:
        m[k] = o[k]
m["_merge_note"] = (
    "2 dec 2026: Run A en Run B hebben op dezelfde dag beide gemeten en botsten op dit bestand. "
    "Verenigd conform par. 3 Stage -2: 18 bronnen door een van beide gewijzigd (die versie "
    "genomen), 3 door beide (fotmob, understat, xgscore - beide waarnemingen naast elkaar bewaard "
    "onder waarnemingen_2_dec_2026), en de nieuwe sleutel van elk behouden "
    "(bronnendiagnose_2_dec_2026 van Run A, footballdata_mls_bra van Run B). Niets weggegooid.")

json.dump(m, open("data/source-health.json", "w"), indent=2, ensure_ascii=False)
print("met de hand verenigd:", sorted(samen))
print("totaal:", len(MS), "bronnen · nieuwe sleutels t.o.v. de basis:",
      sorted(set(MS) - set(BS)))
