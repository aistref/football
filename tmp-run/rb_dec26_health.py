"""Stage 6 — `data/source-health.json` bijwerken met wat deze run gemeten heeft (par. 6b-3)."""
import json

DAY = "2026-12-26"
p = "data/source-health.json"
h = json.load(open(p))
src = h.setdefault("sources", {})


def zet(key, status, detail, role=None, bewaar=True):
    """Nieuwe stand erin, oude stand als eerste element van `_eerder` (vereniging, par. 3 Stage -2)."""
    oud = src.get(key)
    nieuw = {"status": status, "last_checked": DAY, "detail": detail}
    if role:
        nieuw["role"] = role
    if bewaar and isinstance(oud, dict):
        eerder = list(oud.get("_eerder") or [])
        kopie = {k: v for k, v in oud.items() if k != "_eerder"}
        if kopie:
            eerder.insert(0, kopie)
        nieuw["_eerder"] = eerder[:6]
    src[key] = nieuw


zet("fotmob", "http_403_vijfentwintigste_dag",
    "26 dec (Run B): onveranderd HTTP 403 op de daglijst en op alle 33 competitie-id's van "
    "`idcheck.py`. Geen xG, geen context (poort 7 niet meetbaar), geen marktvorm en geen "
    "voorbeschouwingsblok (par. 6b-5i).")

zet("the_odds_api", "ok_negen_credits",
    "26 dec (Run B): 6208 -> 6199. Drie bulk-aanroepen (h2h+spreads+totals, regio eu) a 3 credits "
    "voor de drie competities met duels: soccer_england_league1 (33 events), "
    "soccer_england_league2 (24) en soccer_italy_serie_b (10). Alle 25 duels van het inzetvenster "
    "gekoppeld, nul GEEN EVENT. Daarnaast 12 gratis /events-verzoeken voor de tweede daglijst. "
    "Greek Super League, Eliteserien, Allsvenskan, MLS en Serie A (BRA) staan op active maar geven "
    "0 komende events: winterstop of seizoenseinde, geen storing.")

zet("espn", "ok_boxing_day_vijfentwintig_duels_run_b",
    "26 dec (Run B): daglijst 26 en 27 dec over 17 Run B-codes. 25 duels in het inzetvenster "
    "(eng.3 12, eng.4 12, ita.2 1), twaalf codes met een geldige lege lijst. cro.1 en hun.1 geven "
    "HTTP 400 — cro.1 onveranderd sinds 22 dec, hun.1 bestaat niet bij ESPN; geen code geraden "
    "(`espn.py`, rem 1). Voor die twee is BetExplorer de enige bron en beide liggen in winterstop.",
    role="uitslagen + fixtures, PRIMAIRE bron zolang Fotmob 403 geeft")

zet("betexplorer", "ok_alle_zeventien_pagina_s",
    "26 dec (Run B): alle 17 fixturepagina's opgehaald via `betexplorer.HEADERS`, samen 136 rijen, "
    "waarvan 25 met `is_today` — exact dezelfde 25 duels als ESPN en The Odds API /events. Acht "
    "stille competities kregen de competitiepagina eronder gelezen en alle acht gaven een "
    "hervattingsdatum. Let op: de Tsjechische fixturetabel gaf vandaag 0 rijen waar hij er op "
    "24 dec 8 gaf; de pagina eronder noemt onveranderd 30.01.2027, dus dat is een lege "
    "fixturetabel en geen verloren competitie.")

zet("hervattingsdatums_run_b", "ACHT_STILLE_COMPETITIES_ALLE_ACHT_MET_EEN_DATUM",
    "26 dec (Run B): CZE 30.01.2027, NOR 13.03.2027, SWE 04.04.2027, CRO 19.01.2027, "
    "HUN 30.01.2027, ROU 15.01.2027, USA 20.02.2027, BRA 27.01.2027 — alle acht ongewijzigd ten "
    "opzichte van 24 dec, dus de bron antwoordt consistent. De zes overige stille competities "
    "hebben nog wel fixturerijen: GRE 09.01.2027, ESP 02.01.2027, GER 15.01.2027, SUI 16.01.2027, "
    "AUT 22.01.2027, NED 08.01.2027.",
    role="runlijst — hervattingsdatum in plaats van een lege lijst (par. 3 Stage 1)")

