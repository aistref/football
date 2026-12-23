"""Stage 3 slot — data/source-health.json bijwerken met wat deze run gemeten heeft (par. 6b-3)."""
import json
from datetime import date

P = "data/source-health.json"
DAY = "2026-12-23"
h = json.load(open(P))
S = h["sources"]


def zet(naam, status, note, detail_key=None, detail=None):
    s = S.setdefault(naam, {})
    s["status"] = status
    s["last_checked"] = DAY
    s["note"] = note
    if detail_key:
        # `detail` is in dit bestand soms een dict en soms een string. Par. 3 Stage -2 eist
        # bewaren naast elkaar, nooit overschrijven: bij een dict komt er een sleutel bij,
        # bij een string wordt de nieuwe waarneming eraan geplakt met de datum ervoor.
        cur = s.get("detail")
        if isinstance(cur, dict) or cur is None:
            d = s.setdefault("detail", {})
            d[detail_key] = detail
        else:
            s["detail"] = f"{cur} | {detail_key}: {detail}"


zet("fotmob", "http_403_drieentwintigste_dag",
    "23 dec, Run B: idcheck.py geeft 33 van de 33 competitie-id's HTTP 403. Afsluitcode 1, maar de "
    "oorzaak is deze bronstoring en geen fout id — alle 33 falen met dezelfde fout, ook de twaalf "
    "die vandaag toch al stil zijn.",
    "run_b_23_dec_2026", "33/33 HTTP 403")
zet("the_odds_api", "ok",
    "23 dec, Run B: 25 actieve competities, 24 van 36 sportkeys van de repo actief. 3 credits "
    "uitgegeven (1 bulk h2h+spreads+totals), 6232 over van 20.000.",
    "run_b_23_dec_2026", "3 credits, 6232 over")
zet("betexplorer", "ok",
    "23 dec, Run B: alle 17 fixturepagina's van de runlijst geleverd (118-163 KB). Eén duel met "
    "een label van vandaag; de zestien stille competities noemen alle zestien een "
    "hervattingsdatum op de pagina zelf.",
    "run_b_23_dec_2026", "17/17 pagina's, 1 duel vandaag")
zet("footballdata_couk", "ok",
    "23 dec, Run B: G1 (Griekenland) is een hoofdbestand met schoten; het enige duel van de dag "
    "is doorgerekend op schoten-xG en op de splitsmethode.",
    "run_b_23_dec_2026", "G1 ok")
zet("understat", "foutpagina_geen_json",
    "23 dec, Run B: onveranderd sinds 9 dec. Raakt alleen p_xg_understat in het kalibratieblok.")
zet("espn_site_api", "cro_1_BESTAAT_NIET_MEER_de_rest_ok",
    "23 dec, Run B: cro.1/scoreboard geeft HTTP 400 en cro.1/standings antwoordt letterlijk "
    "{\"code\":404,\"message\":\"League 'cro.1' not found\"}. Acht alternatieve schrijfwijzen "
    "(hrv.1, croatia.1, cro.prva, cro.hnl, cro.supersport en varianten) bestaan evenmin. "
    "cze.1 en rou.1 geven wél HTTP 200 met nul events, dus de daglijst werkt voor de rest. "
    "Tweede dag op rij; gisteren was alleen de HTTP 400 zichtbaar, vandaag ook de reden. "
    "Raak geen code: 15 van de 17 Run B-competities hebben er nu een (hun.1 bestond al niet).",
    "run_b_23_dec_2026", "cro.1 weg, cze.1/rou.1/gre.1 ok")
zet("betexplorer_pagina_vs_fixturetabel", "NIEUW_de_PAGINA_noemt_de_hervattingsdatum_ook_bij_nul_rijen",
    "23 dec, Run B. Run B van 22 dec liet open of een lege fixturetabel een stille bron of een "
    "lege kalender is. Antwoord: de fixturetabel geeft nul rijen bij een lange onderbreking, maar "
    "de PAGINA noemt de eerstvolgende speeldatum wel in dd.mm.yyyy-vorm. Vandaag voor alle zestien "
    "stille competities van de Run B-runlijst gedraaid en zestien van de zestien gaven een datum: "
    "ESP 2 jan, NED 8 jan, ROU en GER 15 jan, SUI 16 jan, AUT 22 jan, CRO 23 jan, BRA 27 jan, CZE "
    "en HUN 30 jan, USA 20 feb, NOR 13 mrt, SWE 4 apr; ITA-B, ENG-L1 en ENG-L2 hervatten op 26 dec "
    "en staan daarom met een dag-en-maandlabel. Nul credits, één verzoek per competitie. "
    "Zie tmp-run/rb_dec23_hervat.py.",
    "run_b_23_dec_2026", "16/16 een datum")
