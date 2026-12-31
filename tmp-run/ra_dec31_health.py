"""Stage 6 — data/source-health.json bijwerken met wat Run A van 31 dec 2026 heeft gemeten."""
import json, sys
sys.path.insert(0, "/home/user/football")

P = "data/source-health.json"
h = json.load(open(P))
S = h["sources"]
NU = "2026-12-31T03:07:00+01:00"
D = "2026-12-31"


def zet(key, status, detail, *, role=None, bewaar=True):
    """Werk één bron bij. Oude toestand gaat naar `_eerder` (par. _doc: voeg samen, herhaal niet)."""
    oud = S.get(key)
    nieuw = {"status": status, "last_checked": D, "detail": detail}
    if role:
        nieuw["role"] = role
    elif isinstance(oud, dict) and oud.get("role"):
        nieuw["role"] = oud["role"]
    if isinstance(oud, dict) and bewaar:
        eerder = list(oud.get("_eerder") or [])
        eerder.insert(0, {k: v for k, v in oud.items() if k != "_eerder"})
        nieuw["_eerder"] = eerder[:6]
    S[key] = nieuw


zet("the_odds_api", "ok",
    "31 dec (run A): 5892 -> 5794 over, 14.108 gebruikt deze maand. NUL credits aan prijzen: er "
    "stond geen enkel duel in het inzetvenster, dus er is geen bulk-aanroep gedaan. De 98 van "
    "vandaag gaan naar Stage 0 (32 voor de slotkoersen van drie prijsjachtpicks, 62 voor drie "
    "gemarkeerde meetrijen) en 4 naar de tweede uitslagbron. Lijst niet-actieve sportkeys "
    "identiek aan 30 dec. Op 1 januari gaat het maandtegoed terug naar 20.000.")

zet("espn", "ok_nul_met_positieve_controle",
    "31 dec (run A): daglijst 31 dec en 1 jan over 22 Run A-codes. NUL duels in het inzetvenster "
    "[08:00 NL 31 dec, 08:00 NL 1 jan) - oudejaarsdag. POSITIEVE CONTROLE op dezelfde dag en "
    "dezelfde route: eng.1 gaf 1 duel en eng.2 twaalf op de daglijst van 1 januari, samen de "
    "dertien duels die vlak buiten het venster vallen. De nul is dus gemeten en geen vacuum. "
    "pol.1 geeft onveranderd HTTP 400; geen code geraden (espn.py, rem 1).",
    role="fixtures+results")

zet("fotmob", "http_403_dertigste_dag_niet_opnieuw_gemeten",
    "31 dec (run A): NIET opnieuw geprobeerd, en dat is met opzet. Er stond geen enkel duel in het "
    "inzetvenster, dus geen enkele wedstrijd had een xG-dossier, een contextblok of een "
    "marktvormblok nodig; een nieuwe probe zou alleen de teller op dertig dagen zetten zonder "
    "iets te meten. De storing loopt sinds 2 dec en par. 3 Meetstand is daarop het antwoord. "
    "Gevolg vandaag nul: niets door te rekenen. Zes wedstrijden staan nog open in het "
    "contextlogboek en blijven dat zolang deze bron dicht is.")

zet("understat", "niet_gemeten_geen_van_de_vijf_comps_speelt", 
    "31 dec (run A): niet geprobeerd. Geen van de vijf competities die deze bron dekt had een duel "
    "in het inzetvenster, dus hij had hoe dan ook niets kunnen bijdragen.")

zet("footballdata_couk", "niet_gemeten_geen_duel_om_door_te_rekenen",
    "31 dec (run A): niet geprobeerd. Nul duels in het venster, dus geen schoten op te halen en "
    "geen wedstrijd om de schoten-xG-methode op te draaien.")

zet("betexplorer", "ok_nul_met_positieve_controle",
    "31 dec (run A): zes fixturepagina's opgehaald als DERDE bron op de nul (Premier League 19 "
    "rijen, Championship 12, Scottish Premiership 6, Serie A 20, La Liga 20, Eredivisie 9 = 86 "
    "rijen samen). NUL rijen binnen het inzetvenster. Gefilterd op het AFTRAPMOMENT en niet op "
    "het label 'Today' (rem van 13 dec 2026: dat label is de kalenderdag). Voor Primeira Liga "
    "ontbreekt de slug in KNOWN_LEAGUE_URLS; die competitie is via ESPN en /events gedekt.")