zet("meetstand", "drie_meetrijen_alle_drie_gemarkeerd",
    "26 dec (Run B, dag 20): 25 duels in het inzetvenster, 25 doorgerekend op schoten-xG en 25 ook "
    "op splits (alle drie de spelende competities zijn mmz4281-divisies: E2, E3, I2). 319 "
    "selecties in de koersband, 5 boven de lat van 12,0 pp in DRIE duels. Regel 4 houdt drie "
    "meetrijen over en MAX_METEN_PER_RUN (3) bindt dus net niet: alle drie krijgen morgen een "
    "slotkoers. Met de drie van Run A komt de reeks morgen op 34 gemarkeerde rijen met een "
    "slotkoers, boven de ~30 waarbij par. 3 Meetstand punt 8 de vraag laat voorleggen.")

zet("meetstand_lat_valt_samen_met_onenigheid_pinnacle",
    "BEVESTIGD_op_een_TWEEDE_runlijst_en_nu_in_TWEE_RICHTINGEN",
    "26 dec (Run B): de drie duels boven de lat (Oldham-York, Leicester-AFC Wimbledon, "
    "Shrewsbury-Swindon) staan op plek 1, 2 en 4 van de 25 in de afwijking tussen de eigen "
    "schoten-xG-kans en de de-vigde Pinnacle-prijs: gemiddeld 13,31 pp tegen 6,33 pp voor de "
    "overige 22. Dat is dezelfde waarneming die Run A vanochtend op 29 duels deed (5 van 5; "
    "15,53 tegen 6,80 pp), nu onafhankelijk herhaald op een andere runlijst en in een andere "
    "divisie. NIEUW EN BELANGRIJK: de richting is niet vast. Bij Leicester en Oldham geeft de "
    "eigen methode de underdog meer kans, bij Shrewsbury juist de FAVORIET (0,608 tegen 0,480 "
    "de-vigd). De lat selecteert dus op onenigheid en niet op een vaste kant. REM: twee rundagen "
    "en acht duels; par. 6d eist ~30. Niets verzet.",
    role="meting onder par. 3 Meetstand punt 8 + Stage 5 stap 2")

zet("meetstand_poort_8_naast_de_lat", "REEKS_GEBROKEN_twee_van_drie_in_plaats_van_alles",
    "26 dec (Run B): 2 van de 3 meetrijen zouden door poort 8 zijn tegengehouden — AFC Wimbledon "
    "op 9,7% en Oldham Athletic op 34,1% de-vigde marktkans, beide onder UNDERDOG_FLOOR = 0,35. "
    "Shrewsbury Town staat op de FAVORIETENKANT (48,0% om 25,8%) en poort 8 gaat daar open. Dat "
    "breekt de reeks van vijf dagen waarin elke meetrij op de zwakkere kant stond (laatste "
    "uitzondering 19 dec). De meetstand past de poort met opzet niet toe (de backtest van 6 dec "
    "selecteerde zonder die rem); dit is alleen genoteerd.",
    role="meting par. 1e naast de meetstand")

zet("poort_5_tweede_methode", "DRIE_VAN_DRIE_BEVESTIGD_door_de_splitsmethode",
    "26 dec (Run B): de splitsmethode bevestigt alle drie de meetrijen in richting — Oldham "
    "+23,03 pp, Shrewsbury +9,37 pp, AFC Wimbledon +1,99 pp. Onder het gewone regime zou poort 5 "
    "bij alle drie zijn opengegaan. Dat is het spiegelbeeld van Run A van dezelfde ochtend, waar "
    "de splitsmethode drie van de vijf tegensprak. Let op de spreiding: bij Oldham is de "
    "splitsmethode bijna twee keer zo ruim als de schotenmethode, bij AFC Wimbledon zeven keer zo "
    "krap. 'Zelfde richting' is hier dus iets anders dan 'zelfde oordeel'.")

