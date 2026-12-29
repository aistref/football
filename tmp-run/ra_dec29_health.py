"""Stage 3 slot — data/source-health.json bijwerken met wat deze run gemeten heeft (par. 6b-3)."""
import json

P = "data/source-health.json"
d = json.load(open(P))
NU = "2026-12-29T02:21:00+00:00"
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
    "29 dec (run A): opnieuw 403 op de API (matches?date=20261229). Achtentwintigste dag op rij. "
    "Geen xG, geen context (poort 7 niet meetbaar), geen marktvorm en geen voorbeschouwingsblok.",
    bewaar_oud=False)
zet("the_odds_api", "ok",
    "29 dec (run A): OK. 6021 over bij de sleutelcontrole, 5991 na de run. 28 actieve "
    "voetbalcompetities, 26 van de 36 sportkeys van de repo actief (twee meer dan gisteren: de "
    "Belgian Pro League en de Serie B staan weer op actief). Drie bulk-aanroepen à 3 credits "
    "(Premier League, Championship, Primeira Liga) plus 21 voor één slotkoers = 30 deze run.",
    bewaar_oud=False)
zet("espn", "ok_zeventien_duels_run_a",
    "29 dec (run A): daglijst 29 én 30 dec over 22 codes; 17 duels in het inzetvenster — 12 in de "
    "Championship, 3 in de Premier League, 2 in de Primeira Liga — plus de drie uitslagen van "
    "28 dec. De Scottish Premiership gaf 6 duels, alle op 30 dec om 20:45 NL en dus buiten het "
    "venster. Ekstraklasa geeft onveranderd HTTP 400 op pol.1 (winterstop, niet opnieuw gemeten).",
    bewaar_oud=False)
zet("betexplorer", "ok_drie_fixturepaginas",
    "29 dec (run A): drie fixturepagina's — Premier League 20 rijen, Championship 24, Liga "
    "Portugal 7. Samen bevestigden ze 15 van de 17 duels op naam. De twee die niet koppelden "
    "(West Bromwich Albion - Preston North End, Tottenham Hotspur - Brighton & Hove Albion) staan "
    "wel op die pagina's maar onder een andere schrijfwijze; The Odds API bevestigde ze beide, "
    "dus er is geen duel zonder tweede bron.", bewaar_oud=False)
zet("footballdata_couk", "ok_E0_E1_P1_met_schoten",
    "29 dec (run A): schoten voor E0 (Premier League), E1 (Championship) en P1 (Primeira Liga) — "
    "de drie competities met duels vandaag. Alle 17 duels kregen zowel een schoten-xG-kans als "
    "een splitskans, nadat de alias Sporting CP -> Sp Lisbon was toegevoegd.", bewaar_oud=False)
zet("understat", "foutpagina_geen_json_en_vandaag_telde_het_wel",
    "29 dec (run A): opnieuw gemeten en opnieuw stuk — getLeagueData/EPL/2026 geeft 26.719 bytes "
    "zonder JSON, onveranderd sinds 9 dec. Anders dan gisteren kon deze bron vandaag wél iets "
    "bijdragen: de Premier League is een van de vijf competities die Understat dekt en er stonden "
    "drie duels op het programma. Het kost geen bet (de meetstand publiceert niets) maar het "
    "kost wel de enige tweede xG-bron die de routine nog heeft.", bewaar_oud=False)
zet("pinnacle_via_odds_api", "ok_zeventien_van_zeventien",
    "29 dec (run A): 1X2 op 17 van 17 duels, marge 2,93-4,15%.", bewaar_oud=False)

zet("meetstand", "VIER_MEETRIJEN_drukste_dag_sinds_20_dec",
    "29 dec (run A, dag 23): 17 duels in het inzetvenster, alle 17 doorgerekend op schoten-xG en "
    "alle 17 ook op splits. 225 selecties in de koersband en 12 daarvan halen de lat van 12,0 pp, "
    "verdeeld over vier duels: Watford +1 @1.89 (+20,07 pp), Sporting CP +1 @1.882 (+16,40), "
    "Everton +1.5 @1.56 (+14,23) en 1X2 Bristol City @3.303 (+14,91). Dat zijn vier meetrijen, de "
    "meeste sinds 20 december (negen). Drie ervan zijn gemarkeerd voor een slotkoers; de "
    "Bristol-rij niet, want MAX_METEN_PER_RUN is 3. De reeks komt daarmee op 52 gemarkeerde rijen "
    "waarvan 41 met een slotkoers.", bewaar_oud=False)
