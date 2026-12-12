# -*- coding: utf-8 -*-
"""runs/2026-12-12-run-a.prose.json — herschreven 12 dec 2026 naar de nieuwe lengtenorm.

De eerste versie van vandaag stond op 3843 woorden over zeven secties, 38 em-dashes en 19
vetgedrukte stukken. Dat is de nulmeting waarop `prosecheck.SECTIE_NORM` en `TOTAAL_NORM` zijn
geschreven. Deze versie houdt dezelfde waarnemingen en dezelfde voorbehouden, met minder woorden
eromheen: geschrapt is de TOELICHTING, niet de meting.
"""
import json

prose = {
 "_doc": [
   "Alleen de tekst die een mens moet schrijven (§6c). Bets, dekkingstabel, logboekstand,",
   "dagranglijsten en de 'Net niet'-tabel komen uit picks.jsonl en data/run-state/.",
   "Lengtenorm: prosecheck.SECTIE_NORM (§6c, 'Minder tekst', vanaf 13 dec 2026)."
 ],
 "started": "03:09 CET (zaterdag), afgerond 03:38. Looptijd 29 minuten, één sessie.",
 "truncated": "0",
 "coverage_labels": {
   "GEANALYSEERD": "doorgerekend",
   "GEEN WEDSTRIJD": "speelt vandaag niet",
   "BUITEN DATADEKKING": "geen bruikbare cijfers",
   "AFGEKAPT": "buiten het dagbudget gevallen",
   "BUITEN DE RUNLIJST": "wordt gespeeld, maar staat vandaag niet op mijn lijst"
 },

 # 170 woorden
 "verdict": (
   "**Donderdag en vrijdag heb ik niet gedraaid.** Run A en Run B op beide dagen niet: geen "
   "rapport, geen voortgangsbestand, dus niet half afgebroken maar helemaal niet begonnen. Het "
   "vorige rapport is van woensdag. Waaróm kan ik niet zien, en inhalen kan niet: de koersen van "
   "die dagen zijn weg. Wat u kunt doen staat onderaan.\n\n"
   "Vandaag draaide wel. Meetstand, dus nul bets: uw besluit van 6 december, geen storing. Ik "
   "reken door, publiceer niets, en laat van de sterkste regels de slotkoers ophalen.\n\n"
   "De ruimste dag tot nu toe: 50 wedstrijden in het inzetvenster, 47 doorgerekend, 608 manieren "
   "om te wedden doorgerekend, en **twaalf regels boven mijn grens van twaalf "
   "procent voordeel**. De vorige vier dagen gaven nul, één, één en nul. Niet omdat ik soepeler "
   "ben geworden, maar omdat het vijftig wedstrijden waren in plaats van acht tot zeventien. De "
   "vijf sterkste krijgen morgen een slotkoers.\n\n"
   "Van die twaalf wijkt er geen enkele minder dan twaalf procent van Pinnacle af. Dat is de "
   "eerste bevinding hieronder."
 ),

 # 100 woorden
 "settled_note": (
   "Eén regel stond open, van woensdag. **Andorra CF – Mallorca werd 1–0, dus 'Andorra verliest "
   "niet' tegen 1,87 is gewonnen.**\n\n"
   "Hij won om de goede reden: ik verwachtte een krappe thuiszege en kreeg er een. Andorra had "
   "twintig schoten tegen vijf, dus 1–0 was eerder te weinig dan te veel.\n\n"
   "Mijn tweede rekenmethode was fel tegen: elf procent nadeel waar de eerste veertien procent "
   "voordeel zag. In het normale regime was hij daarop tegengehouden, en hij won.\n\n"
   "De slotkoers is niet gelukt: mijn prijsbron had bij de aftrap geen lijn voor deze markt. De "
   "meetreeks blijft op twee slotkoersen staan, beide negen procent ongunstig."
 ),

 # 130 woorden
 "coverage_notes": {
   "_intro": (
     "**Vijftig wedstrijden, en mijn twee kalenders zijn het voor het eerst volledig eens:** "
     "beide vijftig, alle vijftig gekoppeld. Woensdag miste de een er nog één.\n\n"
     "Dat lukte pas na zes clubnamen met de hand te koppelen. Vier om de kalenders te laten "
     "kloppen (BetExplorer schrijft 'Waregem' en 'Erzurumspor' waar mijn prijsbron de langere naam "
     "gebruikt) en twee om wedstrijden te kunnen doorrekenen: mijn cijferbron noemt PSG 'Paris SG'. "
     "Zonder die stappen lijken er wedstrijden te ontbreken, zonder melding. Alle "
     "zes staan vast.\n\n"
     "De drie Poolse wedstrijden vielen af: voor Polen geeft mijn gratis cijferbron geen "
     "schotendata, en daarop rekent de meetstand. Prijzen heb ik er dus niet voor gekocht.\n\n"
     "Geen Europese ronde deze keer, wat gunstig is: de vorige twee vielen volledig buiten de "
     "meting. Zes bekers staan tot 1 januari buiten mijn lijst (uw besluit van november)."
   )
 },

 "finding": [
   # 195 woorden
   {
     "title": "Mijn twaalf regels van vandaag wijken allemaal twaalf tot twintig procent van Pinnacle af",
     "paragraphs": [
       "Pinnacle rekent drie tot vijf procent marge waar de rest zes tot tien rekent, dus zijn prijs "
       "is het beste publieke oordeel dat er is. Ik gebruik hem alleen om mezelf aan te toetsen, "
       "nooit in mijn eigen berekening.",
       "Over alle zevenenveertig wedstrijden houd ik me redelijk: bij drieëntwintig zit mijn "
       "thuiskans binnen zes procent van de zijne. Van de twaalf die mijn grens halen, geen "
       "enkele binnen twaalf procent: de middelste wijkt vijftien af, de verste twintig. Bij "
       "Fulham – Brentford geef ik Fulham vijftig procent en Pinnacle dertig.",
       "Het mechanisme is rekenkundig. Mijn voordeel is het verschil tussen mijn kans en de prijs, "
       "dus een regel komt alleen boven twaalf procent uit als ik hard van de markt afwijk. Hoe "
       "hoger die grens, hoe sterker ik selecteer op onenigheid met de scherpste partij. Dat ik "
       "het beter weet moet dan blijken, en het blijkt niet: over 565 echte weddenschappen is "
       "mijn kansschatting slechter gekalibreerd dan die van de markt.",
       "Dit verklaart de ongunstige slotkoers die de doorrekening van 6 december voorspelde. Ik "
       "verander niets: acht gemarkeerde regels van de dertig die nodig zijn."
     ]
   },
   # 165 woorden
   {
     "title": "Mijn vormcontroles lezen weer na tien dagen blind, en de scheefstand zit in het kiezen",
     "paragraphs": [
       "Drie controles kijken niet wie er won maar hoe de uitslag eruitzag: vielen er zoveel "
       "doelpunten als ik verwachtte. Ze stonden sinds 2 december op nul, omdat ze de uitslagen elke "
       "keer opnieuw bij de bron ophaalden die dicht zit. Er was niets kwijt; de uitslagen stonden "
       "alleen nergens opgeslagen.",
       "Ik heb vannacht 2028 van de 2834 eindstanden uit de gratis bron gehaald en bij de "
       "berekeningen opgeslagen, alleen aanvullend, zodat eerdere metingen niet veranderen. 806 "
       "blijven weg, grotendeels competities die die bron niet dekt. Voortaan zijn deze controles "
       "niet meer afhankelijk van een bron die kan omvallen.",
       "**Wat ze zeggen: mijn model staat recht, mijn keuzes niet.** Over alle 2028 wedstrijden "
       "verwachtte ik 3,035 doelpunten en het werden er 3,028. Maar in de 153 wedstrijden waar ik "
       "werkelijk op weinig doelpunten wedde, verwachtte ik 2,77 en vielen er 3,31: een halve goal "
       "meer, te groot voor toeval.",
       "Juist waar ik 'weinig doelpunten' aantrekkelijk vond, zat ik te laag. De rem die ik daar "
       "sinds oktober op heb, blijft dus staan. Vandaag haalde nul van de 212 doelpuntenmarkten "
       "mijn grens."
     ]
   }
 ],

 "bets": {},

 # 190 woorden
 "next_best": (
   "Ik publiceer niets, dus er valt niets buiten een lijst. De rangschikking staat nergens anders "
   "op deze pagina, dus hier is ze. De eerste vijf krijgen een slotkoers; de rest niet, en dat is "
   "budget en geen afwijzing.\n\n"
   "**Met slotkoers:** Eyüpspor +2,5 tegen Galatasaray 1,76 · Fulham wint of gelijk 1,74 · Köln "
   "wint of gelijk tegen Leipzig 2,07 · Paris FC +1,5 bij PSG 1,77 · Málaga +2,5 2,02.\n\n"
   "**Zonder slotkoers:** Fortuna Sittard +0,75 bij Utrecht 2,03 · Lens verliest niet bij Nice "
   "2,21 · Lecce 2,80 · Millwall +1,25 bij Wolverhampton 1,83 · Go Ahead Eagles +1 bij Heerenveen "
   "1,86 · Rio Ave verliest niet 1,83 · Le Havre 2,94.\n\n"
   "Negen van de twaalf spelen de mindere ploeg of een handicap daarop; daar heb ik normaal een "
   "rem op. En mijn tweede rekenmethode is het op zeven van de twaalf oneens met de eerste. Beide "
   "zijn metingen, geen aanbevelingen. Onder de grens bleef St Mirren +1 bij Dundee United het "
   "sterkst.\n\n"
   "*De grote tabel verderop toont per wedstrijd de hoogst scorende mogelijkheid, niet altijd "
   "dezelfde als hierboven. Waar geen afwijzingsreden staat, is het een van deze twaalf.*"
 ),

 "todo": [
   # 80 woorden
   {
     "title": "Run A en Run B hebben 10 en 11 december niet gedraaid",
     "owner": "u",
     "action": ("Kijk of de geplande taak nog in de scheduler staat, en op welke tijden hij deze "
                "week is afgegaan."),
     "detail": ("Vier runs gemist: geen voortgangsbestand voor Run A en Run B op beide dagen. "
                "Inhalen kan niet: een slotkoers hoort vóór de aftrap. Het kost de "
                "meetreeks tien van de dertig regels die ze nodig heeft. Omdat elke run u één "
                "bericht stuurt, is uitblijvende post het enige signaal.")
   },
   # 75 woorden
   {
     "title": "Mijn integriteitscontrole geeft een valse foutmelding zolang de meetstand loopt",
     "owner": "ik",
     "action": "Niets. Ik heb de oorzaak gevonden en opgeschreven.",
     "detail": ("De controle meldt dat mijn kalibratiecorrectie is blijven liggen. Onjuist: ik heb "
                "vannacht 102 waarnemingen afgewikkeld en het getal bewoog niet. Die correctie "
                "rekent met het gemiddelde van twee rekenmethodes, en onder de meetstand draait er "
                "één. 501 van de ruim tienduizend waarnemingen missen dat gemiddelde, dus het "
                "getal kan niet vooruit zolang dit het regime is.")
   },
   # 70 woorden
   {
     "title": "Fotmob doet de elfde dag niet open",
     "owner": "ik",
     "action": ("Niets. Ik meet het elke run en meld het zodra de bron terugkomt; ik ga dan niet "
                "stil terug naar publiceren maar wacht op uw woord."),
     "detail": ("Elfde dag code 401, vandaag opnieuw zelf nagetrokken. Geen xG, geen opstellingen, "
                "geen blessures, geen uitslagen uit die bron. Of er een betaalde cijferbron moet "
                "komen, is op 6 december meegewogen toen u voor meten koos, dus die vraag stel ik "
                "niet opnieuw.")
   }
 ],

 # 100 woorden
 "sources": (
   "Fotmob gaf opnieuw code 401, elfde dag, vannacht zelf nagetrokken op twee adressen.\n\n"
   "**football-data.co.uk is bijgetrokken tot woensdag** en deed daardoor drie klussen gratis: de "
   "openstaande regel afgerekend, 102 van 147 kalibratiewaarnemingen gevuld waar het normale "
   "script er nul kon, en de 2028 eindstanden van de tweede bevinding. Op 2 december kostte dat "
   "werk nog betaalde opvragingen. Die bron mist schotendata voor Polen, de FA Cup en de Keuken "
   "Kampioen Divisie.\n\n"
   "Mijn prijsleverancier: zestien kalenderopvragingen gratis, elf prijsopvragingen van drie "
   "credits, één voor de slotkoers. Totaal 34, nog 9.236 over.\n\n"
   "BetExplorer gaf alle zestien pagina's gevuld, Pinnacle alle zevenenveertig wedstrijden. "
   "Understat heb ik niet opgevraagd: twee dagen dezelfde foutpagina."
 ),

 "artifact": "https://claude.ai/artifact/AMuUM6mKE59yhnVCUcUTsE",
 "dagrapport_markdown": "https://github.com/aistref/football/blob/main/runs/2026-12-12-run-a.dagrapport.md"
}

json.dump(prose, open("runs/2026-12-12-run-a.prose.json", "w"), indent=1, ensure_ascii=False)
print("geschreven: runs/2026-12-12-run-a.prose.json")