zet("oddsapi_scores", "ok_acht_van_acht_bevestigd",
    "31 dec (run A): tweede uitslagbron voor de afwikkeling van alle acht regels van 30 dec. "
    "soccer_epl en soccer_spl, 2 credits elk, daysFrom=2. Beide bevestigen de standen van ESPN "
    "EXACT: Fulham-Arsenal 1-2, Coventry-Brentford 1-3, Man Utd-Sunderland 2-0, "
    "Newcastle-Forest 2-2, Ipswich-Chelsea 0-4, Aston Villa-Liverpool 2-5, Hibernian-St Mirren "
    "1-0, Rangers-Dundee 3-0. Let op de sportkey: soccer_spl en NIET "
    "soccer_scotland_premiership, die geeft HTTP 404.")

zet("verify_tweede_uitslagbron", "treffer_acht_van_acht_via_odds_api_scores",
    "31 dec (run A): de controlestap gaf op The Odds API /scores een treffer op ALLE ACHT de "
    "afgewikkelde regels, met standen die exact gelijk zijn aan die van ESPN. "
    "football-data.co.uk is niet geprobeerd: die bron loopt een dag achter en heeft 30 dec nog "
    "niet. De afwikkeling van deze run staat daarmee op twee onafhankelijke bronnen. De stap "
    "blijft per run draaien zolang settling.DayIndex op een bron leunt.")

zet("meetstand", "LAATSTE_DAG_VAN_DE_METING_en_hij_is_leeg",
    "31 dec (run A): dag 25 en volgens het besluit van 27 dec de LAATSTE dag van de meting. Nul "
    "duels in het inzetvenster, dus nul meetrijen en niets gemarkeerd. Dat die laatste dag leeg "
    "is verandert niets aan de reeks die er ligt. STAND BIJ HET SLUITEN: 42 gemarkeerde rijen "
    "met een slotkoers, CLV -1,2% (t = -1,26), slotodd verslagen in 38,1%; op papier 73 rijen "
    "waarvan 70 beslist, +10,36u (+14,8%, en dat is het getal dat par. 9 rem 1 bij deze aantallen "
    "ruis noemt). De backtest van 6 dec voorspelde CLV rond -1,4%: de live reeks ligt daar "
    "binnen een half procentpunt op, dus dit is het BEVESTIGINGSGEVAL. De eerstvolgende run op "
    "of na 1 jan legt de vraag van punt 8 opnieuw voor; deze run heft de meetstand NIET op "
    "(punt 9 en punt 3 gaan voor).")

zet("prijsjacht_stand", "DRIE_VERLIEZERS_van_plus_5_40_naar_plus_2_40",
    "31 dec (run A): de drie prijsjachtbets van 30 dec zijn alle drie verloren (Ipswich 0-4, "
    "Sunderland bij Man Utd 0-2, Forest 2-2 bij Newcastle). Stand 19 afgewikkeld, 6 gewonnen, "
    "+2,40 eenheden = +EUR 12,00; was +5,40 over 16. Verliesgrens -50 eenheden ligt 52,4 "
    "eenheden weg. CLV over de reeks +2,5% (t = +1,05, slotodd verslagen in 10 van 19). "
    "Stopregel 18 vraagt 30 afgewikkelde picks MET slotkoers en er zijn er 19: nog niet "
    "voorleggen. Drie keer mis is bij een gemiddelde eerlijke kans van ~22% de "
    "waarschijnlijkste uitkomst van de dag (48%), dus dit is geen bevinding over de methode.")

zet("prijsjacht", "NUL_SIGNALEN_geen_duel_om_een_prijs_voor_te_vergelijken",
    "31 dec (run A): dag 16. Nul duels in het inzetvenster, dus geen koers om tegen de eerlijke "
    "Pinnacle-prijs te leggen en geen signaal. Er is geen bulk-aanroep gedaan; dat zou 3 credits "
    "per competitie kosten voor een lege eventlijst.")

zet("prijsjacht_slotkoers_beweegt_tegen_de_bet_in", "TWEE_VAN_DRIE_fors_negatief_grootste_signaal_hield_stand",
    "31 dec (run A): EERSTE DAG waarop de drie prijsjachtbets van de vorige dag samen een duidelijk "
    "beeld geven over WAAR hun CLV vandaan komt. Twee van de drie bewogen fors tegen de bet in "
    "(Newcastle-Forest -10,6%, Man Utd-Sunderland -15,5%) en alleen het GROOTSTE signaal van de "
    "dag hield stand (Ipswich-Chelsea, EV +12,73% bij inkoop, CLV +3,7%). Dat is de richting die "
    "de meting van 16 dec voorspelde - de CLV loopt op met de EV - maar het zijn drie bets op "
    "een dag en geen reeks. De reeks zelf staat op +2,5% over 19. Let op het tijdsverschil dat "
    "regel 13 noemt: de prijs wordt rond 02:12 UTC gemeten en deze drie trapten 's avonds af.",
    role="meting par. 3 Meetstand regel 13/17")