zet("meetrijen_tegen_pinnacle", "VIER_VAN_VIER_op_de_grootste_afwijking_en_op_de_mindere_kant",
    "29 dec (run A): de vier duels met een meetrij zijn exact de vier duels met de grootste "
    "afwijking tussen de eigen schoten-xG-kans en de de-vigde Pinnacle-prijs — Watford - Wolves "
    "+22,93 pp, Benfica - Sporting CP +18,66, Everton - Man City +16,73 en Bristol City - Stoke "
    "+14,25, tegen 8,19 pp gemiddeld over alle 17 duels. In alle vier staat de meetrij bovendien "
    "op de kant die Pinnacle de mindere noemt (Watford 17,6% tegen eigen 35,9%; Sporting 17,9% "
    "tegen 34,3%; Everton 18,5% tegen 30,7%; Bristol City 30,9% tegen 45,2%). Dat is dezelfde "
    "richting als de kalibratiearm van de meetstand, die te veel kans op longshots legt. Vier van "
    "vier op één dag; par. 6d vraagt ~30 gevallen. Geen parameter verzet.")
zet("prijsjacht", "NUL_SIGNALEN_bij_de_breedste_dekking_tot_nu_toe",
    "29 dec (run A, dag 14): nul signalen op 17 duels, dus nul bets. Pinnacle noteert alle 17 en "
    "Unibet NL ook, met zowel h2h als totals op alle 17 — de breedste dekking die dit spoor tot "
    "nu toe heeft gehad, en de vertaler was nergens nodig. De hoogste EV van de dag is +0,09% "
    "(1X2 Everton @5.40), de laagste -7,08%. Eén van de 17 boven 0%, nul boven de lat van 2,0%. "
    "BETS_PER_RUN (3) bindt niet.", bewaar_oud=False)
zet("prijsjacht_stand", "ONVERANDERD_zestien_afgewikkeld_plus_5_40_eenheden",
    "29 dec (run A): geen nieuwe prijsjachtpicks en geen af te wikkelen picks — picks.jsonl stond "
    "bij aanvang op nul open. Lopende stand onveranderd op +5,40 eenheden = EUR 27,00 over 16 "
    "afgewikkelde picks, CLV tegen Pinnacle +4,38% (t=+1,81). Regel 18 vraagt 30 afgewikkelde "
    "picks met slotkoers; het zijn er 16 en er kwamen er vandaag geen bij. De verliesgrens van "
    "-50 eenheden is niet in zicht.", bewaar_oud=False)
zet("teamnames_alias_sporting_cp", "TOEGEVOEGD_sporting_cp_naar_sp_lisbon",
    "29 dec (run A): Benfica - Sporting CP viel als enige van de 17 duels uit de meetstand met "
    "'ploeg niet gevonden (Sporting CP)'. football-data.co.uk schrijft 'Sp Lisbon'; na norm "
    "blijft {sporting, cp} over tegen {sp, lisbon}, geen gedeeld token, en difflib komt op 0,400 "
    "tegen de grens van 0,75 in meetstand.resolve. Alias in beide richtingen toegevoegd aan "
    "teamnames.ALIASES; daarna 17 van 17. Dezelfde stille faalvorm als Sp Gijon (13 dec), "
    "Hamburger SV (19 dec) en OH Leuven (26 dec).", bewaar_oud=False)
zet("meetstand_mark_top_retour", "GEREPAREERD_in_het_runscript_vierde_rij_viel_bijna_stil_weg",
    "29 dec (run A): `meetstand.mark_top` muteert de rijen en geeft alleen de gemarkeerde terug. "
    "Het runscript van 28 dec schreef `rows = mark_top(rows)` en kwam daarmee weg omdat er die "
    "dag één rij was. Vandaag waren het er vier en MAX_METEN_PER_RUN is 3, dus die vorm liet de "
    "Bristol-rij stil wegvallen uit data/shadow.jsonl. Het script van deze run gebruikt het "
    "retour alleen om te markeren en schrijft alle vier de rijen weg, zoals het script van 26 dec "
    "ook al deed. Geen eerdere run is hierdoor een rij kwijtgeraakt: de dagen met meer rijen dan "
    "de cap (12, 13, 19, 20 en 26 dec) gebruikten alle de vorm van 26 dec.", bewaar_oud=False)
zet("scheduler", "RUN_A_GEDRAAID_op_29_dec",
    "29 dec: Run A is om 02:07 UTC door de geplande taak aangezet en begon na een wachttijd van "
    "ongeveer twaalf minuten om 02:21 UTC te draaien.", bewaar_oud=False)
zet("schotse_ronde_buiten_het_inzetvenster", "GEEN_GAT_zes_duels_op_30_dec",
    "29 dec (run A): de Scottish Premiership staat met 6 duels op de daglijst van 30 dec, alle om "
    "20:45 NL, dus buiten [08:00 NL 29 dec, 08:00 NL 30 dec). Ze horen bij de run van 30 "
    "december. Expliciet in de dekkingstabel gezet in plaats van als kale 'GEEN WEDSTRIJD'.",
    bewaar_oud=False)

json.dump(d, open(P, "w"), indent=1, ensure_ascii=False)
print(f"source-health.json bijgewerkt — {len(d['sources'])} bronnen")
