"""Stage 6 — `data/source-health.json` bijwerken met wat deze run gemeten heeft (par. 6b-3)."""
import json
from datetime import date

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
    "26 dec: onveranderd HTTP 403 (Cloudflare-botcontrole). Geen xG, geen context (poort 7 niet "
    "meetbaar), geen marktvorm en geen voorbeschouwingsblok (par. 6b-5i).")

zet("the_odds_api", "ok_maar_twaalf_credits_verspild_door_eigen_fout",
    "26 dec (Run A): 6232 -> 6208. 8 bulk-aanroepen (h2h+spreads+totals, regio eu) a 3 credits. "
    "Daarvan zijn er VIER overbodig: de eerste vier zijn uitgevoerd en betaald, maar hun antwoord "
    "is weggegooid doordat de run `OddsResponse.events` las in plaats van `.data`, waarna dezelfde "
    "vier competities opnieuw zijn opgehaald. 12 van de 24 credits verspild. Geen gevolg voor de "
    "meting (niets dubbel geteld), wel een les: een mislukt GEPARSTE respons is bij The Odds API "
    "al wel afgerekend.")

zet("espn", "ok_boxing_day_zeventig_duels",
    "26 dec: daglijst 26 en 27 dec over 22 Run A-codes. 70 duels op 26 dec over tien codes, "
    "waarvan 29 in de Run A-runlijst (PL 7, Championship 12, BEL 5, SCO 5). GEEN "
    "Ekstraklasa-code: pol.1, pol.ekstraklasa, poland.1 en pol.epl geven alle vier HTTP 400, en "
    "`espn.py` verbiedt codes raden. Dat is geen uitslagbron voor Polen en wordt via BetExplorer "
    "opgevangen.",
    role="uitslagen + fixtures, PRIMAIRE bron zolang Fotmob 403 geeft")

zet("betexplorer", "ok_maar_curl_geeft_404_op_alles_user_agent_blokkade",
    "26 dec: vier fixturepagina's opgehaald via `betexplorer.HEADERS` — Premier League 24 rijen, "
    "Championship 36, Scottish Premiership 12, Jupiler Pro League 9. Bevestigde 26 van de 29 duels "
    "op naam. LET OP, eigen meetfout onderweg: een kale `curl` geeft op ELKE BetExplorer-URL HTTP "
    "404, ook op de homepage. Dat is een User-Agent-blokkade en GEEN verhuisde slug; een eerste "
    "lezing als 'slug verplaatst' is teruggedraaid nadat dezelfde URL via de repo-fetcher gewoon "
    "antwoordde. Meet de bron dus altijd met de repo-fetcher, nooit met curl.")

zet("ekstraklasa_winterstop", "winterstop_hervat_29_30_januari_2027",
    "26 dec: nul fixturerijen bij BetExplorer; de PAGINA noemt 29.01.2027 en 30.01.2027 als "
    "eerstvolgende speeldata. Positieve controle met dezelfde fetcher op dezelfde host: Premier "
    "League 24 rijen, Championship 36. De bron antwoordt dus en telt werkelijk nul.",
    role="runlijst — hervattingsdatum in plaats van een lege lijst (par. 3 Stage 1)")

zet("meetstand", "ruimste_dag_sinds_12_dec_vijf_meetrijen",
    "26 dec (run A, dag 20): 29 duels in het inzetvenster, 29 doorgerekend op schoten-xG en 29 ook "
    "op splits, 372 selecties in de koersband, 12 boven de lat van 12,0 pp in VIJF duels. Regel 4 "
    "houdt vijf meetrijen over; de drie hoogste zijn gemarkeerd. De reeks staat nog op 28 "
    "gemarkeerde rijen met een slotkoers (CLV -2,0%); met de drie van vandaag komt hij morgen op "
    "31 en daarmee boven de ~30 waarbij par. 3 Meetstand punt 8 de vraag laat voorleggen.")

zet("meetstand_lat_valt_samen_met_onenigheid_pinnacle", "VIJF_VAN_VIJF_op_een_dag_met_negenentwintig_duels",
    "26 dec (Run A): de vijf duels die de lat van 12,0 pp halen (Ipswich-Brentford, "
    "Wolves-Swansea, Hull-Liverpool, Club Brugge-Charleroi, Celtic-Motherwell) zijn EXACT de vijf "
    "duels met de grootste afwijking tussen de eigen schoten-xG-kans en de de-vigde "
    "Pinnacle-prijs. Gemiddelde maximale afwijking over alle 29 duels 6,80 pp, over deze vijf "
    "15,53 pp (hoogste: Ipswich 21,13 pp). Richting steeds hetzelfde: de eigen methode geeft de "
    "underdog meer kans. De lat werkt daarmee als onenigheidsfilter en niet als waardefilter, en "
    "dat is een kandidaat-verklaring voor de CLV van -2,0% over 28 rijen. REM: een rundag en vijf "
    "duels; par. 6d eist ~30. Niets verzet.",
    role="meting onder par. 3 Meetstand punt 8 + Stage 5 stap 2")

