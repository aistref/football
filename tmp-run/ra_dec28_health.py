"""Stage 3 slot — data/source-health.json bijwerken met wat deze run gemeten heeft (par. 6b-3).

Eén doorlopende tekst per bron, chronologisch, oudste feit eerst; samenvoegen en niet herhalen.
"""
import json
from datetime import datetime, timezone

P = "data/source-health.json"
d = json.load(open(P))
NU = "2026-12-28T03:10:00+00:00"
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
    "28 dec (run A): opnieuw 403 op de API. Zevenentwintigste dag op rij. Geen xG, geen context "
    "(poort 7 niet meetbaar), geen marktvorm en geen voorbeschouwingsblok.", bewaar_oud=False)
zet("the_odds_api", "ok",
    "28 dec (run A): OK. 6057 over bij de sleutelcontrole, 6021 na de run. 26 actieve "
    "voetbalcompetities, 24 van de 36 sportkeys van de repo actief. Eén bulk-aanroep à 3 credits "
    "(Primeira Liga) plus 33 voor drie slotkoersen = 36 deze run.", bewaar_oud=False)
zet("espn", "ok_drie_duels_run_a",
    "28 dec (run A): daglijst 28 én 29 dec over 22 codes; 3 duels in het inzetvenster, alle drie "
    "in de Primeira Liga, plus de drie uitslagen van 27 dec. Ekstraklasa geeft onveranderd HTTP "
    "400 op pol.1 (winterstop, niet opnieuw gemeten).", bewaar_oud=False)
zet("betexplorer", "ok_fixturepagina_portugal",
    "28 dec (run A): één fixturepagina (Liga Portugal, 10 rijen); bevestigde alle 3 de duels van "
    "het inzetvenster op naam.", bewaar_oud=False)
zet("footballdata_couk", "ok_P1_met_schoten",
    "28 dec (run A): schoten voor P1 (Primeira Liga), de enige competitie met duels vandaag. "
    "Alle 3 de duels kregen zowel een schoten-xG-kans als een splitskans.", bewaar_oud=False)
zet("understat", "foutpagina_geen_json",
    "28 dec (run A): niet opnieuw gemeten — de Primeira Liga valt buiten de vijf competities die "
    "Understat dekt, dus de bron kon vandaag aan geen enkel duel bijdragen. Status onveranderd "
    "sinds 9 dec.", bewaar_oud=False)
zet("pinnacle_via_odds_api", "ok_drie_van_drie",
    "28 dec (run A): 1X2 op 3 van 3 duels, marge 3,71-4,36%.", bewaar_oud=False)

zet("meetstand", "EERSTE_MEETRIJ_SINDS_24_DEC_na_twee_dagen_nul",
    "28 dec (run A, dag 22): 3 duels in het inzetvenster, alle 3 doorgerekend op schoten-xG en "
    "alle 3 ook op splits. 32 selecties in de koersband en EEN daarvan haalt de lat van 12,0 pp: "
    "C.D. Nacional +2.5 @1.9702 bij Matchbook (beurs, na 2% commissie) op +15,17 pp bij een "
    "modelkans van 65,9%. Dat is de eerste meetrij van Run A na twee dagen nul (27 dec: 123 "
    "selecties, hoogste +11,75 pp; 26 dec idem nul). De rij is gemarkeerd voor een slotkoers; de "
    "reeks komt daarmee op 49 gemarkeerde rijen waarvan 40 met een slotkoers, en groeit morgen "
    "naar 41.", bewaar_oud=False)
zet("meetrij_handicap_op_de_underdog_tegen_het_margelogboek",
    "SAMENVAL_de_meetrij_van_vandaag_is_het_geval_waarvoor_de_leeswijzer_van_5f_waarschuwt",
    "28 dec (run A): de enige meetrij van vandaag is een handicap van +2.5 op de underdog in een "
    "duel met een duidelijke favoriet (lambda-ratio 2,61/0,75 = 3,5). De leeswijzer onder "
    "`margins.py stats` zegt met zoveel woorden dat een positief verschil bij 'favoriet wint met "
    "3 of meer' betekent dat het scoregrid onderschat hoe scheef zulke duels aflopen, en dat de "
    "routine daardoor waarde ziet in een handicap op de underdog die er niet is. Dat verschil "
    "staat vandaag op +0,8 pp bij 3-of-meer en +1,9 pp bij 4-of-meer over 679 duels met een "
    "favoriet. De meetrij is dus niet tegengehouden (de meetstand kent poort 6/8/9 niet) maar "
    "staat wél in de categorie waarvan dit logboek zegt dat ze te mooi wordt voorgesteld. "
    "Vastgelegd als waarneming; geen parameter verzet (par. 6d).")
zet("meetrij_tegen_pinnacle", "TEGENGESTELD_aan_27_dec_Pinnacle_spreekt_de_meetrij_tegen",
    "28 dec (run A): de meetrij staat op het duel met de grootste afwijking tussen de eigen "
    "schoten-xG-kans en de de-vigde Pinnacle-prijs (+10,33 pp van de drie duels; gemiddelde "
    "5,59 pp), en op de kant waar die afwijking vandaan komt: het model geeft Porto 76,8% en "
    "Pinnacle 87,1%. Op 27 dec viel zo'n samenval de andere kant op — toen stond het "
    "prijsjachtsignaal op dezelfde kant als de modelafwijking. Vandaag spreekt de scherpste "
    "bookmaker de meetrij tegen. Eén duel op één rundag.")
