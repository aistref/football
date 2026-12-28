"""Stage 3 slot — data/source-health.json bijwerken met wat Run B van 28 dec gemeten heeft (par. 6b-3).

Eén doorlopende tekst per bron, chronologisch, oudste feit eerst; samenvoegen en niet herhalen.
"""
import json

P = "data/source-health.json"
d = json.load(open(P))
NU = "2026-12-28T03:09:39+00:00"
d["last_run"] = NU


def zet(naam, status, detail, *, rol=None, bewaar_oud=True):
    s = d["sources"].setdefault(naam, {})
    oud = s.get("detail")
    if bewaar_oud and isinstance(oud, str) and oud and oud != detail:
        detail = f"{oud} || {detail}"
    s["status"] = status
    s["last_checked"] = "2026-12-28"
    s["detail"] = detail
    if rol:
        s["role"] = rol


zet("fotmob", "http_403_zevenentwintigste_dag",
    "28 dec (run B): opnieuw 403, nu ook via idcheck.py op alle 33 id's. Zevenentwintigste dag op "
    "rij. Geen xG, geen context, geen marktvorm en geen voorbeschouwingsblok. Run A mat vanochtend "
    "hetzelfde.", bewaar_oud=False)
zet("the_odds_api", "ok_nul_credits_uitgegeven",
    "28 dec (run B): OK. 6021 over bij de sleutelcontrole en 6021 na de run — deze run gaf NUL "
    "credits uit, want er was geen competitie met duels om een bulk-aanroep voor te doen en Stage 0 "
    "had niets te markeren. Wel 12 /events-aanroepen (gratis) als tweede daglijst. Zes van de "
    "twaalf sportkeys die als NIET ACTIEF staan komen van deze runlijst; bij een lege kalender is "
    "dat de verwachte uitkomst.", bewaar_oud=False)
zet("espn", "ok_vijftien_van_zeventien_codes_nul_duels",
    "28 dec (run B): daglijst 28 én 29 dec over de 17 codes van de Run B-runlijst; 15 codes HTTP "
    "200 en 0 duels in het inzetvenster. cro.1 en hun.1 geven HTTP 400, onveranderd sinds 26 dec. "
    "De daglijst van 29 dec gaf wél 12 duels voor eng.3 en 12 voor eng.4, alle na 20:45 NL en dus "
    "buiten het venster van vandaag — dat is de controle die de hervattingsdatum van die twee "
    "divisies heeft rechtgezet.", bewaar_oud=False)
zet("betexplorer", "ok_zeventien_fixturepaginas_nul_is_today",
    "28 dec (run B): alle 17 fixturepagina's van de runlijst opgehaald, samen 125 rijen en NUL met "
    "is_today. Voor de negen competities met een lege fixturetabel gaf de competitiepagina eronder "
    "een hervattingsdatum.", bewaar_oud=False)
zet("footballdata_couk", "niet_gemeten_geen_duel",
    "28 dec (run B): niet opgevraagd — er was geen enkel duel om schoten voor op te zoeken. Status "
    "onveranderd sinds Run A van vanochtend, die P1 wél ophaalde.", bewaar_oud=False)
zet("understat", "foutpagina_geen_json",
    "28 dec (run B): niet opnieuw gemeten — Understat dekt vijf competities en geen daarvan staat "
    "op de Run B-runlijst, dus de bron kan hier per ontwerp niets bijdragen. Status onveranderd "
    "sinds 9 dec.", bewaar_oud=False)
zet("pinnacle_via_odds_api", "niet_gemeten_geen_duel",
    "28 dec (run B): niet opgevraagd — zonder duel is er geen eerlijke prijs af te leiden.",
    bewaar_oud=False)

zet("meetstand", "NUL_DUELS_de_reeks_staat_stil_om_een_andere_reden_dan_de_lat",
    "28 dec (run B, dag 22): nul duels in het inzetvenster, dus nul selecties, nul meetrijen en "
    "niets gemarkeerd. Dat is een andere soort nul dan de afgelopen weken: sinds 7 dec kwam elke "
    "lege Run B doordat de hoogste edge onder de lat van 12,0 pp bleef (27 dec: +10,35 pp op 108 "
    "selecties), vandaag doordat er niet gevoetbald wordt. De reeks staat onveranderd op 69 "
    "meetrijen, 49 gemarkeerd, 48 met een slotkoers, CLV -1,9% over 34 (t=-1,80). Voor Run B "
    "resteren nog drie meetdagen (29, 30 en 31 dec) à maximaal 3 gemarkeerde rijen.",
    bewaar_oud=False)
zet("prijsjacht", "NUL_SIGNALEN_geen_invoer_in_plaats_van_geen_voordeel",
    "28 dec (run B, dag 13): nul signalen en nul bets, en de reden verschilt van die van Run A van "
    "vanochtend. Run A had drie duels met volledige dekking bij Pinnacle én Unibet NL en vond "
    "daar geen prijs boven de lat; Run B had geen enkel duel om te vergelijken. Nul van de twee "
    "sporen had vandaag invoer. Het dagplafond van 6 bets over Run A en B staat op 0 van de 6.",
    bewaar_oud=False)