zet("prijsjacht", "NUL_SIGNALEN_op_de_lagere_engelse_divisies",
    "26 dec (Run B, dag 11): 25 duels met prijzen, Pinnacle op 25, Unibet NL op 25 (altijd h2h en "
    "totals), dus nergens een gat in de vergelijking. NUL signalen boven +2,0%. Verdeling beste EV "
    "per duel: 0 boven +2%, 2 tussen 0 en +2% (Stevenage-Reading 1 @3.55 op +1,49%; "
    "Avellino-Juve Stabia 1 @1.92 op +1,19%), 23 onder nul tot -5,46%. De eerlijke prijs kwam bij "
    "18 van de 25 duels rechtstreeks van Pinnacle en bij 7 van de vertaler. CONTRAST met Run A van "
    "dezelfde ochtend, die op de Premier League en de Championship twee signalen boven +5% vond: "
    "Unibet NL staat op League One en League Two structureel ONDER de margevrije Pinnacle-prijs. "
    "Eén dag, geen conclusie — genoteerd zodat het opvalt als het patroon blijft.",
    role="meetstand, tweede spoor (par. 3) + echte bets sinds 17 dec")

zet("meetstand_naamkoppeling_run_b", "GEEN_ENKEL_DUEL_VERLOREN_op_een_schrijfwijze",
    "26 dec (Run B): 25 van de 25 duels gekoppeld van ESPN naar de football-data-stand EN van ESPN "
    "naar The Odds API, zonder een nieuwe alias. Dat is vermeldenswaard naast Run A van dezelfde "
    "ochtend, die zes koppelingen op het aftrapmoment nodig had en één nieuwe alias. De Engelse "
    "divisies schrijven hun clubnamen bij alle drie de bronnen vrijwel gelijk; de afkortingsstap "
    "van `meetstand.resolve` ving de rest (Burton Albion/Burton, Peterborough United/Peterboro, "
    "Bristol Rovers/Bristol Rvs).",
    role="naamkoppeling daglijst -> football-data-stand en -> prijzen")

h["last_run"] = DAY + "T03:08:00+00:00"
h["last_run_run_b"] = {
    "datum": DAY, "run": "B", "bets": 0, "duels_in_het_venster": 25, "doorgerekend": 25,
    "meetrijen": 3, "gemarkeerd": 3, "prijsjachtsignalen": 0,
    "credits": {"uitgegeven": 9, "verspild": 0, "over": 6199},
    "bronnen_eens": "ESPN 25, The Odds API /events 25, BetExplorer 25 is_today-rijen",
    "afgewikkeld": "niets — de enige openstaande rijen zijn de twee picks en vijf meetrijen die "
                   "Run A vanochtend schreef, en die trappen vanmiddag pas af",
    "bevinding": "De bevinding van Run A van vanochtend is onafhankelijk herhaald op een andere "
                 "runlijst: de drie duels boven de meetlat staan op plek 1, 2 en 4 van de 25 in "
                 "afwijking van de de-vigde Pinnacle-prijs (13,31 pp tegen 6,33 pp). Nieuw is dat "
                 "de richting NIET vast is — Shrewsbury-Swindon staat op de favorietenkant, waar "
                 "Run A vijf dagen lang alleen de zwakkere kant zag, en poort 8 zou daar dus "
                 "opengaan. De splitsmethode bevestigt alle drie de rijen in richting, tegen drie "
                 "van vijf tegengesproken bij Run A. Prijsjacht gaf nul signalen: Unibet NL staat "
                 "op League One en League Two structureel onder de margevrije Pinnacle-prijs, "
                 "hoogste +1,49%.",
}

json.dump(h, open(p, "w"), indent=1, ensure_ascii=False)
print("source-health.json bijgewerkt;", len(src), "bronnen")