zet("meetstand_poort_8_naast_de_lat", "VIJFDE_DAG_alle_twaalf_op_de_zwakkere_kant",
    "26 dec (Run A): alle 12 selecties boven de lat staan op een handicap of double chance op de "
    "underdog; poort 8 zou alle vijf de meetrijen tegenhouden. De meetstand past hem met opzet "
    "niet toe (backtest van 6 dec selecteerde zonder die rem).",
    role="meting par. 1e naast de meetstand")

zet("poort_5_tweede_methode", "DRIE_VAN_VIJF_TEGENGESPROKEN_door_de_splitsmethode",
    "26 dec (Run A): van de vijf meetrijen spreekt de splitsmethode er drie tegen (Ipswich "
    "-14,68 pp, Celtic -10,83 pp, Wolves -6,52 pp) en bevestigt ze er twee, bij Hull-Liverpool "
    "veel ruimer (+30,39 tegen +13,35 pp). Onder het gewone regime had poort 5 er drie van de vijf "
    "geblokkeerd op 'data conflicterend'.")

zet("prijsjacht", "TWEE_SIGNALEN_na_vier_nulronden_op_rij",
    "26 dec (run A, dag 11): 29 duels met prijzen, Pinnacle op 29, Unibet NL op 29 (altijd h2h en "
    "totals), vertaler niet nodig. TWEE signalen boven +2,0%: Everton-Sunderland, 2 @4.80, "
    "+5,29%; Newcastle-Man City, 1 @4.00, +5,25%. Beide een 1X2 op de underdog en beide een bet; "
    "BETS_PER_RUN (3) bindt niet, dus nul prijsjacht-schaduwrijen. Verdeling beste EV per duel: 2 "
    "boven +2%, 2 tussen 0 en +2% (Aston Villa-Leeds +1,87%, Spurs-Bournemouth +0,03%), 25 onder "
    "nul tot -7,4%. Stand van de echte bets onveranderd: 11 afgewikkeld, +2,30 eenheden "
    "(+EUR 11,50), CLV +7,9% over 11 van de 30 die regel 18 vraagt.",
    role="meetstand, tweede spoor (par. 3) + echte bets sinds 17 dec")

zet("teamnames_oh_leuven", "ALIAS_TOEGEVOEGD_oh_leuven_naar_oud_heverlee_leuven",
    "26 dec (Run A): `meetstand.resolve` vond 'OH Leuven' (ESPN) niet terug in 'Oud-Heverlee "
    "Leuven' (football-data.co.uk). Na _DROP blijft {oh, leuven} over tegen {oud, heverlee, "
    "leuven}; difflib 0,710 tegen de grens 0,75, en `is_abbreviation` slaat niet aan omdat 'oh' de "
    "INITIALENVORM van een koppeltekennaam is en geen voorvoegsel van 'oud'. Kostte 1 van de 29 "
    "duels. Derde geval sinds 19 dec (hamburger sv, sporting gijon). LET OP de vorm van de "
    "aliaswaarde: norm() maakt van een koppelteken een spatie, dus de tabelkant moet 'oud "
    "heverlee leuven' zijn; met koppelteken deed de alias niets en bleef de melding identiek.",
    role="naamkoppeling daglijst -> football-data-stand")

zet("find_event_koppeling_espn_vs_odds_api", "ZES_VAN_NEGENENTWINTIG_stil_weggevallen_en_gerepareerd",
    "26 dec (Run A): ESPN en The Odds API schrijven zes clubs anders (Royal Charleroi SC/Charleroi, "
    "OH Leuven/Leuven, KVC Westerlo/Westerlo, Waasland-Beveren/SK Beveren, Union "
    "St.-Gilloise/Union Saint-Gilloise, Falkirk/Falkirk F.C.). Met alleen de naam- en "
    "afkortingstrap gaf `find_event` voor die zes GEEN EVENT: 23 van 29 doorgerekend, zonder "
    "foutmelding — de stille truncatie van par. 3 Stage 4. Derde trap toegevoegd: koppelen op het "
    "AFTRAPMOMENT plus naamgelijkenis >= 0,60, met de eis dat er precies EEN kandidaat overblijft "
    "(die eis voorkomt de fout van 20 dec, waar koppelen op een enkele ploegnaam het verkeerde "
    "event pakte). Valkuil: ESPN schrijft de aftrap zonder seconden en The Odds API met, dus een "
    "tekstvergelijking gaf nul kandidaten en liet de nieuwe trap stil niets doen. Daarna 29 van 29.",
    role="koppeling daglijst -> prijzen (par. 3 Stage 4)")