zet("doelpunten_dagtotaal_tegen_spreiding", "NIVEAU_KLOPTE_VERDELING_NIET_veertien_duels",
    "31 dec (run A, reflectie op 30 dec): over de veertien duels van 30 dec verwachtte de "
    "schoten-xG-methode 40,84 doelpunten en er vielen er 40 - een afwijking van -0,06 PER DUEL, "
    "de kleinste in weken. De spreiding per wedstrijd was tegelijk groot: van -3,01 (St Johnstone "
    "- Hearts, 3,01 verwacht, 0-0) tot +4,14 (Aston Villa - Liverpool, 2,86 verwacht, 2-5). De "
    "verloren meetrij op Under 3.5 staat op precies die grootste uitschieter. Veertien duels is "
    "een dag; LEVEL_SCALE (1,032) is op 1147 duels gemeten en is vandaag niet aangeraakt.",
    role="meting par. 6g")

zet("meetstand_methodes_oneens", "SPLITSMETHODE_HAD_GELIJK_bij_de_scherpste_tegenspraak",
    "31 dec (run A, reflectie op 30 dec): de scherpste tegenspraak van de hele meetstand - "
    "Coventry City - Brentford, AH Coventry +0.75, schoten-xG +21,20 pp tegen splits -18,90 pp - "
    "is afgelopen en de SPLITSMETHODE had gelijk: 1-3, ruim buiten de voorgift. Dat is een "
    "waarneming op een duel en geen reden om de splitsarm te laten meetellen; de backtest van "
    "6 dec kent hem als informatieloos en par. 3 Meetstand punt 2 houdt hem daarom bewust "
    "buiten de selectie. Noteren voor de volgende keer dat ze het zo oneens zijn.")

zet("prosecheck", "GEREPAREERD_liep_stuk_op_no_bets_note",
    "31 dec (run A): prosecheck.py gaf AttributeError ('str' object has no attribute 'get') op het "
    "prosebestand van vandaag. Oorzaak: render_bets leest `no_bets_note` uit hetzelfde "
    "`bets`-object (par. 6c, ingevoerd 2 dec 2026 om de onware zin 'geen enkele wedstrijd haalde "
    "alle drempels' te kunnen vervangen op een dag zonder doorgerekende duels), en die waarde is "
    "een STRING in plaats van een blok met preview/why. De lus over bets.items() riep er .get() "
    "op. Het raakte nooit een dag met bets en ook geen dag voor 12 dec, want tot die datum stond "
    "er bij nul voorbeschouwingen nog een `return 0` VOOR die lus: het is precies de combinatie "
    "van de uitbreiding van 2 dec met die van 12 dec. Omdat par. 6b-5j deze uitvoer elke run "
    "eist, ook bij nul bets, was dit een hulpmiddel dat op een lege dag afsluitcode 1 gaf in "
    "plaats van een meting. Gerepareerd met een isinstance-controle; nagelegd op 2 dec (draait "
    "nu, overschrijdt de normen van 13 dec omdat het bestand ouder is) en op 30 dec (alles "
    "binnen de norm, afsluitcode 0).")

zet("stage_min_2_shallow_clone", "GEEN_ONDIEPE_KLOON_voor_het_eerst_deze_maand",
    "31 dec (run A): `git rev-parse --is-shallow-repository` gaf FALSE. Dat is anders dan de vijf "
    "keer in december dat het valse alarm van een ondiepe kloon eerst met --unshallow moest "
    "worden weggenomen; er viel hier niets te unshallowen. Op de graaf telt main 53 commits en "
    "dragen 111 van de 113 takken tussen 8 en 869 'eigen' commits - dat is geen ongemergd werk "
    "maar het gevolg van een herschrijving van main, en het bewijs daarvoor is de vergelijking "
    "per regel (zie stage_min_2_branchaudit).")

