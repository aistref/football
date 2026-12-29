"""Stage 3 slot — data/source-health.json bijwerken met wat Run B van 29 dec gemeten heeft (par. 6b-3)."""
import json, sys
sys.path.insert(0, "/home/user/football")

P = "data/source-health.json"
d = json.load(open(P))
NU = "2026-12-29T03:11:00+00:00"
d["last_run"] = NU


def zet(naam, status, detail, *, rol=None, bewaar_oud=True):
    s = d["sources"].setdefault(naam, {})
    oud = s.get("detail")
    if bewaar_oud and isinstance(oud, str) and oud and oud != detail:
        detail = f"{oud} || {detail}"
    s["status"] = status
    s["last_checked"] = "2026-12-29"
    s["detail"] = detail
    if rol:
        s["role"] = rol


zet("fotmob", "http_403_achtentwintigste_dag",
    "29 dec (run B): opnieuw 403, nu gemeten met idcheck.py — alle 33 fotmob_id's uit "
    "coverage.json geven HTTP 403 op /api/data/leagues, voor beide seizoensnotaties. Dat is één "
    "bron die dicht staat en niet 33 kapotte id's: geen enkele competitie is stil uit de "
    "runlijst verdwenen. Afsluitcode 0, dus geen blokkade volgens run-b.md. Achtentwintigste dag "
    "op rij.", bewaar_oud=False)
zet("the_odds_api", "ok",
    "29 dec (run B): OK. 5991 over bij de sleutelcontrole, 5985 na de run. 28 actieve "
    "voetbalcompetities, 26 van de 36 sportkeys van de repo actief. Twee bulk-aanroepen à 3 "
    "credits (English League One, English League Two) = 6 deze run; Stage 0 kostte niets, want er "
    "was geen pick en geen schaduwrij met een voorbije aftrap.", bewaar_oud=False)
zet("espn", "ok_vierentwintig_duels_run_b",
    "29 dec (run B): daglijst 29 én 30 dec over 17 codes; 24 duels in het inzetvenster, alle 24 "
    "in de twee Engelse divisies (League One 12, League Two 12) en alle 24 om 20:45 of 21:00 NL. "
    "Dertien van de zeventien competities gaven nul duels op beide daglijsten (winterstop). Twee "
    "codes bestaan niet bij ESPN: cro.1 en hun.1 geven HTTP 400 — conform espn.py wordt daar geen "
    "code voor geraden, dus voor Kroatië en Hongarije is er geen ESPN-meting.", bewaar_oud=False)
zet("betexplorer", "ok_twee_fixturepaginas_plus_twee_winterstoppaginas",
    "29 dec (run B): de fixturepagina's van England League One en League Two gaven elk 24 rijen "
    "en bevestigden samen alle 24 duels op naam — geen enkele naam viel uit. Daarnaast zijn de "
    "pagina's van Kroatië (croatia/hnl) en Hongarije (hungary/nb-i) nagetrokken omdat ESPN die "
    "twee niet kent: beide gaven NUL fixturerijen, hetzelfde beeld als de Ekstraklasa — "
    "winterstop.", bewaar_oud=False)
zet("footballdata_couk", "ok_E2_E3_met_schoten",
    "29 dec (run B): schoten voor E2 (English League One) en E3 (English League Two) — de twee "
    "competities met duels vandaag. Alle 24 duels kregen zowel een schoten-xG-kans als een "
    "splitskans; geen enkele ploegnaam viel uit, dus er was deze run geen alias nodig.",
    bewaar_oud=False)
zet("understat", "niet_gemeten_geen_van_de_vijf_comps_speelt",
    "29 dec (run B): niet opnieuw gemeten en dat is geen overslaan. Understat dekt vijf "
    "competities (EPL, La Liga, Bundesliga, Serie A, Ligue 1) en geen daarvan staat op de Run "
    "B-runlijst, dus de bron had vandaag hoe dan ook niets kunnen bijdragen. Run A heeft hem "
    "vanochtend wél gemeten en vond hem onveranderd stuk.", bewaar_oud=False)
zet("pinnacle_via_odds_api", "ok_vierentwintig_van_vierentwintig",
    "29 dec (run B): 1X2 op 24 van 24 duels, marge 4,09-5,43%. Dat is duidelijk breder dan de "
    "2,93-4,15% die Run A vanochtend in de Championship, de Premier League en de Primeira Liga "
    "mat — een verschil van ongeveer anderhalve procentpunt op dezelfde bookmaker, op dezelfde "
    "dag, in de twee divisies onder de Championship.", bewaar_oud=False)