zet("prijsjacht", "NUL_SIGNALEN_volledige_dekking_de_prijzen_zaten_er_gewoon_onder",
    "28 dec (run A, dag 13): nul signalen op 3 duels, dus nul bets. Pinnacle noteert alle drie de "
    "duels en Unibet NL ook, met zowel h2h als totals op alle drie — de vergelijking kon overal "
    "gemaakt worden en de vertaler was niet nodig. De hoogste EV van de dag is -0,04% (Over 2.5 "
    "@1.92 bij Marítimo - Braga), de laagste -6,73%. Nul van de drie boven 0%, nul boven de lat "
    "van 2,0%. BETS_PER_RUN (3) bindt niet.", bewaar_oud=False)
zet("prijsjacht_stand", "ZESTIEN_AFGEWIKKELD_plus_5_40_eenheden_CLV_plus_4_4_pct",
    "28 dec (run A): de drie prijsjachtpicks van 27 dec zijn afgewikkeld — Modena - Palermo 1-1 "
    "(X @3.30 gewonnen), Coventry - Chelsea 1-3 (1 @5.20 verloren), Sampdoria - Hellas Verona 2-3 "
    "(X @3.15 verloren). Per saldo +0,30 eenheden. Lopende stand +5,40 eenheden = EUR 27,00 over "
    "16 afgewikkelde picks. CLV tegen Pinnacle +4,38% (t=+1,81), slotkoers verslagen in 9 van 16. "
    "Regel 18 vraagt 30 afgewikkelde picks met slotkoers voordat de stop-en-doorgaanvraag wordt "
    "voorgelegd; het zijn er 16. De verliesgrens van -50 eenheden is niet in zicht.",
    bewaar_oud=False)
zet("herijking_fitted_through", "STRUCTUREEL_achter_zolang_de_meetstand_loopt",
    "28 dec (run A): `calibration.py settle` wikkelde 27 waarnemingen af (11.085 van 11.193 "
    "compleet, 108 open) en `fitted_through` bleef op 2026-12-01 staan, met a=1,029 / b=0,019 "
    "over 9564 gevallen. De FOUT-regel van `meta.py integriteit` hierover is in dit regime een "
    "valse melding, om de reden die Run A op 12 dec heeft gediagnosticeerd: "
    "`recalibrate._uit_kalibratielogboek` eist het veld `p_mean` en een eenmethode-rij heeft dat "
    "niet. Onveranderd en geen actiepunt.", bewaar_oud=False)
zet("margelogboeken_zonder_fotmob", "LETTERLIJK_IDENTIEK_aan_27_dec_reeks_staat_nog_steeds_stil",
    "28 dec (run A): `margins.py stats` geeft exact dezelfde getallen als op 26 en 27 dec "
    "(n=679 duels met een duidelijke favoriet, favoriet wint met 3 of meer +0,8 pp, met 4 of meer "
    "+1,9 pp). De reeks kan niet groeien zolang Fotmob 403 geeft: 621 van de 3223 duels met een "
    "lambdapaar hebben geen weggeschreven eindstand en daarvoor worden per duel drie daglijsten "
    "geprobeerd. Het commando deed er daardoor 27 minuten over en is in de achtergrond gedraaid. "
    "`margins.py selftest` geeft 6 controles ok, dus de persistentietak zelf is in orde.",
    bewaar_oud=False)
zet("kalibratie_arm_schoten_xg", "IETS_MINDER_SCHEEF_plus_2_49_min_5_11",
    "28 dec (run A): de meetstandarm staat op +2,49 pp op longshots en -5,11 pp op favorieten "
    "over 11.202 uitkomsten, tegen +2,58 / -5,27 op 27 dec. Nog steeds de op een na scheefste arm "
    "van de zes, na Understat (+3,11 / -6,02).", bewaar_oud=False)
zet("stage_min_2_shallow_clone", "VALS_ALARM_OPNIEUW_112_van_112_takken_na_unshallow",
    "28 dec (run A): de container kreeg de repo opnieuw als ondiepe kloon (52 commits lokaal). "
    "Vóór `--unshallow` telden 112 van de 112 takken tussen 27 en 869 'eigen' commits en gaf "
    "`git merge-base` niets terug; na `--unshallow` (924 commits) is dat nul van 112. Precies het "
    "valse alarm waarvoor par. 3 Stage -2 waarschuwt.", bewaar_oud=False)
zet("scheduler", "RUN_A_GEDRAAID_op_28_dec",
    "28 dec: Run A is om 03:10 CET door de geplande taak zelf aangezet en heeft gedraaid.",
    bewaar_oud=False)
zet("engelse_rondes_buiten_het_inzetvenster", "GEEN_GAT_drie_PL_en_twaalf_Championship_op_29_dec",
    "28 dec (run A): de Premier League (3 duels) en de Championship (12) staan op de daglijsten "
    "van 29 dec met aftrap tussen 19:00 en 21:15 NL, dus buiten [08:00 NL 28 dec, 08:00 NL "
    "29 dec). Ze horen bij de run van 29 december. Expliciet in de dekkingstabel gezet in plaats "
    "van als kale 'GEEN WEDSTRIJD', zodat een lijst van drie duels niet als dekkingsgat leest.")

json.dump(d, open(P, "w"), indent=1, ensure_ascii=False)
print(f"source-health.json bijgewerkt — {len(d['sources'])} bronnen")