zet("report_html_document", "DOCTYPE_EN_BESCHRIJVING_TOEGEVOEGD",
    "26 dec (Run A): `report.py` schreef een pagina die met <title> begon, zonder <!DOCTYPE html>, "
    "zonder <head>/<body> en zonder `claude:search`-beschrijving. De Artifact-server eist een "
    "document dat als HTML leest; de pagina's van de afgelopen maanden zijn geaccepteerd maar "
    "bleven in de galerij en in een linkvoorbeeld naamloos. Aangevuld met DOCTYPE, <html lang=nl>, "
    "head/body, charset, viewport en een beschrijving die alleen noemt wat de pagina zelf toont. "
    "Rendercontrole met Chromium: scrollHeight 12.559 px, 24.244 tekens, 52 blokken, 0 fouten.",
    role="rapportage par. 6c")

zet("scheduler", "RUN_A_EN_B_NIET_GEDRAAID_op_25_dec",
    "26 dec: `data/run-state/` springt van 24 dec (run-a en run-b) naar vandaag. Eerste Kerstdag "
    "is dus door geen van beide runs aangeraakt — het VIERDE A/B-gat sinds 10 dec. Het kost "
    "vermoedelijk niets: de ESPN-daglijst gaf op 25 dec nul duels over de hele codelijst. De "
    "geplande taak van vandaag is om 02:06 UTC wel vanzelf afgegaan.")

zet("stage_min_2_branchaudit", "111_TAKKEN_NUL_TE_MERGEN_en_de_graaf_heeft_GEEN_merge_base",
    "26 dec (Run A): `branchaudit.py --ref HEAD` geeft 0 ontbrekende records op picks.jsonl, "
    "context-log.jsonl en coverage.json, en 4 op shadow.jsonl die met opzet weg zijn (dubbeltelling "
    "van 3 okt, verwijderd 7 nov; nagemeten: de tak-versie is veld-voor-veld gelijk aan de "
    "-p8-0-versie op `settled_at` na, dus NIET aangevuld). De 163 ontbrekende bladpaden in "
    "source-health.json zijn velden die elke run overschrijft. NIEUW en sterker dan de gewone "
    "ondiepe-kloonwaarschuwing: `git merge-base HEAD <tak>` geeft voor ALLE 110 takken NIETS "
    "terug — de geschiedenis van main (52 commits, oudste 13 dec) staat volledig los van die van "
    "de takken (nieuwste kop 8 dec). Daardoor telt elke commit van elke tak als 'nog niet hier', "
    "met 27 tot 845 per tak. Alleen een vergelijking per record is hier een uitspraak.",
    role="controle Stage -2")

h["last_run_run_a"] = {
    "datum": DAY, "run": "A", "bets": 2, "duels_in_venster": 29, "doorgerekend": 29,
    "meetrijen": 5, "gemarkeerd": 3, "prijsjachtsignalen": 2,
    "credits": {"uitgegeven": 24, "verspild": 12, "over": 6208},
    "bronnen_eens": "ESPN 29, The Odds API /events 29, BetExplorer 26 van 29 op naam",
    "afgewikkeld": "niets — 23, 24 en 25 dec gaven geen duels in de Run A-runlijst",
    "bevinding": "De vijf duels boven de meetlat zijn exact de vijf met de grootste afwijking van "
                 "de de-vigde Pinnacle-prijs (5 van 5; 15,53 pp tegen 6,80 pp gemiddeld). De lat "
                 "werkt als onenigheidsfilter, niet als waardefilter. Daarnaast vielen zes van de "
                 "29 duels eerst stil weg op een schrijfwijze tussen ESPN en The Odds API "
                 "(23 doorgerekend zonder foutmelding); gerepareerd met een koppeling op het "
                 "aftrapmoment, daarna 29 van 29. Eigen fout: 12 van 24 credits verspild aan een "
                 "verkeerde veldnaam.",
}

json.dump(h, open(p, "w"), indent=1, ensure_ascii=False)
print("source-health.json bijgewerkt;", len(src), "bronnen")