zet("stage_min_2_branchaudit", "113_TAKKEN_NUL_TE_MERGEN_op_de_inhoud_nagelegd",
    "31 dec (run A): per logboek is de sleutel van elke rij op elke tak vergeleken met die op HEAD, "
    "zoals par. 3 Stage -2 punt 2 eist ('0 eigen commits' is een uitspraak over de graaf, niet "
    "over de metingen). picks.jsonl: 650 pick-id's op HEAD, NUL die alleen op een tak staan. "
    "shadow.jsonl: 2506 id's, VIER die alleen op een tak staan - en dat zijn opnieuw de vier "
    "kale id's van 3 oktober (canada---peru, croatia---england, estonia---luxembourg, "
    "switzerland---slovenia) die op 7 november met opzet als dubbeltelling zijn verwijderd. NIET "
    "aangevuld; de uitzondering op de vereniging noemt ze bij naam. Ter controle is "
    "shadow-2026-10-03-c-canada---peru naast de bewaarde -p8-0-vorm gelegd: op elk veld identiek "
    "behalve settled_at, dus dezelfde meting onder de oude naamgeving. De 38 takken die ze dragen "
    "zijn allemaal van voor 7 november.")

zet("dekking_nul_duels_oudejaarsdag", "DRIE_BRONNEN_DRIE_KEER_NUL_alle_drie_met_inhoud",
    "31 dec (run A): nul duels in het inzetvenster over alle 22 competities van de Run A-runlijst. "
    "Een lege dag en een kapotte bron zien er van buiten hetzelfde uit, dus de nul is langs drie "
    "bronnen gelegd, elk met een positieve controle IN DEZELFDE AANROEP: ESPN (22 codes x 2 "
    "daglijsten, 0 in het venster, maar 13 duels op 1 jan), The Odds API /events (22 "
    "competities, 0 credits, 209 komende events over 21 van de 22, 0 in het venster) en "
    "BetExplorer (6 pagina's, 86 fixturerijen, 0 in het venster). Dertien duels vallen net "
    "buiten: 1 Premier League en de volle Championship-ronde van 12, alle dertien op 1 januari "
    "na 08:00 NL, dus zij horen bij de run van die dag. cups.filter_runlist gaf alle 22 "
    "competities in `mee` en nul in `buiten`: EARLY_START laat de zes bekers dit seizoen al "
    "sinds 16 dec meedoen.",
    role="dekking par. 3 Stage 1/2")

zet("scheduler", "RUN_A_GEDRAAID_op_31_dec", 
    "31 dec (run A): de geplande taak is om 03:07 CET afgegaan en de run is volledig afgerond. "
    "Nul bets, maar alle stappen van Stage 0 t/m 6 zijn gedaan.")

h["last_run"] = NU
h["updated"] = NU
h["last_run_run_a"] = {
    "datum": D, "run": "A", "bets": 0,
    "duels_in_venster": 0, "doorgerekend": 0,
    "meetrijen": 0, "gemarkeerd": 0, "prijsjachtsignalen": 0,
    "credits": {"uitgegeven": 98, "verspild": 0, "over": 5794},
    "bronnen_eens": "ESPN 0 van 0, The Odds API /events 0 van 0, BetExplorer 0 van 0 - drie keer "
                    "dezelfde nul, en alle drie met inhoud in dezelfde aanroep (209 komende "
                    "events, 86 fixturerijen, 13 duels op 1 jan)",
    "afgewikkeld": "acht regels van 30 dec: drie prijsjachtbets (alle drie verloren, -3,00 "
                   "eenheden) en vijf meetrijen (1 won, 3 lost, 1 void). Alle acht op twee "
                   "onafhankelijke bronnen bevestigd. Zes slotkoersen vastgelegd, alle zes 'ok'.",
    "bevinding": "Nul duels in het inzetvenster op oudejaarsdag, en de nul is door drie bronnen "
                 "bevestigd die alle drie in dezelfde aanroep lieten zien dat ze antwoorden. De "
                 "meetreeks sluit vandaag op 42 gemarkeerde rijen met een CLV van -1,2% (t = "
                 "-1,26), binnen een half procentpunt van wat de backtest van 6 dec voorspelde: "
                 "het bevestigingsgeval. Uit de afwikkeling van 30 dec: de schoten-xG-methode zat "
                 "op het DAGTOTAAL aan doelpunten vrijwel exact goed (-0,06 per duel over 14 "
                 "duels) maar per wedstrijd ver ernaast (-3,01 tot +4,14), en bij de scherpste "
                 "tegenspraak van de hele meetstand had de splitsmethode gelijk. Eigen reparatie: "
                 "prosecheck.py liep stuk op `no_bets_note`.",
}
json.dump(h, open(P, "w"), indent=1, ensure_ascii=False)
print(f"source-health.json bijgewerkt — {len(S)} bronnen")