zet("meetstand", "EEN_MEETRIJ_op_vierentwintig_duels",
    "29 dec (run B, dag 23): 24 duels in het inzetvenster, alle 24 doorgerekend op schoten-xG en "
    "alle 24 ook op splits. 309 selecties in de koersband en 3 daarvan halen de lat van 12,0 pp — "
    "alle drie in hetzelfde duel, Stockport County - Huddersfield Town. Dat is één meetrij: AH "
    "Huddersfield Town +0.25 @2.02 (Pinnacle) op +12,33 pp, de hoogste selection_score van de "
    "drie. Gemarkeerd voor een slotkoers; MAX_METEN_PER_RUN (3) bindt niet. De splitsmethode "
    "steunt deze rij met +12,67 pp. De reeks komt daarmee op 74 meetrijen, 53 gemarkeerd waarvan "
    "49 met een slotkoers.", bewaar_oud=False)
zet("meetrijen_tegen_pinnacle", "OOK_IN_RUN_B_de_grootste_afwijking_en_de_mindere_kant",
    "29 dec (run B): het enige duel met een meetrij, Stockport County - Huddersfield Town, is ook "
    "het duel met de grootste afwijking tussen de eigen schoten-xG-kans en de de-vigde "
    "Pinnacle-prijs: +14,52 pp tegen 5,42 pp gemiddeld over alle 24 duels. En net als bij de vier "
    "rijen van Run A staat de rij op de kant die Pinnacle de mindere noemt: Pinnacle geeft "
    "Huddersfield 28,2%, het model 42,7%. Samen met Run A is dat vijf van vijf op één dag. Dat is "
    "één waarneming en geen reeks: de meetstand selecteert op de afstand tot de BESTE prijs en de "
    "de-vigde Pinnacle-prijs ligt daar dicht bij, dus de twee rangordes hangen van nature samen. "
    "Geen parameter verzet.")
zet("prijsjacht", "NUL_SIGNALEN_hoogste_EV_0_07_pp_onder_de_lat",
    "29 dec (run B, dag 14): nul signalen op 24 duels, dus nul bets. Pinnacle noteert alle 24 en "
    "Unibet NL ook, met zowel h2h als totals op alle 24; de vertaler was nergens nodig. De "
    "hoogste EV van de dag is +1,93% (1X2 Rochdale wint @3,65 bij Rochdale - Salford City) en "
    "komt daarmee 0,07 procentpunt tekort voor de lat van 2,0%. De laagste is -6,56%. Eén van de "
    "24 boven 0%, nul boven de lat. BETS_PER_RUN (3) bindt niet.", bewaar_oud=False)
zet("prijsjacht_stand", "ONVERANDERD_zestien_afgewikkeld_plus_5_40_eenheden",
    "29 dec (run B): geen nieuwe prijsjachtpicks en geen af te wikkelen picks — picks.jsonl staat "
    "onveranderd op 647 met nul open. Lopende stand onveranderd op +5,40 eenheden = EUR 27,00 "
    "over 16 afgewikkelde picks, CLV tegen Pinnacle +4,38% (t=+1,81). Regel 18 vraagt 30 "
    "afgewikkelde picks met slotkoers; het zijn er 16. De verliesgrens van -50 eenheden is niet "
    "in zicht.", bewaar_oud=False)
zet("espn_geen_code_kroatie_hongarije", "GEMETEN_cro_1_en_hun_1_geven_HTTP_400",
    "29 dec (run B): de ESPN site-API kent geen code voor de Croatian HNL (cro.1) en de Hungarian "
    "NB I (hun.1) — beide HTTP 400, en beide staan daarom niet in espn.COMPETITIES. Voor die twee "
    "competities van de Run B-runlijst is de daglijst dus een meting met ÉÉN bron (BetExplorer) "
    "in plaats van drie. Vandaag maakt dat niets uit, want beide liggen stil, maar het is het "
    "soort stille gat waar run-b.md voor waarschuwt: een ontbrekende code geeft geen foutmelding "
    "in de dekkingstabel maar een gewone 'GEEN WEDSTRIJD'. Expliciet genoteerd in de run-state.",
    bewaar_oud=False)
zet("scheduler", "RUN_B_GEDRAAID_op_29_dec",
    "29 dec: Run B is om 03:07 UTC door de geplande taak aangezet en begon om ongeveer 03:11 UTC "
    "te draaien. Run A draaide dezelfde ochtend om 02:21 UTC.", bewaar_oud=False)

json.dump(d, open(P, "w"), indent=1, ensure_ascii=False)
print(f"source-health.json bijgewerkt — {len(d['sources'])} bronnen")
