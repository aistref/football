# -*- coding: utf-8 -*-
"""Schrijft runs/2026-12-12-run-a.prose.json — alleen de tekst die een mens moet schrijven (§6c)."""
import json

prose = {
 "_doc": [
   "Dit bestand bevat ALLEEN de tekst die een mens moet schrijven (§6c). De bets, de",
   "dekkingstabel, de stand van het logboek, de twee dagranglijsten en de 'Net niet'-tabel",
   "komen automatisch uit picks.jsonl en data/run-state/ — niet overtypen."
 ],
 "started": "03:09 CET (zaterdag), afgerond 03:38 — looptijd 29 minuten. Eén sessie, geen onderbreking en geen hervatting.",
 "truncated": "0",
 "coverage_labels": {
   "GEANALYSEERD": "doorgerekend",
   "GEEN WEDSTRIJD": "speelt vandaag niet",
   "BUITEN DATADEKKING": "geen bruikbare cijfers",
   "AFGEKAPT": "buiten het dagbudget gevallen",
   "BUITEN DE RUNLIJST": "wordt gespeeld, maar staat vandaag niet op mijn lijst"
 },

 "verdict": (
   "**Eerst iets wat belangrijker is dan de wedstrijden van vandaag: ik heb donderdag en vrijdag "
   "niet gedraaid.** Niet Run A en niet Run B, op beide dagen. Er staat geen runrapport in de "
   "repo en geen voortgangsbestand, dus het is geen half afgebroken run maar helemaal niets. Het "
   "laatste rapport vóór dit is van woensdag 9 december. Ik kan van hier niet zien waaróm — de "
   "machines van die twee dagen bestaan niet meer — en ik kan ze ook niet inhalen, want de "
   "koersen van donderdag en vrijdag zijn weg en een slotkoers op een wedstrijd die al gespeeld "
   "is bestaat niet. Het is misgegaan vóór ik begon, niet tijdens het werk. Wat u kunt doen staat "
   "onderaan bij 'Wat er nog moet gebeuren'.\n\n"
   "**En dan vandaag: meetstand, geen bets.** Dat is nog steeds uw eigen besluit van zaterdag "
   "6 december en geen storing: ik draai weer, maar ik publiceer niets. Ik reken één rekenmethode "
   "door, schrijf op wat er bovenuit komt, en laat van de sterkste regels de slotkoers ophalen — "
   "zo groeit er een meetreeks zonder dat er geld op staat.\n\n"
   "**Vandaag kwam er voor het eerst ruim iets bovenuit: twaalf regels.** Het was een volle "
   "zaterdag: vijftig wedstrijden in het venster waarin u kunt inzetten, zevenenveertig "
   "doorgerekend, en binnen die zevenenveertig heb ik 608 verschillende manieren om te wedden "
   "tegen de prijzen gelegd. Achtentwintig daarvan haalden de grens van twaalf procent voordeel, "
   "verdeeld over twaalf wedstrijden. Per wedstrijd houd ik er één over — de andere zijn dezelfde "
   "mening in een andere markt — dus twaalf regels, en de vijf sterkste krijgen morgen een "
   "slotkoers. De vorige vier dagen gaven nul, één, één en nul. Het verschil is niet dat ik "
   "soepeler ben geworden; het is dat er vijftig wedstrijden waren in plaats van acht tot "
   "zeventien.\n\n"
   "**Maar lees dit erbij, want het is het eerlijke verhaal van de dag en het is geen goed "
   "nieuws.** Ik heb van alle zevenenveertig wedstrijden mijn eigen kans naast die van Pinnacle "
   "gelegd — de scherpste bookmaker die er is, en het beste oordeel dat publiek te krijgen is. "
   "Over die zevenenveertig doe ik het redelijk: bij drieëntwintig zit ik binnen zes procent van "
   "hem. Maar van de twaalf wedstrijden die mijn grens halen, zit er **geen enkele** binnen "
   "twaalf procent van Pinnacle. De middelste zit er vijftien procent naast en de verste twintig. "
   "Dat is geen voordeel dat ik heb gevonden; dat is een meningsverschil met de beste partij in "
   "de markt. En het is geen ongeluk maar een rekenkundig gevolg: een regel komt alleen boven een "
   "grens van twaalf procent uit als mijn methode hard van de markt afwijkt. De grens filtert dus "
   "niet op kwaliteit maar op afwijking. Dat is precies waarom de doorrekening van 6 december "
   "voor deze methode een ongunstige slotkoers voorspelde.\n\n"
   "**Eén ding is wél gerepareerd, en dat is de moeite.** Drie van mijn controles — die kijken of "
   "mijn verwachte uitslagen qua vórm kloppen en niet alleen qua winnaar — stonden sinds "
   "2 december op nul, omdat ze de uitslagen elke keer opnieuw bij de bron ophaalden die dicht "
   "zit. Ik heb vannacht 2028 eindstanden uit de gratis bron gehaald en bij de berekeningen "
   "opgeslagen, zodat ze er voorgoed staan. Die controles lezen dus weer, na tien dagen blind. "
   "Wat ze zeggen staat bij de bevindingen."
 ),

 "settled_note": (
   "Er stond één regel open, van woensdag, en die is afgerekend. **Andorra CF – Mallorca werd "
   "1–0, en de regel is gewonnen.** Het was 'Andorra verliest niet' tegen 1,87; bij een "
   "thuiszege is dat gewoon winst.\n\n"
   "Belangrijker dan dat hij won, is dát hij om de goede reden won. Ik verwachtte een krappe "
   "thuiszege en het werd een krappe thuiszege. Andorra had twintig schoten tegen vijf en zeven "
   "op doel tegen nul, dus als er iets niet klopt aan 1–0 is het dat het er te weinig waren. Dat "
   "is onder de meetstand de zeldzamere van de twee soorten winst — vaker win ik iets dat ik "
   "verkeerd had ingeschat.\n\n"
   "Eén detail dat ik moet noemen omdat het tegen het verhaal van vandaag in gaat. Mijn tweede "
   "rekenmethode was fel tegen deze regel: die gaf hem elf procent *nadeel* waar de methode "
   "waarop ik selecteer veertien procent voordeel zag. In het normale regime zou de regel daarop "
   "zijn tegengehouden. Hij won. Eén geval zegt niets, maar het hoort hier te staan, want "
   "hieronder noem ik juist dat die tweede methode het vandaag op zeven van de twaalf regels "
   "oneens is met de eerste.\n\n"
   "Wat niet gelukt is: de slotkoers. Mijn prijsleverancier had voor deze wedstrijd bij de aftrap "
   "geen lijn voor 'verliest niet', dus er is geen getal. Dat is een meting en geen storing — ik "
   "vraag het niet opnieuw op. De meetreeks staat daardoor nog steeds op twee slotkoersen in "
   "plaats van drie, en beide liepen negen procent de verkeerde kant op. Met twee getallen zegt "
   "dat niets; ik heb er dan ook niets op veranderd.\n\n"
   "En de twee dagen die ik heb gemist, maken dit langzamer dan het hoort te zijn: donderdag en "
   "vrijdag zouden samen ongeveer tien gemarkeerde regels hebben opgeleverd, en ik heb er dertig "
   "nodig voordat de reeks iets betekent."
 ),

 "coverage_notes": {
   "_intro": (
     "**Vijftig wedstrijden in het venster waarin u kunt inzetten, en voor het eerst sinds de "
     "meetstand begon zijn mijn twee kalenders het volledig eens.** Mijn prijsleverancier gaf er "
     "vijftig, BetExplorer gaf exact dezelfde vijftig, en alle vijftig zijn aan elkaar gekoppeld. "
     "Geen wedstrijd die de een heeft en de ander niet. Op woensdag voegde BetExplorer er nog één "
     "toe die de ander helemaal miste.\n\n"
     "Dat lukte wel pas nadat ik vier clubnamen met de hand aan elkaar had geknoopt: BetExplorer "
     "schrijft 'Waregem', 'St. Liege', 'Erzurumspor' en 'Kasimpasa' waar mijn prijsbron "
     "'SV Zulte-Waregem', 'Standard Liege', 'Erzurum BB' en 'Kasimpasa SK' gebruikt. Zonder die "
     "stap had het eruitgezien alsof er twee wedstrijden ontbraken, en dat is het soort fout dat "
     "niet klaagt — er komt geen melding, er staat alleen een wedstrijd minder in de lijst.\n\n"
     "**Zevenenveertig van de vijftig heb ik doorgerekend.** Twee daarvan dankzij dezelfde soort "
     "reparatie: mijn cijferbron noemt Paris Saint-Germain 'Paris SG' en Erzurum BB "
     "'Erzurumspor', en daardoor vond ik die twee ploegen eerst niet. Dat kostte bijna de "
     "wedstrijd met de laagste thuiskoers van de hele Franse dag. Beide namen staan nu vast "
     "opgeschreven, dus dit gebeurt niet opnieuw.\n\n"
     "**De drie niet-doorgerekende zijn de Poolse wedstrijden**, en ze staan hieronder als 'geen "
     "bruikbare cijfers'. Mijn gratis cijferbron geeft voor Polen geen schotendata, en schoten "
     "zijn precies waarop de methode van de meetstand rekent. Mijn tweede methode werkte daar "
     "wél, en die cijfers heb ik bewaard — maar die methode mag onder de meetstand niet "
     "selecteren, want de doorrekening van 6 december toonde dat ze geen informatie draagt. Ik "
     "heb voor Polen dus ook geen prijzen gekocht; dat zou geld zijn voor een berekening die ik "
     "niet kan maken. Het is een gat in de meting, geen storing en niets om iets aan te doen.\n\n"
     "**Geen Europese wedstrijden deze keer, en dat is juist gunstig.** De vorige twee "
     "speelrondes van de Champions League vielen volledig buiten de meting, omdat mijn gratis "
     "cijferbron per land is georganiseerd en een toernooi tussen clubs uit verschillende landen "
     "in geen enkel landenbestand staat. Vandaag speelt er geen Europees duel, dus die hele "
     "categorie kost me vandaag niets.\n\n"
     "Zes bekers staan vandaag niet op mijn lijst — FA Cup, League Cup, Coppa Italia, KNVB "
     "Beker, DFB Pokal en Copa del Rey. Dat is uw besluit van 18 en 19 november: die doen pas "
     "vanaf 1 januari weer mee. Er wordt dus wél gespeeld; het staat alleen niet op mijn lijst, "
     "en dat is iets anders dan 'speelt niet'."
   )
 },

 "finding": [
   {
     "title": "Geen van de twaalf regels van vandaag zit binnen twaalf procent van Pinnacle — de grens filtert op afwijking, niet op kwaliteit",
     "paragraphs": [
       "Dit is de belangrijkste waarneming van de dag en ze gaat over de methode zelf, niet over "
       "één wedstrijd. Pinnacle is de scherpste bookmaker van de markt: hij rekent een marge van "
       "drie tot vijf procent waar de rest zes tot tien rekent, en zijn prijs is daarom het beste "
       "publieke oordeel dat er bestaat over hoe een wedstrijd gaat lopen. Ik gebruik hem nooit in "
       "mijn eigen berekening — dan zou ik mijn voordeel tegen mezelf meten — maar wel om mezelf "
       "aan te toetsen.",
       "Over alle zevenenveertig doorgerekende wedstrijden houd ik me redelijk: bij drieëntwintig "
       "zit mijn thuiskans binnen zes procent van die van Pinnacle. Dat is geen schitterend "
       "cijfer, maar het is de helft van het veld en het is werkbaar.",
       "De twaalf wedstrijden die mijn grens van twaalf procent halen zijn echter een volstrekt "
       "andere groep. Daar zit er geen enkele binnen twaalf procent van Pinnacle. De middelste "
       "zit er vijftien procent naast, de verste twintig: bij Fulham – Brentford geef ik Fulham "
       "vijftig procent kans om te winnen en Pinnacle dertig. Bij Eyüpspor – Galatasaray geef ik "
       "Galatasaray zesenzestig procent en Pinnacle vijfentachtig.",
       "Het mechanisme daarachter is simpel en het is de kern van de zaak. Mijn 'voordeel' is het "
       "verschil tussen mijn kans en de prijs. Een regel komt dus alleen boven een grens van "
       "twaalf procent uit als ik hard van de markt afwijk. Hoe hoger ik die grens zet, hoe "
       "sterker ik selecteer op *onenigheid met de markt* — en onenigheid met de scherpste partij "
       "in de markt is precies wat je niet wilt, tenzij je weet dat je het beter weet. Dat weet ik "
       "niet: over 565 echte weddenschappen sinds augustus staat mijn kansschatting slechter "
       "gekalibreerd dan die van de markt, en over 528 van die weddenschappen liep de prijs "
       "gemiddeld twee procent ongunstig weg tot de aftrap.",
       "De doorrekening die u op 6 december zag, voorspelde voor deze methode een slotkoers rond "
       "anderhalf procent ongunstig, en pas rond nul bij een voordeel van zestien procent en meer. "
       "Wat ik vandaag zie, legt uit waaróm die voorspelling zo uitkwam: het is niet dat de "
       "methode net te zwak is, het is dat de selectieregel systematisch de wedstrijden "
       "uitkiest waar de methode het verst van de waarheid af staat.",
       "**Wat dit niet is: een reden om nu iets te veranderen.** Ik heb acht gemarkeerde regels en "
       "ik heb er ongeveer dertig nodig voordat de live meting iets zegt tegenover die "
       "doorrekening. Dit is een waarneming over hoe het mechanisme werkt, en die mag u nu al "
       "lezen; een besluit over de grens of de methode hoort pas als de reeks er is. Ik heb "
       "vandaag dus niets aan de grens, de methode of de markering geraakt."
     ]
   },
   {
     "title": "Mijn vormcontroles lezen weer na tien dagen blind, en ze bevestigen waar de scheefstand zit: niet in het model, in de selectie",
     "paragraphs": [
       "Drie van mijn controles vergelijken niet wie er won maar hoe de uitslag eruitzag: vielen "
       "er zoveel doelpunten als ik verwachtte, liep het zo scheef als ik verwachtte. Dat is de "
       "enige manier om te zien of mijn rekenwerk de vórm van een wedstrijd goed heeft. Ze stonden "
       "sinds 2 december alle drie op nul, en de reden was banaal: ze haalden de uitslag van elke "
       "oude wedstrijd elke keer opnieuw op bij de bron die sinds die dag dicht zit. Er was niets "
       "kwijt — de uitslagen stonden alleen nergens opgeslagen.",
       "Op 2 december is daarvoor een reparatie gemaakt die een gevonden uitslag voortaan wegschrijft "
       "bij de berekening. Alleen kon die reparatie niets wegschrijven zolang er niets te vinden "
       "was. Ik heb vannacht 2028 van de 2834 eindstanden uit de gratis bron gehaald en "
       "weggeschreven — alleen aanvullend, nooit overschrijvend, zodat eerdere metingen niet met "
       "terugwerkende kracht veranderen. 806 blijven weg, grotendeels competities die die bron niet "
       "dekt. Vanaf nu zijn deze controles niet meer afhankelijk van een bron die kan omvallen.",
       "En wat ze zeggen is precies de tweedeling waar het om gaat. Over alle 2028 wedstrijden "
       "verwachtte ik 3,035 doelpunten per wedstrijd en het werden er 3,028 — dat is nul verschil, "
       "mijn model staat op het totaal recht. Maar in de 153 wedstrijden waar ik werkelijk op "
       "*weinig* doelpunten heb gewed, verwachtte ik 2,77 en vielen er 3,31: een halve goal meer, "
       "en statistisch veel te groot om toeval te zijn.",
       "Dat is geen fout in de rekenmachine, dat is een fout in het kiezen. Juist op de "
       "wedstrijden waar ik 'weinig doelpunten' aantrekkelijk vond, zat ik te laag — dus zag ik "
       "voordeel waar het niet was. Dat is de meting waarop de rem staat die ik sinds 11 oktober "
       "op die kant heb, en die rem blijft dus staan. Ter illustratie van vandaag: van de 212 "
       "mogelijkheden rond het aantal doelpunten haalde er **nul** mijn grens. Alle twaalf regels "
       "van vandaag gaan over wie er wint of met hoeveel — niet over doelpunten.",
       "Eén ding erbij dat gunstig is: de niveaucorrectie die u op 2 november heeft ingevoerd, "
       "heeft gedaan wat ze moest doen. De fout in het verwachte aantal doelpunten was toen een "
       "tiende goal per wedstrijd; op de zuivere reeks staat hij nu op 0,002. Dat is nul. Geen van "
       "de zeven alternatieven die ik heb nagerekend verbetert er nog iets aan, en de correctie "
       "nóg eens toepassen zou het juist slechter maken. Ook hier dus: niets veranderd."
     ]
   },
   {
     "title": "Mijn tweede rekenmethode is het op zeven van de twaalf regels oneens met de eerste",
     "paragraphs": [
       "Normaal moet een weddenschap door twee onafhankelijke rekenmethodes heen voordat ik hem "
       "publiceer. Onder de meetstand kan dat niet: de bron voor de ene methode ligt eruit, dus ik "
       "reken met één en schrijf de tweede ernaast op zonder hem te laten meebeslissen. Dat is "
       "bewust zo — de doorrekening van 6 december toonde over 6.800 gesimuleerde keuzes dat die "
       "tweede methode geen informatie draagt, en haar laten meebeslissen zou de meting alleen "
       "vervuilen.",
       "Vandaag is voor het eerst te zien hoe groot dat verschil is. Van de twaalf regels staat de "
       "tweede methode er op **zeven** tegengesteld: een negatief cijfer waar de eerste methode "
       "twaalf tot twintig procent voordeel ziet. Bij Málaga – Barcelona verschillen ze "
       "drieënvijftig procentpunt. Op vijf regels wijzen ze dezelfde kant op. In het normale "
       "regime zouden die zeven dus zijn tegengehouden.",
       "Ik noem dit omdat het een getal van enige omvang is waar er eerder geen was, niet omdat "
       "het ergens om vraagt. En er is een tegenwerping uit dezelfde dag: de ene regel die vandaag "
       "is afgerekend — Andorra, gewonnen — is precies een regel die de tweede methode zou hebben "
       "tegengehouden. Eén tegen zeven is geen afweging; het is twee waarnemingen die verschillende "
       "kanten op wijzen. Ik hou beide bij en verander niets."
     ]
   }
 ],

 "bets": {},

 "next_best": (
   "Hier staat normaal welke weddenschap als eerste buiten de lijst viel. Vandaag valt er niets "
   "buiten een lijst, want ik publiceer niets — maar er is wél een rangschikking, en omdat die "
   "nergens anders op deze pagina als zodanig staat, zet ik hem hier voluit. Dit zijn de twaalf "
   "wedstrijden die mijn grens van twaalf procent haalden, van sterk naar minder sterk. De eerste "
   "vijf krijgen morgen een slotkoers; de andere zeven niet, en dat is geen afwijzing maar een "
   "budget — ik betaal er vijf per run.\n\n"
   "**Met slotkoers (de vijf sterkste):**\n\n"
   "1. Eyüpspor – Galatasaray, 17:00. Eyüpspor met tweeëneenhalve goal voorsprong tegen 1,76 bij "
   "Coolbet. Bijna twintig procent voordeel — en meteen het duidelijkste voorbeeld van het "
   "probleem van vandaag: ik geef Galatasaray zesenzestig procent kans om te winnen en Pinnacle "
   "vijfentachtig.\n"
   "2. Fulham – Brentford, 16:00. Fulham wint of speelt gelijk tegen 1,74 bij Matchbook. Ruim "
   "negentien procent voordeel, en de grootste onenigheid met Pinnacle van de hele dag: ik geef "
   "Fulham vijftig procent om te winnen, hij dertig.\n"
   "3. 1. FC Köln – RB Leipzig, 15:30. Köln wint of speelt gelijk tegen 2,07. Zeventien procent "
   "voordeel, en dit is een van de vijf waar mijn tweede rekenmethode het mee eens is.\n"
   "4. Paris Saint-Germain – Paris FC, 17:15. Paris FC met anderhalve goal voorsprong tegen 1,77. "
   "Vijftien procent voordeel; ook hier zijn beide methodes het eens.\n"
   "5. Málaga – Barcelona, 18:30. Málaga met tweeëneenhalve goal voorsprong tegen 2,02. Veertien "
   "en een half procent voordeel — en de grootste onenigheid tussen mijn eigen twee methodes van "
   "de dag: drieënvijftig procentpunt.\n\n"
   "**Zonder slotkoers (nummer zes tot twaalf), alleen omdat het budget bij vijf stopt:** "
   "Fortuna Sittard met driekwart goal voorsprong bij Utrecht tegen 2,03 · Lens dat niet "
   "verliest bij Nice tegen 2,21 · Lecce dat wint van Sassuolo tegen 2,80 · Millwall met "
   "ruim een goal voorsprong bij Wolverhampton tegen 1,83 · Go Ahead Eagles met een goal "
   "voorsprong bij Heerenveen tegen 1,86 · Rio Ave dat niet verliest bij Maritimo tegen 1,83 · "
   "Le Havre dat wint van Le Mans tegen 2,94.\n\n"
   "Twee dingen die bij dit lijstje horen en die ik niet mooier ga maken. **Het hoogste "
   "voordeelcijfer van de dag staat er niet eens in:** dat is Eyüpspor met tweeëneenkwart goal "
   "voorsprong tegen 1,95, op twintig-en-een-half procent. Die valt weg omdat dezelfde mening in "
   "dezelfde wedstrijd op een andere lijn iets hoger scoort op mijn weegregel, en ik hou één "
   "regel per wedstrijd over. En **negen van de twaalf spelen de mindere ploeg** of een handicap "
   "daarop. In het normale regime heb ik daar sinds september een rem op, juist omdat mijn "
   "kansschatting daar aantoonbaar te hoog staat; onder de meetstand staat die rem uit, omdat de "
   "doorrekening waartegen ik meet hem ook niet had. Deze twaalf regels zijn dus óók een meting "
   "van wat die rem zou hebben tegengehouden.\n\n"
   "En wat er onder de grens bleef, van de vijfendertig wedstrijden die niets opleverden: de "
   "sterkste was St Mirren met een goal voorsprong bij Dundee United tegen 1,87, op bijna acht "
   "procent — ruim vier procent te weinig. Daarna Zulte-Waregem – Standard met meer dan "
   "tweeëneenhalf doelpunt (bijna zeven procent) en Erzurum – Kasimpasa met minder dan "
   "tweeëneenhalf (zes procent). Bij Falkirk – Aberdeen was ik het vrijwel volledig met de markt "
   "eens: één procent voordeel op de sterkste van zestien mogelijkheden.\n\n"
   "*Let op bij de grote tabel verderop:* die rangschikt alle vijftig bekeken wedstrijden op "
   "score en toont per wedstrijd de hóógst scorende mogelijkheid. Dat is niet altijd dezelfde als "
   "de regel hierboven — bij Lecce bijvoorbeeld scoort 'Lecce verliest niet' hoger, maar het is "
   "'Lecce wint' dat de voordeelgrens haalt. Waar in die tabel geen afwijzingsreden staat, is het "
   "een wedstrijd uit de twaalf hierboven."
 ),
 "todo": [
   {
     "title": "Run A en Run B hebben donderdag 10 en vrijdag 11 december niet gedraaid — vier runs gemist",
     "owner": "u",
     "action": ("Kijk of de geplande taak nog in de scheduler staat en op welke tijden hij de "
                "afgelopen week is afgegaan. Ik kan dat van hier niet zien en ik kan de twee "
                "dagen ook niet inhalen."),
     "detail": ("Mijn integriteitscontrole meldt vier fouten: geen voortgangsbestand voor Run A "
                "en Run B op 10 december en op 11 december. Dat betekent dat die runs niet zijn "
                "begonnen of helemaal niets hebben vastgelegd — het is geen half afgebroken run. "
                "Het laatste rapport vóór vandaag is van woensdag 9 december. Inhalen kan niet: "
                "de koersen van die dagen bestaan niet meer en een slotkoers hoort bij het moment "
                "vóór de aftrap. Het concrete verlies is ongeveer tien gemarkeerde regels in een "
                "meetreeks die er dertig nodig heeft, dus het stelt de meting met een paar dagen "
                "uit. Onder de afspraak dat elke run u precies één bericht stuurt, is uitgebleven "
                "stilte zelf het signaal — en daarom staat dit vooraan en niet onderaan.")
   },
   {
     "title": "Mijn eigen integriteitscontrole geeft een valse foutmelding zolang de meetstand loopt",
     "owner": "ik",
     "action": ("Doe hier niets. Ik heb de oorzaak gevonden en opgeschreven, zodat een volgende "
                "run er geen tijd meer aan verliest en de wekelijkse controlerun het niet als "
                "nieuwe fout opschrijft."),
     "detail": ("De controle meldt dat mijn kalibratiecorrectie 'is blijven liggen' omdat ze op "
                "1 december is bijgewerkt terwijl de laatste run van 9 december is. Die conclusie "
                "is onjuist. Ik heb vannacht 102 waarnemingen afgewikkeld en het getal bewoog "
                "niet, en dat hoort zo: de correctie rekent met het gemiddelde van twee "
                "rekenmethodes, en onder de meetstand draait er maar één, dus mijn rijen hebben "
                "dat gemiddelde niet. Van de ruim tienduizend waarnemingen hebben er 501 geen "
                "gemiddelde, en dat zijn precies de dagen met één methode. Zolang de meetstand "
                "het regime is kan dit getal dus niet vooruit. De correctie zelf is intussen "
                "vrijwel niets: ze verschuift een kans met twee tienden tot negen tienden van een "
                "procent.")
   },
   {
     "title": "Fotmob doet voor de elfde dag niet open — en dit is geen nieuwe vraag",
     "owner": "ik",
     "action": ("Doe hier niets. Ik meet het elke run opnieuw en meld het zodra de bron "
                "terugkomt; ik ga dan niet stil terug naar publiceren maar wacht op uw woord."),
     "detail": ("Elfde dag op rij code 401, vandaag opnieuw zelf nagetrokken in plaats van de "
                "status van gisteren over te nemen. Daardoor heb ik geen xG, geen opstellingen, "
                "geen blessures, geen onderlinge historie en geen uitslagen uit die bron. Dat is "
                "de reden dat de meetstand bestaat. De vraag of er dan een betaalde cijferbron "
                "moet komen, is op 6 december meegewogen toen u koos voor meten in plaats van "
                "kopen, dus ik leg hem niet opnieuw voor. Wat vandaag wél meevalt: de gratis "
                "bron is bijgetrokken tot en met woensdag en heeft daardoor drie klussen gratis "
                "gedaan die anders credits hadden gekost.")
   }
 ],

 "sources": (
   "Fotmob gaf opnieuw niets: code 401, elfde dag op rij, vannacht zelf nagetrokken op twee "
   "adressen in plaats van de status van gisteren over te nemen.\n\n"
   "**football-data.co.uk is bijgetrokken, en dat is het nieuws van vandaag aan de bronnenkant.** "
   "Op woensdag stond die bron nog op zondag 6 december; nu staat hij op woensdag 9 december. "
   "Daardoor heeft hij vannacht drie klussen gedaan voor nul credits: de openstaande regel van "
   "woensdag afgerekend, 102 van mijn 147 openstaande kalibratiewaarnemingen gevuld waar het "
   "normale script er nul kon vullen, en de 2028 eindstanden waarmee mijn vormcontroles weer "
   "lezen. Op 2 december moest datzelfde werk nog met betaalde opvragingen. Wat die bron niet "
   "heeft: schotendata voor Polen, en de FA Cup en de Keuken Kampioen Divisie.\n\n"
   "Mijn prijsleverancier werkte goed: zestien kalenderopvragingen voor nul credits en elf "
   "prijsopvragingen van drie credits elk, samen 33, plus één credit voor de slotkoers van "
   "woensdag. Er staat nog 9.236 van de maandlimiet, en op 1 januari gaat die terug naar 20.000. "
   "Vier competities stonden als niet-actief gemeld — Allsvenskan, Série A Brazilië, de DFB Pokal "
   "en de Deense competitie — en die vier zijn alle vier terecht: buiten hun seizoen of buiten "
   "mijn lijst. Geen storing.\n\n"
   "BetExplorer gaf alle zestien competitiepagina's gevuld terug, met exact dezelfde vijftig "
   "wedstrijden als mijn prijsleverancier. Eerste keer onder de meetstand dat die twee het "
   "volledig eens zijn.\n\n"
   "Pinnacle was via mijn prijsleverancier beschikbaar voor alle zevenenveertig doorgerekende "
   "wedstrijden, en dat is de vergelijking waarop de eerste bevinding rust.\n\n"
   "Understat heb ik niet opnieuw opgevraagd: die gaf op maandag en dinsdag tot op de byte "
   "dezelfde foutpagina, en onder de meetstand is hij geen invoer.\n\n"
   "De statistiekensleutel waar u in september niet aan wilde beginnen, is er nog steeds niet. "
   "Dat is uw besluit van 27 september en geen gat; het staat hier als boekhouding."
 ),

 "artifact": "https://claude.ai/artifact/AMuUM6mKE59yhnVCUcUTsE",
 "dagrapport_markdown": "https://github.com/aistref/football/blob/main/runs/2026-12-12-run-a.dagrapport.md"
}

json.dump(prose, open("runs/2026-12-12-run-a.prose.json", "w"), indent=1, ensure_ascii=False)
print("geschreven: runs/2026-12-12-run-a.prose.json")