zet("prijsjacht_stand", "ZESTIEN_AFGEWIKKELD_plus_5_40_eenheden_CLV_plus_4_4_pct",
    "28 dec (run B): onveranderd sinds Run A van vanochtend. 16 afgewikkelde picks, 6 gewonnen en "
    "10 verloren, lopende stand +5,40 eenheden = EUR 27,00. CLV tegen Pinnacle +4,38% (t=+1,81), "
    "slotkoers verslagen in 9 van 16. Regel 18 vraagt 30 picks met slotkoers; het zijn er 16. De "
    "verliesgrens van -50 eenheden is niet in zicht.", bewaar_oud=False)
zet("herijking_fitted_through", "STRUCTUREEL_achter_zolang_de_meetstand_loopt",
    "28 dec (run B): `calibration.py settle` wikkelde 0 waarnemingen af (11.085 van 11.202 "
    "compleet, 117 open) en `fitted_through` staat onveranderd op 2026-12-01, a=1,029 / b=0,019 "
    "over 9564 gevallen. Het commando is wel gedraaid, zoals par. 6b-5c eist, en deed er ruim "
    "vijftien minuten over omdat het per open rij op de dode Fotmob-bron wacht. Geen actiepunt.",
    bewaar_oud=False)
zet("kalibratie_arm_schoten_xg", "ONVERANDERD_plus_2_49_min_5_11",
    "28 dec (run B): letterlijk gelijk aan de meting van Run A van vanochtend (+2,49 pp op "
    "longshots, -5,11 pp op favorieten over 11.202 uitkomsten). Deze run heeft geen waarneming "
    "toegevoegd en geen waarneming afgewikkeld.", bewaar_oud=False)
zet("stage_min_2_shallow_clone", "VALS_ALARM_OPNIEUW_112_van_112_takken_nu_op_INHOUD_nagelegd",
    "28 dec (run B): de container kreeg de repo opnieuw als ondiepe kloon (54 commits lokaal) en "
    "`git merge-base HEAD <tak>` gaf voor 112 van de 112 takken niets terug. Deze run heeft de "
    "jongste tak met een eigen geschiedenis niet alleen geteld maar inhoudelijk nagelegd, zoals "
    "par. 3 Stage -2 punt 2 van 27 sep voorschrijft: origin/claude/elegant-cannon-qcjv3x (16 dec "
    "16:21) is byte-identiek aan de wortelcommit van main (1868ce8, 16 dec 16:48) op picks.jsonl "
    "(631 regels), _shared-rules.md (312.400 bytes) en run-b.md (7.586 bytes). De geschiedenis van "
    "main is op 16 dec 16:48 als nieuwe wortel opgezet; de 112 oudere takken hangen aan de "
    "geschiedenis van vóór die knip en zijn door die wortelcommit volledig ingelezen. Niets te "
    "mergen.", bewaar_oud=False)
zet("scheduler", "RUN_A_EN_RUN_B_GEDRAAID_op_28_dec",
    "28 dec: Run A is om 03:10 CET door de geplande taak zelf aangezet en Run B om 04:09 CET. "
    "Beide hebben gedraaid en beide staan op main.", bewaar_oud=False)
zet("engelse_rondes_buiten_het_inzetvenster", "GEEN_GAT_maar_de_hervattingsdatum_van_EFL_was_fout",
    "28 dec (run B): League One en League Two hervatten op 29 december en niet op 1 januari, zoals "
    "het runrapport van Run B van 27 dec noteerde. ESPN geeft voor beide divisies 12 duels op "
    "29 dec (11 om 20:45 NL, 1 om 21:00) en de BetExplorer-fixturepagina zet die 12 rijen bovenaan "
    "met `when = 'Tomorrow 20:45'`. De fout zit in het AFLEZEN: wie de verzameling when-waarden "
    "alfabetisch sorteert om de vroegste te vinden, krijgt 01.01.2027 boven 'Tomorrow'. "
    "betexplorer.py levert de rijen in paginavolgorde en doet dat goed; geen code aangeraakt. "
    "Gevolg: de Run B van 29 december krijgt 24 duels, de volste lijst sinds Tweede Kerstdag.")
zet("espn_cro1_hun1_http_400", "DERDE_DAG_zelfde_fout_afgedekt_door_twee_andere_bronnen",
    "28 dec (run B): cro.1 en hun.1 geven voor de derde dag op rij HTTP 400. Conform espn.py "
    "('raad geen codes') blijft dat zo. Beide competities liggen tot ver in januari stil (Kroatië "
    "19 jan, Hongarije 30 jan) en voor allebei dekken de BetExplorer-competitiepagina en het "
    "ontbreken van een sportkey het gat af. Pas als Kroatië op 19 januari hervat, heeft dit duel "
    "één bron minder dan de rest.")

json.dump(d, open(P, "w"), indent=1, ensure_ascii=False)
print(f"source-health.json bijgewerkt — {len(d['sources'])} bronnen")