zet("prijsjacht", "DERDE_nulronde_op_rij_maar_tien_selecties_in_totaal",
    "23 dec, Run B: nul signalen op één duel. Pinnacle en Unibet NL noteren het allebei, dus de "
    "vertaler was nergens nodig. Unibet NL biedt alleen h2h en totals en staat op alle vijf "
    "selecties ONDER eerlijk, van -5,25% tot -10,73%. Reeks: 1, 1, 4, 6, 0, 0, 0. De drie nullen "
    "beslaan samen tien Unibet-selecties over twee duels plus één lege dag — dat is een uitspraak "
    "over de kerstkalender en niet over het boek.",
    "run_b_23_dec_2026", "0 signalen, 5 selecties, beste -5,25%")
zet("meetstand", "nul_rijen_hoogste_edge_2_36_pp_onder_de_lat",
    "23 dec, Run B: elf selecties in de koersband over vier markten op één duel; de hoogste staat "
    "op +2,36 pp tegen een lat van 12,0 pp. Nul meetrijen, nul gemarkeerd voor een slotkoers.",
    "run_b_23_dec_2026", "0 rijen, hoogste +2,36 pp")
zet("pinnacle_vergelijking", "KLEINSTE_AFWIJKING_in_tien_dagen_2_80_pp_en_dus_geen_enkele_rij",
    "23 dec, Run B: schoten-xG geeft 49,5/26,8/23,8 tegen Pinnacle de-vigd 52,3/25,7/22,0 — "
    "-2,80 pp op de thuiskans. Dat is de kleinste afwijking sinds 13 december, toen hier nog "
    "'de lat selecteert de grootste oneenigheid, drie van drie boven 13 pp' stond. De twee "
    "waarnemingen sluiten op elkaar aan: een lat van 12 pp op één methode gaat alleen af bij "
    "onenigheid, dus een dag met overeenstemming levert per constructie nul rijen. Eén duel, "
    "geen reeks.",
    "run_b_23_dec_2026", "-2,80 pp op de thuiskans")
zet("poort_5_tweede_methode", "EENS_op_de_sterkste_selectie_anders_dan_20_en_22_dec",
    "23 dec, Run B: op Under 2.5 staan beide methodes boven de marktkans (+2,36 pp schoten-xG, "
    "+24,95 pp splits). Eens over de richting, oneens over de omvang: 2,54 tegen 1,69 verwachte "
    "doelpunten. Onder het gewone regime zou poort 5 deze selectie niet hebben geblokkeerd.")
zet("herijking_fitted_through", "STRUCTUREEL_achter_zolang_de_meetstand_loopt",
    "23 dec, Run B: fitted_through = 2026-12-01, 22 dagen oud. Oorzaak bekend en geen overgeslagen "
    "stap: recalibrate.observations fit op p_mean en de kalibratierijen sinds 7 dec dragen dat "
    "veld niet. calibration.py settle is wél gedraaid (0 afgewikkeld, 108 van 11.004 open). "
    "De vraag ligt sinds 19 dec bij de gebruiker en is hier niet opnieuw gesteld.")
zet("margelogboeken_zonder_fotmob", "stats_en_goalbias_opnieuw_AFGEBROKEN_en_dat_kost_niets",
    "23 dec, Run B: margins.py stats en goalbias zijn gestart en na ruim twintig minuten "
    "afgebroken, net als in Run A van vanochtend. attach_results haalt voor 232 van de 2834 "
    "wedstrijden met een lambdapaar nog een eindstand op via een Fotmob die 403 geeft, met een "
    "ESPN-terugval over tientallen codes. De reeks eindigt hoe dan ook op 1 december en er is "
    "vandaag geen duel met een lambdapaar bij gekomen, dus 6f en 6g zijn onveranderd.")
zet("stage_min_2_shallow_clone", "vals_alarm_opnieuw_108_van_110_takken",
    "23 dec, Run B: ondiep gemeten 108 van de 110 takken met 'eigen' commits; na --unshallow "
    "(54 -> 905 commits) nul van de 110. Vijfde run op rij.")
zet("stage_min_2_branchaudit", "110_takken_main_is_superset_nul_te_mergen",
    "23 dec, Run B: per record over alle vijf de logboeken. picks, context-log en calibration "
    "volledig; 4 shadow-rijen (de bewuste dubbeltelling van 7 nov, NIET aangevuld) en 97 "
    "bladpaden in source-health die per ontwerp worden overschreven.")
zet("scheduler", "run_b_vannacht_vanzelf_afgegaan_na_run_a",
    "23 dec: de geplande taak van Run B is om 03:07 UTC vanzelf afgegaan, na Run A om 02:07 UTC.")

h["updated"] = DAY
json.dump(h, open(P, "w"), indent=1, ensure_ascii=False)
print("source-health bijgewerkt:", DAY, "·", len(S), "bronnen")
