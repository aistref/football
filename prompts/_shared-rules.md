# Gedeelde analyseregels — Run A, Run B & Run C

Deze regels gelden voor **elke** run. Run C (interlandvoetbal) wijkt op één punt af: zijn
tier-regel vervangt §4 "Promovendi" en §4 "Kruis-grens", omdat landenteams geen competitie
hebben om ze op te normaliseren. Zie `prompts/run-c.md`; al het overige hieronder geldt daar
onverkort. Wijzig ze hier in de repo, niet in de scheduler.
De scheduler-prompt is met opzet kort en verwijst naar dit bestand, zodat je regels kunt
aanpassen zonder de geplande taak aan te raken.

---

## 0. Vaste parameters

| Parameter | Waarde | Waarom |
|---|---|---|
| `MAX_DEEP_ANALYSES` | **40** (ma–do) / **55** (vr–zo) | Harde cap, en het is een **tijds**grens en geen creditgrens — dat onderscheid is op 5 sep 2026 expliciet gemaakt omdat het makkelijk andersom gelezen wordt. Spreads, totals en h2h rekenen per **competitie** af, dus twintig duels extra binnen al opgehaalde competities kost daarvoor 0 credits (alleen BTTS rekent per duel, 1 credit). Wat de grens wél is: **de rapporten moeten om 06:30 klaar staan**, want de gebruiker zet tussen 07:00 en 08:00 in. Verhoogd van 30/35 op 5 sep 2026 nadat bleek dat de afkapping proportioneel kost: de betkans is vlak over de hele rangorde (29.1% op plek 1–10 tegen 30.0% op plek 31–35), dus een afgekapt duel is niet slechter maar gewoon weg. Op 5 sep kostte dat 44 duels over beide runs. Gebruik `ranking.max_deep_analyses(date.today())`. Elke run legt sinds die datum zijn looptijd vast in `data/run-state/` onder `duur`; past 55 niet vóór 06:30, dan is dat met cijfers te zien in plaats van te raden. |
| `MAX_SHORTLIST` | **2** (ma–do) · **3** (vr) · **5** (za) · **4** (zo) | **Gewijzigd op 18 nov 2026, op besluit van de gebruiker, voor Run A, B én C**; bindt vanaf **19 nov 2026** (`ranking.SHORTLIST_BINDS_FROM`). Was 3 op ma–do en 5 op vr–zo. Aanleiding is de bevinding van Run A van 18 november: de reeks `lijstlengte` haalde die dag voor het eerst de ~30 afgewikkelde gevallen die §6d eist en stond op +20,8% over 30 bets — en de gebruiker heeft de lijst daarop **korter** gemaakt in plaats van langer. Gebruik **altijd** `ranking.max_shortlist(DAY)` en geef de rundag mee: `weekday() >= 4` is sinds deze wijziging geen geldige lezing meer, want de zondag splitst van de zaterdag. De oude tabel staat in `ranking.SHORTLIST_LEGACY`, zodat een herberekening van een eerdere rundag dezelfde lijst geeft als die dag zelf gaf. **`MAX_DEEP_ANALYSES`, de drempels en `MAX_LIGHT_IN_SHORTLIST` veranderen hier niet door** — alleen het aantal regels dat gepubliceerd wordt. Bij **100** afgewikkelde `lijstlengte`-gevallen kijkt de gebruiker opnieuw; zie §5b. |
| `EDGE_THRESHOLD_FULL` | **8.0 procentpunt** | Verhoogd van 3.0 op 31 aug 2026, op verzoek van de gebruiker, en dit keer op **uitkomsten** gemeten in plaats van beredeneerd. Zie "Waarom de drempel op 8 staat" hieronder. |
| `EDGE_THRESHOLD_LIGHT` | **16.0 procentpunt** | Zwakkere data eist een grotere marge: exact tweemaal `EDGE_THRESHOLD_FULL`. Die verhouding is geen keuze maar een afhankelijkheid — `model.DATA_WEIGHT` leidt het LIGHT-gewicht van 0.5 in `selection_score` er rechtstreeks uit af (§1a). Verander de een niet zonder de ander. |
| `MAX_LIGHT_IN_SHORTLIST` | **2** (Run A en B) · **geen** (Run C) | Voorkomt dat de topselectie volloopt met zwak onderbouwde bets. **Geldt niet voor Run C** — daar is alle data per ontwerp LIGHT en werkte de grens als een vast plafond van twee bets per dag; op 24 sep 2026 door de gebruiker geschrapt. `scripts/toplist.py` slaat hem over bij `run == "C"`. |
| `MIN_ODDS` / `MAX_ODDS` | **1.30** / **6.00** | Buiten deze band is de kansschatting te onnauwkeurig om edge zinvol te noemen. |
| `SETTLE_AFTER_HOURS` | **vervallen** | Vervangen op 3 sep 2026 door de statusregel hieronder. Stond van de eerste commit tot die datum op 12 uur na de **aftrap**, zonder onderbouwing. |
| `SETTLE_FALLBACK_HOURS` | **2.0** | Alleen de terugval als de bron geen status geeft. `scripts/settling.FALLBACK_HOURS`. |
| `XG_WEIGHT` | **0.80** | Hoe zwaar de xG-methode weegt in `my_prob` tegenover de splitsmethode. Was tot 5 sep 2026 impliciet 0.50 (ongewogen gemiddelde), en dat was nooit ergens op gebaseerd. Op **uitslagen** gemeten over 392 afgerekende gevallen; zie §1f. De curve is vlak tussen 0.7 en 1.0 — niet op fijnregelen. `scripts/model.XG_WEIGHT`. |
| `CREDIBILITY_K` | **8** | Na hoeveel duels het lopende seizoen even zwaar weegt als het hele vorige. Op 5 sep 2026 op verzoek van de gebruiker van 16 naar 8 gezet: sneller meebewegen, tegen 13% van de gemeten blendwinst. Zie §4. `scripts/model.CREDIBILITY_K`. |
| `UNDERDOG_FLOOR` | **0.35** | Onder deze marktkans gaat poort 8 dicht op de underdog-kant; daarboven staat hij open. Verving op 5 sep 2026 de zware versie die élke underdog blokkeerde. **Poort 8 heeft van 25 t/m 30 sep 2026 stilgestaan en bindt weer vanaf 1 okt 2026**, op verzoek van de gebruiker: de herijking waarop het vervallen was verantwoord, bleek de identiteit te zijn. Het venster staat in `scripts/sides.LAPSED_FROM` / `LAPSED_UNTIL` en blijft daar, zodat een herberekening van die zes dagen hetzelfde antwoord geeft als toen. Zie §1e. `scripts/sides.UNDERDOG_FLOOR`. |
| `EXCHANGE_COMMISSION` | **2%** | Commissie over de nettowinst bij een beurs (Betfair, Matchbook). Op 5 sep 2026 stond de beste 1X2-prijs in 61% van de gevallen bij een beurs, dus dit is geen randgeval: reken elke koers door `oddsapi.net_price` voordat je er edge op meet. `scripts/oddsapi.EXCHANGE_COMMISSION`. |
| `MIN_OBSERVATIONS` | **150** | Onder dit aantal afgerekende gevallen wordt `my_prob` niet herijkt en gaat hij ongewijzigd door. Zie §1g. `scripts/recalibrate.MIN_OBSERVATIONS`. |
| `SHRINK` | **1.00** | Hoeveel de xG-verhouding van een ploeg naar het competitiegemiddelde wordt getrokken; 1.00 is géén regressie. Op 19 sep 2026 van 0.80 hierheen, op **uitkomsten** gemeten over de 782 wedstrijden die de routine zelf heeft doorgerekend. Regressie maakt ploegen onderling gelijker, en dat geeft de zwakkere ploeg meer kans dan hij verdient — de rekenkundige oorzaak onder §1e. Zie §6e, "De `shrink`-vraag". `scripts/model.DEFAULT_SHRINK`. |
| `LEVEL_SCALE` | **1.032**, bindt vanaf **3 nov 2026** | Met hoeveel de lambdas van de **xG-methode** worden opgeschroefd: 3,2% meer verwachte doelpunten, symmetrisch op beide kanten. Ingevoerd op 2 nov 2026 **op besluit van de gebruiker**, op de meting die §6g zelf voorschreef (`gridfit.py measure` op 1147 homogene duels: het model verwacht +0,100 doelpunt per duel te weinig, z = +1,93, en deze knop brengt de fout op `P(Under 2.5)` van −2,35 naar −0,31 pp). **Hij haalt de lat van deze repo niet** — t = +0,94, beter in 47% van de wedstrijden, en zijn teken draait om op de onafhankelijke 803 duels van vóór de shrink-overstap. Dat staat er met opzet bij: het is een keuze over risicobereidheid en die hoort bij de gebruiker, net als bij `selection_score` (§1a) en poort 8 (§1e). Raakt **alleen** de xG-methode, niet de splitsmethode; werkt dus voor 80% door in `my_prob`. Geef `today` mee met de rundag. Zie §6g, "Het besluit van 2 november", en `scripts/model.level_scale`. |

### Wanneer een pick afwikkelbaar is (herzien 3 sep 2026, op verzoek van de gebruiker)

**Een wedstrijd is afwikkelbaar zodra de bron hem als afgelopen meldt**, niet zodra er een aantal uur
sinds de aftrap verstreken is:

```python
from scripts.settling import DayIndex, settleable
index = DayIndex()                      # één Fotmob-verzoek per kalenderdag
ok, reden = settleable(pick, index)     # `finished` van de bron; klok alleen als terugval
```

`scripts/ledger.py open` en `scripts/shadow.py open` doen dit allebei, uit **dezelfde** module — zie
hieronder waarom dat laatste geen detail is. Geeft de bron niets terug (geen netwerk, wedstrijd niet
gevonden, veld ontbreekt), dan valt de regel terug op `SETTLE_FALLBACK_HOURS` = 2 uur na de aftrap.
Twee uur is de speelduur inclusief rust en blessuretijd, en die terugval is met opzet krap: hij geldt
alleen wanneer er géén status te krijgen was, en anders wacht een run opnieuw een hele dag.

Wat de oude regel fout deed, en waarom een tussenwaarde als "6 uur na het fluitsignaal" het probleem
niet oplost:

1. **De 12 was nooit onderbouwd.** Hij stond in de eerste commit van de repo en deze tabel gaf alleen
   een beschrijving, geen reden — anders dan `EDGE_THRESHOLD_FULL`, waar hierboven een halve pagina
   staat waarop de 8 gemeten is. Er was dus geen antwoord op "waarom 12 en niet 8".
2. **Hij mat vanaf de aftrap.** Een wedstrijd duurt met rust en blessuretijd ongeveer twee uur, dus de
   feitelijke marge ná het laatste fluitsignaal was ~10 uur.
3. **Hij viel systematisch verkeerd uit.** Run A draait rond 04:10 en avondwedstrijden trappen af
   tussen 20:00 en 21:00 CEST; die staan dan op 7 à 8 uur, vielen dus **élke keer** net buiten de
   grens, en werden pas door de vólgende run afgewikkeld — na ~24 uur in plaats van na 12. Gemeten
   over de eerste 246 afgewikkelde picks: mediaan 9,7 uur, met een kwart in de staart van 12 tot
   18 uur. Dat is precies die groep.
4. **`shadow.py` had helemaal geen filter.** De docstring adverteerde `--hours 12`, maar `cmd_open`
   filterde alleen op `result == pending` en die vlag bestond niet eens. Daardoor rekende de routine
   de afgewezen kandidaten van een wedstrijd wél af en de gespeelde bet van diezelfde wedstrijd niet.
   Op 2 sep 2026 leverde dat een runrapport op waarin stond wat de tegengehouden kandidaten deden en
   niet wat de bets deden. Dat is de reden dat de regel nu in één module staat in plaats van twee keer
   los: zolang beide scripts hun eigen versie hebben, lopen ze uiteen.

Wat de marge moest voorkomen blijft gelden — een uitslag noteren van een duel dat is uitgesteld,
gestaakt of waar nog verlenging loopt — maar `finished` is dáár het directe antwoord op, waar een klok
er een schatting van was. Een klok van zes uur na het fluitsignaal zou punten 1 en 3 verzachten en
punt 4 helemaal niet raken.

**Dit verandert niet wélke stand je gebruikt.** `status.scoreStr` is de **eind**stand, inclusief
verlenging en strafschoppen; §6d eist afrekenen op de stand na 90 minuten. `finished` zegt alleen
wanneer je mág afwikkelen. Zoek bij een knock-outduel dus nog steeds de doelpuntminuten op — op
3 sep 2026 was Sassuolo – Frosinone (Coppa Italia) na 90 minuten 1–1 en ging Sassuolo op strafschoppen
door; de schaduwpick op "Frosinone of gelijk" is daarom **gewonnen**, niet verloren.

### Waarom de drempel op 8 staat (31 aug 2026)

Van 8 t/m 31 aug stond `EDGE_THRESHOLD_FULL` op 3.0, met als motivering "onder deze grens is de
schatting niet te onderscheiden van modelruis". Dat was een redenering, geen meting. Inmiddels
liggen er 179 beslist afgewikkelde picks, en die zeggen iets anders:

| geclaimde edge | picks | hit rate | ROI |
|---|---|---|---|
| 3–5 pp | 33 | 42.4% | **−7.6%** |
| 5–8 pp | 59 | 37.3% | **−14.3%** |
| 8–12 pp | 47 | 48.9% | +4.5% |
| 12–20 pp | 36 | 52.8% | +7.4% |

Cumulatief, alleen `FULL` (n=156): bij drempel 3 is de ROI −5.4%, bij 5 −4.8%, bij **6 −8.4%**,
bij 7 −4.6%, en pas bij **8.0 draait het teken om** (+0.6%), daarna +3.5% (9) en +10.6% (10).

Twee dingen die daaruit volgen en die je niet moet vergeten als je hieraan komt te sleutelen:

1. **Een tussenwaarde is het slechtste van twee werelden.** Bij de bespreking op 31 aug was 6 het
   eerste voorstel, als voorzichtige stap. De meting wees dat af: bij 6 verlies je een derde van je
   bets én blijf je op −8.4% staan. De keuze is er dus een tussen 3 (veel bets, structureel verlies)
   en 8 (ongeveer de helft minder bets, rond break-even) — niet een schuifregelaar waar elk punt
   ertussen een beetje helpt.
2. **Dit is in-sample gekozen en dat is een echt bezwaar.** De grens is bepaald op dezelfde 179
   waarnemingen waarop hij hierboven wordt verantwoord; precies de fout waar §6d voor waarschuwt.
   Wat het meer maakt dan één anekdote: het teken is consistent over vier aaneengesloten banden,
   en het gaat om alle picks samen en niet om één poort of één markt. Wat het minder maakt: bij
   drempel 12 zakt de ROI weer naar +1.4% (n=29), en die niet-monotone staart is ruis. Behandel 8
   dus als "de eerste waarde waarbij het teken omslaat", niet als een optimum — en herzie hem op
   uitkomsten, niet op een nieuwe redenering.

**`EDGE_THRESHOLD_LIGHT` is niet gefit.** Er zijn maar 23 afgewikkelde LIGHT-picks; boven drempel 12
zijn het er nog 11, 8, 4 en 3, en dan meet je niets meer. De 16.0 volgt daarom uitsluitend uit de
2:1-verhouding waar `model.DATA_WEIGHT` van afhangt. Gevolg: LIGHT-bets worden zeldzaam. Dat is
aanvaard omdat LIGHT per definitie de categorie met de dunste onderbouwing is, maar het is een
gevolg van een afhankelijkheid en niet van een meting — noteer het als zodanig als de LIGHT-reeks
ooit groot genoeg wordt om er wél iets over te zeggen.

---

## 1. Selectie: **0 of 1** bet per wedstrijd

> Dit vervangt de oude regel "exact één beste valuebet per wedstrijd".

Per geanalyseerde wedstrijd geldt precies één van twee uitkomsten:

- **BET** — er is één markt/selectie die alle poorten hieronder passeert.
- **GEEN BET** — met een reden in één regel. Dit is een volwaardige, correcte uitkomst.

**Draai altijd beide methodes**, weeg ze, en herijk het resultaat op uitslagen:

```python
from scripts.model import combine_probs
from scripts.recalibrate import load_fit, apply

fit     = load_fit()                      # één keer per run, leest picks.jsonl + shadow.jsonl
p_xg    = analyze_match(...)              # op xG, genormaliseerd op de competitie
p_split = analyze_match_from_splits(..., league=league)   # LET OP: league meegeven, zie §1d
my_raw  = combine_probs(p_xg, p_split)    # 0.80 op xG, 0.20 op de splits — zie §1f
my_prob = apply(my_raw, fit)              # herijking op uitslagen — zie §1g
edge_pp = (my_prob - 1 / odds) * 100
```

**Beide stappen zijn nieuw op 5 sep 2026 en allebei op uitkomsten gemeten.** Tot die datum was
`my_prob` het ongewogen gemiddelde van de twee methodes, ongecorrigeerd. Noteer in de pick zowel
`my_raw` als `my_prob`, zodat achteraf te zien is wat de herijking heeft gedaan.

Een bet mag alleen gepubliceerd worden als **alle** voorwaarden gelden:

1. ~~`edge_pp ≥ EDGE_THRESHOLD_FULL`~~ — **deze poort is op 20 sep 2026 verplaatst naar §5b.** De
   drempel snijdt sindsdien aan het eind van de dag, in de rangorde over alle wedstrijden, en niet
   per selectie vooraf. Hij wordt nog steeds gemeten op de **gewogen en herijkte** `my_prob`, niet
   op één van de twee methodes afzonderlijk en niet op `my_raw`; wat verandert is wanneer hij
   bindt. De overige zeven voorwaarden hieronder blijven gewoon poorten;
2. `MIN_ODDS ≤ odds ≤ MAX_ODDS`;
3. de anti-circulariteitsregel (§2) is voldaan;
4. `data_tier ≠ NONE`;
5. **de twee methodes spreken elkaar niet tegen.** Beide moeten de markt dezelfde kant op
   verslaan: `p_xg > 1/odds` **én** `p_split > 1/odds`. Zakt één van de twee onder de
   marktkans, dan wijzen ze tegengesteld en gaat de bet eruit met reden "data conflicterend";
6. **de edge draait niet om bij een andere parameterkeuze:**
   `robustness_check(...).min_edge > 0` over het hele (shrink, rho)-grid;
7. **de context spreekt de bet niet tegen** (§1c): `context.check(ctx, side).passed`;
8. **de selectie staat niet op een underdog-kant die de markt onder `UNDERDOG_FLOOR` zet** (§1e):
   `sides.check(side, odds_1x2, today=DAY).passed`. Deze poort heeft van 25 t/m 30 sep 2026
   stilgestaan en **bindt weer vanaf 1 okt 2026**; geef `today` mee met de rundag, zodat een
   herberekening van die zes dagen niet stil over een andere poort gaat dan er toen stond.
9. **een Under op `FULL`-data haalt de verzwaarde lat** (§1h):
   `unders.check(market, selection, edge_pp, tier, today=DAY).passed`. Een Over/Under op de
   **Under**-kant met `data_tier = FULL` moet `unders.UNDER_EXTRA` = 2,0 procentpunt bovenop de
   drempel van §0 halen, dus 10,0 in plaats van 8,0. Toegevoegd 11 okt 2026 omdat die kant
   meetbaar scheef staat (§6g); hij **bindt vanaf 12 okt 2026** (`unders.BINDS_FROM`), geef
   `today` mee met de rundag. Raakt `LIGHT` niet, raakt BTTS niet en raakt de Over-kant niet —
   zie §1h voor waarom dat drie afzonderlijke besluiten zijn en geen vergeetachtigheid.

### Poort 7 — contextfactoren (toegevoegd 23 aug 2026, op aanwijzing van de gebruiker)

Tot deze datum rekende de routine uitsluitend met xG en doelpuntensplits van vórig seizoen. Alles
wat een mens als eerste noemt — blessures, schorsingen, vorm, een zware midweekse wedstrijd — zat
niet in `my_prob` en werd nergens vastgelegd, terwijl §4 die factoren nadrukkelijk als geldige
categorie-1-input noemt. De code deed er niets mee.

Dat gat wijst één kant op. Ontbrekende context is gemiddeld slecht nieuws voor de ploeg die het
treft, en de routine zette structureel op de zwakkere ploeg: **89% van alle picks die een ploeg
speelden, speelde de zwakkere kant**, met een ROI van −29.7% tegen −14.4% voor de markten zonder
kant (O/U, BTTS). Juist bij een zwakke ploeg hakt een uitgevallen spits of een Europese
uitwedstrijd op woensdag er het hardst in.

```python
from scripts import context
ctx = context.fetch_match_context(match_id, kickoff_utc)   # Fotmob, geen credits
gate = context.check(ctx, side)                            # side: "home" | "away" | None
```

De poort is met opzet **asymmetrisch en grof**:

- Hij houdt alleen tegen; hij laat nooit iets extra's door en stelt `my_prob` niet bij. Er is geen
  enkele meting die zegt hoeveel procentpunt een geblesseerde middenvelder waard is, en zo'n getal
  verzinnen is precies wat §2 en §4 verbieden.
- Bij `side = None` (Over/Under, BTTS, gelijkspel) staat hij altijd open: er is geen kant om te
  benadelen, en in welke richting context een *totaal* verschuift is zonder meting niet te zeggen.
- Ontbrekende data laat de poort open. Een meting die er niet is, is geen bewijs van een probleem.

**Derde controle: wordt er wel gespeeld waar je denkt?** `context.check_venue` vergelijkt het
stadion van de wedstrijd met het eigen stadion van de genoteerde thuisploeg (beide uit Fotmob) en
zet `relocated` als die verschillen. Aanleiding, 23 aug 2026: Rennes – PSG was in werkelijkheid
**PSG's thuiswedstrijd**, verplaatst naar Roazhon Park omdat de mat van het Parc des Princes na de
hittegolven onbespeelbaar was. Thuisvoordeel is de aanname waar het model het zwaarst op leunt, en
een verplaatsing raakt hem rechtstreeks.

Let op wat deze controle wél en niet vangt. Op 23 aug sloeg hij **niet** aan, en terecht: Fotmob,
BetExplorer en The Odds API hadden de omwisseling alle drie al verwerkt en noteerden Rennes als
thuisploeg in Roazhon Park — wat feitelijk klopt. Wat geen enkele van die bronnen laat zien, is dat
het oorspronkelijk PSG's thuiswedstrijd was. Dat is **nieuws, geen data**, en een geplande run heeft
geen nieuwsbron. De controle vangt dus het geval waarin een ploeg buiten de eigen deur speelt zonder
dat de bronnen dat verwerken; hij vangt niet dat een fixture van eigenaar is gewisseld. Zet
`relocated` en de stadionnaam altijd in `data/run-state/`, en noem een verplaatsing in het
runrapport — ook als de poort opengaat.

Twee criteria, allebei **voorlopig** — ze zijn niet gefit, want er is nog geen enkele afgerekende
bet mét contextdata:

| Criterium | Drempel | Bron |
|---|---|---|
| blessures/schorsingen | de gespeelde kant mist ≥ 10 procentpunt méér selectiewaarde dan de tegenstander | `lineup.*.unavailable` + `totalStarterMarketValue` |
| rust | de gespeelde kant heeft ≤ 4 dagen rust én ≥ 2 dagen minder dan de tegenstander | data uit `matchFacts.teamForm` |

Marktwaarde is een grove maat voor hoe belangrijk een speler is, maar het is de enige die Fotmob
per uitvaller meegeeft, en hij onderscheidt in elk geval een eerste spits van een derde keeper.
**Leg de volledige context van élke wedstrijd waarvoor je haar hebt opgehaald vast in
`data/run-state/`** — dus ook als de poort opengaat, én ook als het duel door `MAX_DEEP_ANALYSES` is
afgekapt. Dat laatste is nieuw op 5 sep 2026 en het is de kern van de meting hieronder: Stage 4 eist
toch al dat de context vóór de afkapping wordt opgehaald, dus die duels kosten niets extra en ze
verdrievoudigen de steekproef.

Draai daarna, elke run:

```bash
python3 scripts/ctxlog.py collect --run <a|b> --date YYYY-MM-DD
python3 scripts/ctxlog.py settle
python3 scripts/ctxlog.py stats        # in het runrapport
```

#### De bijstelling is geprobeerd te meten en er is niets gevonden (5 sep 2026)

Op verzoek van de gebruiker is nagegaan of poort 7 van een **rem** een **bijstelling** kon worden —
of ontbrekende spelers voorspellen waar het model naast zit. Gemeten op 147 wedstrijden met een
contextblok, een marktkans én een uitslag, tegen **uitkomsten** en niet tegen de markt:

| | r | t | helling |
|---|---|---|---|
| fout van het model tegen het beschikbaarheidsverschil | −0.007 | −0.08 | −2.2 pp per eenheid |
| fout van de markt tegen hetzelfde verschil | −0.028 | −0.34 | −9.1 pp per eenheid |

**Niets.** Het teken wijst de verwachte kant op maar het effect is over het hele waargenomen bereik
1.5 procentpunt, en dat blijft zo in elke variant: zonder uitschieters, alleen wedstrijden waarin
iemand ontbreekt, en ook op doelpunten in plaats van op de uitslag.

**Lees dat niet als "blessures doen er niet toe".** Met 147 wedstrijden was alleen een effect van
~54 pp per eenheid aantoonbaar geweest, en zo groot is het zeker niet. Wat er nodig is:

| effect (pp per eenheid) | wedstrijden nodig |
|---|---|
| 30 | ~475 |
| 20 | ~1.070 |
| 15 | ~1.900 |
| 10 | ~4.270 |

Bij tien bruikbare wedstrijden per dag duurt dat zeven maanden; door élke wedstrijd met context te
loggen in plaats van alleen de doorgerekende worden het er ruim honderd per dag, en is de vraag over
drie tot vier weken beantwoordbaar. Dat is precies wat `scripts/ctxlog.py` doet.

**Tot die meting er is blijft poort 7 een rem en geen bijstelling.** Een getal verzinnen omdat het
plausibel klinkt is exact wat §2 en §4 verbieden, en het zou hier bovendien ruis toevoegen aan een
model dat al te optimistisch is (§1g). Dezelfde discipline als bij §6d: liever een bet te veel
tegengehouden dan een verzonnen kansbijstelling.

**Eén valkuil bij het narekenen, want die is bij de eerste poging misgegaan.** Het aandeel
ontbrekende selectiewaarde is `out / (basis + out)` en **niet** `out / basis`: `squad_value` is de
waarde van de vermoedelijke basiself en de uitvallers zitten daar niet in. Met de verkeerde noemer
kwam Lommel – Club Brugge op 247% uit — onmogelijk — en liep de regressie bovendien op twee
verschillende definities door elkaar, want de oudere tekstvorm van het contextblok gebruikte wél de
goede. `ctxlog.out_share` doet het nu op één plek, voor beide vormen.

### Poort 8 — niet op de underdog-kant (toegevoegd 4 sep 2026, op verzoek van de gebruiker)

```python
from scripts import sides
gate = sides.check(side, odds_1x2)      # side: "home" | "away" | None; odds_1x2: [1, X, 2]
```

**Dit is een rem, geen fijnregeling, en hij is met opzet grof.** Aanleiding is de spiegelanalyse in
`runs/2026-09-04-run-a.md`: van alle 207 afgewikkelde picks hebben er 118 een kant, en daarvan stond
**89 — driekwart — op de underdog**. Drie metingen, alle drie op **uitkomsten** en niet tegen de
markt, en dus vrij van het circulariteitsbezwaar waarop de correctie van 31 aug is ingetrokken:

| | n | trefkans | rendement |
|---|---|---|---|
| underdog-kant, zoals gespeeld | 89 | 36.0% | **−15.76u (−17.7%)** |
| dezelfde bet op de favorietenkant | 89 | 53.9% | +6.28u (geschatte koersen) |
| alle overige picks samen | 118 | — | **+1.46u (+1.2%)** |

1. **Alle verlies van de routine zit in die ene kant.** Het logboek staat op −14.31u; de
   underdog-bets op −15.76u en al het andere op +1.46u.
2. **De kansschatting daar is aantoonbaar te hoog.** Over die 89 verwachtte het model 47.1
   winnaars, de markt 38.0, werkelijk 33.0 — **z = −3.14** voor het model tegen −1.11 voor de
   markt. Dat is dezelfde bevinding als de −4.42 pp op favorieten in §6e, maar gemeten op
   uitslagen.
3. **Een hogere drempel lost het niet op — dat is nagerekend en verworpen.** Het eerste voorstel
   was een asymmetrische edge-eis. De cijfers wijzen het af: op de underdog-kant zakt de ROI
   naarmate de drempel stijgt (−26.3% vanaf 8 pp, −46.4% vanaf 12, −64.4% vanaf 20 bij n=5),
   terwijl hij bij alle andere picks juist stijgt (+15.6% vanaf 8 pp, +26.4% vanaf 10). Een
   grotere geclaimde edge is daar geen sterker signaal dat de bet goed is maar dat het model
   ernaast zit. Een signaal dat averechts werkt naarmate het sterker wordt, is niet zwak maar
   kapot — en daarop hoor je niet te spelen.

De poort werkt als poort 7: hij houdt alleen tegen, stelt `my_prob` niet bij, staat open bij
`side = None` (Over/Under, BTTS, gelijkspel), en staat ook open als er geen 1X2-prijzen zijn — dan
is er geen marktoordeel over wie de mindere ploeg is. Binnen `PICKEM_TOLERANCE` (3 pp verschil in
de-vigde marktkans) noemt de markt geen van beide ploegen de mindere en gaat de poort open.

### Verlicht op 5 september 2026, op verzoek van de gebruiker

**De poort blokkeerde tot die datum élke selectie op de underdog-kant. Dat is te grof gebleken.**
Twee bezwaren, allebei op uitslagen gemeten:

1. **Het geldverlies op die kant is niet significant.** De −17.7% over 89 gevallen staat op
   **t = −1.39**. De kalibratiefout (z = −3.14) is hard; het rendement is dat niet. De halve markt
   afsluiten op een resultaat dat ruis kan zijn, is niet in verhouding.
2. **De vergelijkingsgroep in de tabel hierboven deugt niet.** "Alle overige picks, +1.2%" bestaat
   voor driekwart uit doelpuntenmarkten. De écht gespeelde **favorietenkant** telt maar 21 gevallen
   en verliest óók: −10.9%. En de +6.28u voor de favorietenkant is een **spiegelberekening met
   geschatte koersen**, geen waarneming. Er is dus nooit aangetoond dat de andere kant beter is —
   alleen dat markten zónder kant het minder slecht doen.

Wat wél standhoudt is dat de schade ongelijk over de underdogs ligt. Naar de marktkans van de
gespeelde selectie zelf:

| marktkans van de selectie | n | trefkans | rendement |
|---|---|---|---|
| < 25% (zware outsider) | 11 | 18.2% | −10.2% |
| **25–35%** | **18** | **16.7%** | **−44.4%** |
| 35–45% | 9 | 33.3% | −7.8% |
| 45–55% (bijna gelijk) | 38 | 44.7% | −12.1% |
| ≥ 55% | 13 | 53.8% | −10.5% |

**De poort sluit daarom vanaf nu alleen onder `sides.UNDERDOG_FLOOR` = 0.35.** Dat houdt 29 van de
89 gevallen tegen (samen −31.4%) en laat de zestig overige door, die op −11.1% staan — niet te
onderscheiden van de favorietenkant. De niet-monotonie in die tabel (de bak onder 25% doet het
béter dan 25–35%) is bij deze aantallen ruis, dus 0.35 is "ongeveer waar het misgaat", geen scherp
getal.

**Wat dit kost, en waarom het zo is afgewogen.** De zware versie schakelde driekwart van alle
bets-met-een-kant uit; op 5 sep leverde dat 311 doorgerekende selecties op de uitkomstmarkten en
nul bets op. De lichte versie houdt ongeveer een derde van de underdog-kant tegen. Dat is minder
bescherming, maar het is ook minder bescherming tegen iets waarvan niet vaststaat dát het beschermd
moest worden.

**De belangrijkste reden dat het lichter kán, staat in §1g.** `my_prob` loopt sinds 5 sep door
`recalibrate.py`, dat de scheefstand van bijna tien procentpunt er op uitslagen af haalt. Die
correctie pakt de oorzaak aan waar deze poort een symptoom van afdekte, en er komen daardoor
sowieso veel minder underdog-selecties door de edge-poort. **Zet de herijking ooit uit, dan moet
deze poort weer zwaarder.**

**Dit is een tijdelijke maatregel met een einddatum.** Elke tegengehouden kandidaat gaat als
`failed_gate = "underdog"` naar `data/shadow.jsonl` en wordt daar net zo afgerekend als een echte
pick, precies zoals §6d dat voor de andere zeven poorten doet. **Herzien uiterlijk 25 september
2026.** Hij gaat eruit zodra één van beide waar is: het schaduwlogboek laat zien dat hij
structureel winnaars tegenhoudt (positieve ROI over ≥ 30 afgewikkelde kandidaten), óf de
kalibratie op de underdog-kant staat weer recht. Het echte werk blijft de rekenfout zelf — welke
stap maakt de mindere ploeg te sterk.

> **Stand op 30 september 2026.** Die einddatum is gehaald, de poort is zes dagen vervallen
> geweest en staat nu weer aan — zie "De poort is teruggezet op 30 september 2026" hieronder. De
> twee uitwegen hierboven zijn nog steeds de twee uitwegen, en geen van beide is dicht: de
> `underdog`-reeks staat op +15,8% over **20** afgewikkelde kandidaten (de regel eist er 30), en
> de kalibratie op deze kant staat niet recht (+1,9 pp op longshots over 3549 uitkomsten). Er is
> dus nog geen grond om hem er definitief uit te halen, en dat is precies waarom hij terug is.

> **Stand op 5 oktober 2026 — de meetlat is gehaald en de gebruiker heeft de poort tóch laten
> staan. Dit is de huidige stand; lees de alinea's hierboven en hieronder als de weg erheen.**
>
> De `underdog`-reeks staat op **36 afgewikkelde kandidaten met +16,9% rendement** (21 winnaars,
> 58,3% trefkans): 20 op 30 september, 31 op 4 oktober, 36 vandaag. De eerste van de twee
> uitwegen hierboven — *"positieve ROI over ≥ 30 afgewikkelde kandidaten"* — is daarmee met marge
> gehaald, twee dagen op rij, en het is de meting die de vraag van 25 september moest beantwoorden.
>
> **De vraag is op 5 oktober aan de gebruiker voorgelegd en zijn antwoord was: "Rem blijft zoals
> die nu is."** Dus: de lichte vorm, ondergrens `UNDERDOG_FLOOR` = 0,35, onveranderd.
>
> **Wat dat betekent voor de regel hierboven, want anders staat dit bestand zichzelf tegen te
> spreken.** De formulering *"hij gaat eruit zodra één van beide waar is"* beschrijft vanaf nu
> niet meer wat er gebeurt: de voorwaarde is waar en de poort blijft. Behandel die twee uitwegen
> dus als **aanleidingen om de vraag te stellen** en niet als een automatisme dat een volgende
> run zelf mag uitvoeren. Een run verandert deze poort nooit op eigen initiatief — net als bij
> `selection_score` (§1a) en bij het vervallen zelf gaat het over risicobereidheid, en die hoort
> bij de gebruiker.
>
> **En stel de vraag niet elke dag opnieuw.** Hij is op 4 én 5 oktober gesteld en op 5 oktober
> beantwoord. Noem de stand van de reeks gewoon in het runrapport onder "Stand van het logboek",
> zoals elke andere reeks, en leg hem pas opnieuw als besluit voor wanneer er iets wezenlijk
> verandert: de reeks draait van teken, of de kalibratiefout die de poort afdekt is verdwenen.
> Die fout is er namelijk nog — **+1,95 pp te veel kans op longshots en −3,80 pp te weinig op
> favorieten over 3831 uitkomsten** — en dat is de gemeten reden waarom de rem staat. De
> tegenhanger `underdog_ruw` staat op −8,8% over 17 gevallen; die twee blijven twee populaties en
> mogen nooit worden opgeteld.

> **Dat werk is op 19 september 2026 gedaan.** De gebruiker merkte op dat de schaduwlijst dag na
> dag uit dezelfde soort bet bestaat en vroeg of de routine niet op een andere manier naar de
> wedstrijden kon kijken. Dat is nagemeten, en de spanning die hier stond — `§6e wijst richting
> shrink, maar shrink = 0.8 is op 3 sep op Brier-score goed bevonden` — is opgelost in het nadeel
> van `shrink = 0.8`: zie §6e, "De `shrink`-vraag", en §0. De standaard staat sindsdien op 1.00.
> **Dit is geen vervanging van poort 8 en het maakt de poort ook niet overbodig**; het haalt
> ongeveer de helft van de scheefstand weg die de poort afdekte, en de poort vervalt op
> 25 september zoals afgesproken. Wat er daarna overblijft is de herijking van §1g plus deze
> kleinere scheefstand, en dat is een eerlijker uitgangspunt dan de poort alleen.
>
> *(Die laatste zin is op 30 september 2026 onderuit gegaan: de herijking van §1g bleek toen de
> identiteit te zijn, dus wat er overbleef was alléén deze kleinere scheefstand. De poort is
> daarom teruggezet.)*

#### De poort is teruggezet op 30 september 2026, op verzoek van de gebruiker

**De poort werkt weer.** Hij heeft precies zes dagen stilgestaan — 25 t/m 30 september 2026 — en
houdt vanaf 1 oktober opnieuw de underdog-kant onder `UNDERDOG_FLOOR` tegen. In **dezelfde
lichte vorm** als vóór het vervallen: ondergrens 0,35, niet de zware versie van vóór 5 september
die élke underdog-kant blokkeerde.

**Waarom hij terug is.** De onderbouwing van het vervallen bleek onhoudbaar, en dat is op
30 september aan de gebruiker voorgelegd. De keten:

1. Het vervallen is verantwoord met precies één argument, en dat staat twee keer in deze
   paragraaf: de herijking van §1g haalt ~10 procentpunt van elke te optimistische schatting af,
   pakt daarmee de oorzaak aan waar deze poort een symptoom afdekte, en is *"vanaf 25 september de
   enige bescherming die overblijft"*.
2. Maar op **20 september** is de bron van die herijking veranderd — van `picks.jsonl` +
   `shadow.jsonl` (de geselecteerde groep, met de winner's curse erin) naar
   `data/calibration.jsonl`, de ongeselecteerde ijksteekproef. Zie de docstring van
   `recalibrate.observations`. Dat was een verbetering en ze blijft staan: de oude correctie
   maakte de voorspelling méétbaar slechter.
3. **Het gevolg is niemand opgevallen.** Op die betere steekproef is het ruwe model al goed
   gekalibreerd, en dus is de fit sindsdien ongeveer de identiteit: op 30 september gemeten
   `a = 1,0001` en `b = 0,0000` over 3243 waarnemingen, wat nergens meer dan één procentpunt van
   een schatting afhaalt. De correctie waar punt 1 zich op beroept bestaat sinds 20 september niet
   meer.
4. Daarmee stond er van 25 t/m 30 september **geen enkele rem** op deze kant, terwijl de
   scheefstand zelf nog meetbaar aanwezig is: +1,9 pp te veel kans op longshots en −3,7 pp te
   weinig op favorieten, over 3549 uitkomsten.

De gebruiker heeft gekozen de poort terug te zetten vóór 9 oktober, de eerste dag waarop Run A
weer wedstrijden heeft. **Ingangsdatum 1 oktober en niet 30 september**, want op 30 september
hadden Run B en Run C hun analyse al gedraaid en had Run C twee bets gepubliceerd — waarvan
Seychelles – Sri Lanka (1 @ 3.15) er één is die deze poort zou hebben tegengehouden (28,3%, onder
de ondergrens). De poort halverwege die dag laten ingaan zou een al gepubliceerde en mogelijk al
ingezette bet met terugwerkende kracht blokkeren, en zou een herberekening van 30 september een
andere poort geven dan de drie runs van die dag gebruikten. Dat is zijn keuze om te maken — risicobereidheid, niet data, dezelfde
redenering als bij `selection_score` (§1a) en bij het vervallen zelf.

**Waarom de lichte en niet de zware versie**, want hierboven staat *"zet de herijking ooit uit,
dan moet deze poort weer zwaarder"* en je zou kunnen vinden dat dat hier geldt:

- Die zin is geschreven toen het alternatief was dat een herijking van ~10 procentpunt zou worden
  **uitgezet**. Dat is niet wat er is gebeurd. De herijking staat aan; ze corrigeert alleen bijna
  niets meer, omdat er op een eerlijke steekproef bijna niets te corrigeren blijkt.
- De scheefstand die overblijft is dus niet ~10 procentpunt maar +1,9 / −3,7 pp. De zware versie
  was op een scheefstand van die grootte al te grof bevonden: op 5 september leverde ze 311
  doorgerekende selecties en **nul** bets op.
- De lichte versie mikt precies op de groep waar de schade op uitkomsten zat: de 29 gevallen onder
  de ondergrens deden −31,4%, de zestig erboven −11,1% — niet te onderscheiden van de −10,9% van
  de favorietenkant.

Wordt de herijking ooit écht uitgezet — niet "naar de identiteit gemeten" maar niet meer
toegepast — dan geldt die zin onverkort en moet de ondergrens omhoog.

**Wat dit kost, en dat hoort er net zo eerlijk bij als bij het vervallen.** De poort houdt bets
tegen die hadden kunnen winnen: de `underdog`-reeks staat op **+15,8% over 20 afgewikkelde
gevallen** (55% trefkans). Dat is precies de reeks die het vervallen moest beantwoorden, en hij
staat positief. Twee dingen die dat relativeren zonder het weg te nemen: §6d eist ~30 gevallen
voordat zo'n reeks gelezen mag worden en het zijn er 20, en de tegenhanger `underdog_ruw` staat op
**−8,8% over 17 gevallen** — die twee mogen nooit bij elkaar worden opgeteld, want het zijn twee
populaties. **Er is dus geen cijfer dat zegt dat terugzetten goed is.** Er is een gemeten
kalibratiefout die zegt dat deze kant scheef staat, en een keuze van de gebruiker om daar een rem
op te houden zolang dat zo is.

**Wat er blijft meten.** `poort8_vervallen` en `poort8_zou_hebben_geblokkeerd` (hieronder) hebben
in die zes dagen precies **één** geval opgeleverd: Seychelles – Sri Lanka, 1 @ 3.15, gepubliceerd
door Run C op 30 september op een kant die de poort zou hebben geblokkeerd (28,3%). Dat is één
afgerekende bet op de kant waar de vraag over gaat — waardevol, maar één, waar §6d er ~30 eist.
Die reeks gaat niet meer groeien. Wat er vanaf 9 oktober weer groeit zijn de
twee schaduwreeksen `underdog` en `underdog_ruw`, op de twee schalen van de paragraaf hieronder.
Dat is de meting die de vraag ooit moet beantwoorden, en ze staat weer aan.

**Leg `today` vast bij elke aanroep.** `sides.check(side, odds_1x2, today=DAY)` met de rundag,
niet zonder argument: het venster van zes dagen blijft in de code staan (`sides.LAPSED_FROM` en
`LAPSED_UNTIL`) zodat een herberekening van 25 t/m 30 september hetzelfde antwoord geeft als die
dagen zelf gaven. Zonder `today` krijgt zo'n hermeting stil de poort van vandaag.

##### De oorspronkelijke beslissing van 18 september 2026 (historie)

> Deze paragraaf beschrijft het vervallen zelf. Ze blijft staan omdat het venster van zes dagen
> in de code en in de logboeken blijft bestaan, maar ze is **geen beschrijving van de huidige
> stand** — zie hierboven.

**De einddatum en de bewijslast hierboven zijn niet samen te halen, en dat is op 18 september aan
de gebruiker voorgelegd.** De reeks stond die dag op **8** afgewikkelde `underdog`-rijen (+12,9%)
en **9** `underdog_ruw`-rijen (−34,0%) en groeit met ongeveer één rij per dag; op 25 september
zijn het er vijftien à twintig, waar de regel hierboven er dertig eist. De drie mogelijkheden
waren: (A) wachten tot er dertig zijn, desnoods tot november; (B) op 25 september beslissen op de
cijfers die er dan liggen; (C) de poort op 25 september laten vervallen zonder meting. De
gebruiker heeft **C** gekozen. Dat is zijn keuze om te maken — het gaat over risicobereidheid, en
die hoort bij hem en niet bij de data (§5, dezelfde redenering als bij `selection_score`).

Vastgelegd in `scripts/sides.LAPSES_ON = 2026-09-25`. Tot die datum werkt de poort ongewijzigd;
vanaf die datum laat `sides.check()` élke kant door. *(Achterhaald op 30 september 2026: het
vervallen is teruggedraaid en de constante heet nu `LAPSED_FROM`, met `LAPSED_UNTIL =
2026-10-01` ernaast. `LAPSES_ON` blijft als alias bestaan omdat oudere runrapporten en
`data/run-state`-bestanden ernaar verwijzen.)*

**Schrijf er niet omheen wat dit kost.** De groep die deze poort tegenhoudt is de enige waarvan op
**uitkomsten** is gemeten dat de routine er structureel naast zit: over 89 gevallen verwachtte het
model 47,1 winnaars, de markt 38,0, en het werden er 33,0 (z = −3,14), en de 29 gevallen onder de
ondergrens deden −31,4%. Dat de reeks sinds 5 september nauwelijks groeit is géén aanwijzing dat
dat over is — het komt doordat de herijking van §1g diezelfde kandidaten nu al bij de edge-poort
afvangt, precies zoals de paragraaf hieronder beschrijft. **De herijking is daarmee vanaf 25
september de enige bescherming die overblijft; wie haar uitzet, zet deze poort terug.**

**Wat er blijft meten, en waarom dat beter is dan de reeks die we niet konden afmaken.**
`sides.check()` geeft ook na het vervallen `would_block = True` op precies de gevallen die hij
eerder zou hebben tegengehouden. Leg dat per selectie vast in `data/run-state/` onder
`poort8_vervallen`, en wordt zo'n selectie een **gepubliceerde bet**, noteer dat dan in de pick
(`"poort8_zou_hebben_geblokkeerd": true`). Dan groeit er vanaf 25 september een reeks van echte,
afgerekende bets op de kant waar de vraag over gaat — een hardere meting dan een schaduwpick, en
de enige manier waarop deze vraag alsnog een antwoord met een getal krijgt. Lees hem met dezelfde
terughoudendheid als §6d: niet vóór ~30 gevallen, en niet op één dag.

#### De poort wordt op twee schalen geboekt (toegevoegd 15 sep 2026)

**De reeks hierboven groeide niet snel genoeg om die einddatum te halen, en dat lag aan de
volgorde van de poorten.** `failed_gate` wordt bepaald op de **herijkte** kans, en `edge` staat in
de poortvolgorde vóór `underdog`. Sinds §1g op 5 september ongeveer tien procentpunt van elke
schatting afhaalt, haalt een underdog-kandidaat de edge-poort vrijwel nooit meer — dus komt hij
nooit bij poort 8 aan en verschijnt hij niet in het schaduwlogboek. Op 15 september was dat
letterlijk te zien: **tien selecties werden op de ruwe schaal door poort 8 tegengehouden, en er
ging er nul als `underdog` het logboek in.** De reeks stond die dag op acht afgewikkelde gevallen
— tegen de dertig die de regel hierboven zelf eist — en groeide met ongeveer één per twee dagen.
Bij dat tempo arriveert 25 september met dertien.

Daarom boekt de routine poort 8 vanaf nu op **twee** schalen, als twee aparte categorieën:

| `failed_gate` | Wat erin gaat | Welke vraag het beantwoordt |
|---|---|---|
| `underdog` | poort 8 bindt op de **herijkte** kans: alle eerdere poorten open, drempel gehaald, alleen de underdog-regel ertussen | wat de poort ons **vandaag** kost, op de schaal waarop gepubliceerd wordt |
| `underdog_ruw` | poort 8 bindt op de **ruwe** kans, geboekt met de ruwe `my_prob` en `edge_pp` (de herijkte staan ernaast in `my_prob_herijkt` / `edge_pp_herijkt`) | wat de poort de routine van vóór 5 sep zou hebben gekost |

**Tel die twee nooit bij elkaar op.** Het zijn twee populaties en een gezamenlijke ROI middelt ze
tot een getal dat geen van beide vragen beantwoordt. Een kandidaat die poort 8 tegenhield maar die
de edge-poort tóch had geblokkeerd, heeft ons geen bet gekost — die hoort in de tweede rij, niet
in de eerste. Dit is dezelfde constructie als `herijking` op 6 sep: een eigen regel in
`shadow.py stats`, naast en niet in plaats van de bestaande.

Wat daarmee vastligt, in dezelfde geest als §5a:

1. **Eén rij per wedstrijd per categorie**, de selectie met de hoogste `selection_score` op de
   schaal waarop die categorie boekt. De andere geblokkeerde selecties zijn dezelfde mening in een
   andere markt (§1a) en staan alleen als aantal in `ook_geblokkeerd`.
2. **Nooit dezelfde selectie twee keer.** Staat een kandidaat al in `poort8_geblokkeerd`, dan gaat
   hij niet nóg eens in `poort8_ruw`; en een `near_miss` die dezelfde markt en koers beschrijft als
   een `poort8_ruw`-rij wordt door `shadow.py collect` overgeslagen. Die `near_miss` blijft wél in
   `data/run-state/` staan, want §5 heeft hem nodig voor de "Net niet"-tabel — het is het
   *logboek* dat niet dubbel mag tellen, niet het rapport dat een regel mag missen.
3. **`robustness_check` draait ook voor deze rijen.** Poort 6 wordt hierboven alleen bepaald als
   alle basispoorten openstaan, en poort 8 zit daar in — dus juist voor een poort-8-rij is hij
   anders nooit geëvalueerd, en dan eist §5 drie getallen waarvan er één per definitie leeg is.

**Wat dit niet is.** Geen versoepeling: poort 8 houdt precies evenveel tegen als gisteren, er
wordt alleen opgeschreven wat hij tegenhoudt. En geen antwoord op de vraag van 25 september — dat
antwoord komt pas als deze reeks is afgewikkeld. Lees hem niet eerder dan bij ~30 gevallen (§6d).

> **Achterhaald op 18 september 2026.** Deze constructie is ingevoerd om de reeks vóór
> 25 september groot genoeg te krijgen, en dat is niet gelukt: op 18 september stond hij op 9
> afgewikkelde `underdog_ruw`-rijen. De gebruiker heeft daarop besloten de poort te laten
> vervallen zonder die meting af te wachten. Blijf tot 25 september op beide schalen boeken zoals
> hier beschreven; daarna is er geen poort meer om te boeken en neemt `poort8_vervallen` het over.
> De twee reeksen blijven staan als historie en mogen nog steeds niet bij elkaar worden opgeteld.
>
> **En weer van kracht op 30 september 2026.** De poort is teruggezet — zie "De poort is
> teruggezet op 30 september 2026" hierboven — dus deze constructie geldt weer onverkort: boek
> vanaf die datum opnieuw op **beide** schalen, `underdog` op de herijkte en `underdog_ruw` op de
> ruwe kans. Dat is nu de enige reeks die de vraag van 25 september nog kan beantwoorden, want
> `poort8_vervallen` heeft in het venster van zes dagen precies één geval opgeleverd (Run C,
> 30 september, Seychelles – Sri Lanka).
> De twee reeksen staan op 20 en 17 afgewikkelde gevallen; ze blijven twee populaties.

### Poort 9 — de Under-kant vraagt meer marge (toegevoegd 11 okt 2026, op besluit van de gebruiker)

```python
from scripts import unders
gate = unders.check(market, selection, edge_pp, tier, today=DAY)
```

**Aanleiding.** De gebruiker wees op AIK – Brommapojkarna (10 okt 2026, Under 3,5 @1,55, uitslag
**5–6**) en op het feit dat er op 11 oktober opnieuw vier Unders op de lijst stonden. De meting
staat in §6g: er staan twee fouten op elkaar — een **vormfout in het scoregrid** die P(Under) bij
élk duel 1,6 tot 2,4 pp te hoog zet, en een **selectie-effect** dat daar bovenop komt (+0,68
doelpunt per duel in de duels waar werkelijk een Under is gespeeld, z = +2,91). Resultaat over het
logboek: **Under 76 picks, −16,5%** tegen **Over 62 picks, +10,6%**.

De gebruiker kreeg vier mogelijkheden voorgelegd — (a) de vormfout repareren, (b) deze rem, (c)
beide, (d) niets — en koos **c**: eerst de rem, daarna de reparatie. Deze poort is (b). De
oorzaak is er dus nog.

**Waar de +2,0 pp vandaan komt, en lees meteen de fout die daarbij eerst is gemaakt.** De eerste
onderbouwing mat alle 76 Under-picks samen en vond "het teken draait om bij 10,0" (−12,8% →
+3,6%). Dat was de val van §6e in zijn zuiverste vorm: **een sterk ogend verband dat alleen
bestaat doordat je de verkeerde populatie neemt.** Uitgesplitst staat Under op `FULL` op −28,2%
(n=66) en Under op `LIGHT` op +60,6% (n=10), en die tien trokken de gepoolde reeks in de plus. Op
`FULL` alleen draait **geen enkele lat** het teken om: 8,0 → −24,4%, 10,0 → −10,4%, 12,0 → −8,4%.
Dat is dezelfde conclusie als §1g over het hele logboek.

Wat de 10,0 wél doet, is de slechtste band weghalen. FULL-Unders per band, niet cumulatief:

| edge | n | trefkans | rendement |
|---|---|---|---|
| 0–8 pp | 26 | 34,6% | −34,1% |
| **8–10 pp** | **15** | **26,7%** | **−47,7%** |
| 10–12 pp | 9 | 44,4% | −14,0% |
| 12–14 pp | 9 | 55,6% | +4,9% |
| 14+ pp | 7 | 42,9% | −25,4% |

De band 8–10 pp is **de slechtste van de hele reeks** — slechter dan wat de drempel van §0 al
wegvangt — met vier winnaars op vijftien, en AIK staat er met +9,28 pp precies in. De lat van 10,0
haalt die vijftien weg en brengt de reeks van −24,4% naar −10,4%. Daarboven is de curve vlak
(−8,7% bij 11, −8,4% bij 12) en vanaf 14 stort hij in op n = 7, 4 en 1 — de niet-monotone staart
die §0 bij de 8,0 ook als ruis aanmerkt.

**Behandel 2,0 dus als "de grens van de slechtste band", niet als een optimum en niet als een
belofte van winst.** Hij is in-sample gekozen, hetzelfde bezwaar dat §0 bij de 8,0 maakt; wat het
meer maakt dan één anekdote is dat er een onafhankelijk gemeten mechanisme onder ligt.

**Drie dingen die deze poort NIET doet, en alle drie met opzet:**

1. **`LIGHT` blijft op 16,0.** Tien afgewikkelde LIGHT-Unders, samen +60,6% — te weinig om iets te
   zeggen (§6d eist ~30) en het wijst de andere kant op. Een gemeten rem uitbreiden naar een
   populatie waar de meting hem niet steunt is wat §1c en §4 verbieden. Gevolg: Lillestrøm – Molde
   van 11 oktober (+17,66 pp op LIGHT) zou **niet** zijn tegengehouden en LASK – Rapid Wien
   (+9,12 pp op FULL) wél.
2. **BTTS "nee" blijft erbuiten.** Zelfde richting, vermoedelijk dezelfde oorzaak, maar 15
   afgewikkelde BTTS-picks in beide richtingen samen is geen meting. Dit is het eerste wat
   opnieuw bekeken hoort te worden zodra die reeks ~30 haalt.
3. **De Over-kant blijft erbuiten.** Die staat op +10,6% over 62 gevallen, en volgens §6g betáált
   ze juist mee aan dezelfde vormfout.

**`EDGE_THRESHOLD_FULL`/`_LIGHT` en `model.DATA_WEIGHT` blijven ongemoeid.** De 8,0/16,0 en hun
2:1-verhouding staan er nog, dus `selection_score` weegt ongewijzigd (§0). Poort 9 is een extra
eis bovenop die drempel voor één markt-en-kant, geen nieuwe drempel.

**Hij werkt als poort 7 en 8:** alleen tegenhouden, `my_prob` niet bijstellen, nooit iets extra
doorlaten. Elke tegengehouden kandidaat gaat met `failed_gate = "doelpunten_onder"` naar
`data/shadow.jsonl` en wordt daar net zo afgerekend als elke andere (§6d). Lees die reeks niet
onder ~30 afgewikkelde gevallen.

**En hij is bedoeld om te verdwijnen.** Zodra de vormfout is gerepareerd (keuze **a**) hoort deze
poort opnieuw gemeten en vermoedelijk verlaagd of geschrapt — net als bij poort 8, waar de
herijking van §1g de rem deels overbodig maakte. Een rem op een symptoom die blijft staan nadat de
oorzaak weg is, kost alleen nog bets.

> **Stand op 2 november 2026, en lees die eerst.** De gebruiker heeft die dag de
> **niveaucorrectie** `model.LEVEL_SCALE` = 1.032 ingevoerd (§6g, "Het besluit van 2 november
> 2026"). Dat is de eerste ingreep die aan de **oorzaak**kant van de Under-scheefstand iets doet:
> ze verhoogt het verwachte totaal met 3,2% en verlaagt `P(Under 2.5)` daarmee ongeveer twee
> procentpunt bij élk duel. De voorwaarde hieronder — *"zodra de vormfout is gerepareerd"* — is
> letterlijk gelezen nog steeds niet ingetreden (er was geen vormfout om te repareren), maar de
> bedoeling van die zin wordt hiermee wél geraakt. **Poort 9 blijft voorlopig onveranderd staan
> en een run verzet hem niet op eigen initiatief.** Leg de vraag voor zodra de reeks duels van ná
> 3 november groot genoeg is om te zien wat de correctie met `P(Under)` heeft gedaan — eerder is
> er niets te beslissen.
>
> **Die voorwaarde is op 28 oktober 2026 NIET ingetreden, en poort 9 blijft dus staan.** Keuze
> **a** is die dag op opdracht van de gebruiker uitgevoerd én gemeten, en elke kandidaat is
> afgewezen: de voorgeschreven vormcorrectie verergert het symptoom (ze verlaagt het verwachte
> totaal en duwt `P(Under)` dus omhoog), is op een gepaarde toets meetbaar slechter, en élke
> kandidaat draait van teken tussen de twee `shrink`-populaties. De vormfout blijkt grotendeels
> een nalatenschap van `shrink = 0.80` en is op 19 september al door die wijziging opgelost. Zie
> §6g, "Keuze (1) is op 28 oktober 2026 uitgevoerd, gemeten en AFGEWEZEN", en
> `scripts/gridfit.py`. **Lees het uitblijven van deze trigger niet als een openstaande taak:**
> er is niets gerepareerd omdat er niets te repareren viel, en poort 9 hoort pas opnieuw ter
> discussie als `gridfit.py measure` op een grotere homogene reeks iets anders zegt.

#### `LIGHT` blijft erbuiten — gevraagd en beantwoord op 12 oktober 2026

**De vraag is gesteld en het antwoord is nee: eerst meten wat deze rem doet.** Stel hem dus niet
opnieuw.

De aanleiding was de eerste bindende dag van de poort. Run A publiceerde op 12 oktober
Atalanta – Venezia, Under 3.5 @1.6958 op `LIGHT` (+11,24 pp, op rangorde onder de LIGHT-lat van
16,0) — precies de markt-en-kant waar §6g de schade meet, en door geen enkele rem getoetst, omdat
punt 1 hierboven `LIGHT` met opzet buiten de poort houdt. Diezelfde dag hield de poort nul
selecties tegen: alle twintig FULL-Unders stonden op een negatieve edge en de vier Unders boven
8 pp waren allemaal die ene LIGHT-wedstrijd. De vraag of de poort dan ook op `LIGHT` moest gelden
is aan de gebruiker voorgelegd. Zijn antwoord:

> *"Twee hoeft nog niet op de zwakke data; eerst kijken wat deze rem doet."*

**Wat daarmee vastligt:**

1. **De poort blijft op `FULL` alleen,** met `unders.TIERS = ("FULL",)` en `UNDER_EXTRA` = 2,0
   procentpunt, onveranderd. Een LIGHT-Under die de rangorde van §5b haalt wordt gepubliceerd,
   ook als hij zijn eigen lat van 16,0 niet haalt — dat is geen omissie maar deze keuze.
2. **De reeks `doelpunten_onder` is de meting die dit moet beantwoorden,** en die begon op
   12 oktober op nul. Lees hem niet onder ~30 afgewikkelde gevallen (§6d), en reken op ongeveer
   één rij per paar dagen: de poort bindt alleen in de band 8–10 pp op `FULL`. Dat is dus eerder
   een vraag voor december dan voor deze week.
3. **Noem de stand van die reeks gewoon in het runrapport** onder "Stand van het logboek", zoals
   elke andere reeks. Leg de vraag pas opnieuw voor als er iets wezenlijk verandert — de reeks
   draait van teken bij voldoende gevallen, of de vormfout van §6g is gerepareerd en de rem is
   daarmee overbodig geworden. Dezelfde terughoudendheid als §1e voorschrijft voor poort 8: een
   aanleiding om de vraag te stellen is geen automatisme dat een run zelf mag uitvoeren.
4. **Dit zegt niets over de vormfout zelf.** Keuze **a** van 11 oktober staat nog open en blijft
   het echte werk; `LIGHT` buiten de poort houden is een besluit over de rem, niet over de
   oorzaak. Zolang die fout er is, staat `P(Under 2.5)` bij élk duel ongeveer 2 procentpunt te
   hoog, op élk datatier.

### 1f. De twee methodes wegen 80/20, niet 50/50 (gewijzigd 5 sep 2026)

```python
from scripts.model import combine_probs
my_raw = combine_probs(p_xg, p_split)      # = 0.80 * p_xg + 0.20 * p_split
```

Tot 5 sep was dit het **ongewogen** gemiddelde, en dat was nooit ergens op gebaseerd — het stond zo
in de eerste versie van deze regels en is daarna nooit tegen uitkomsten gelegd. §1d en §6e wezen de
splitsmethode al aan als de scheefste van de twee, maar dat was gemeten tegen de **markt** en mag
daarom hooguit een diagnose heten (§2).

Nu op **uitslagen** gemeten, over 392 afgerekende gevallen (155 gespeelde picks plus 237
tegengehouden kandidaten). Brier tegen de werkelijke uitkomst, lager is beter:

| gewicht xG | 0.0 | 0.3 | 0.5 (oud) | 0.7 | **0.8** | 0.9 | 1.0 |
|---|---|---|---|---|---|---|---|
| Brier | .24415 | .23934 | .23737 | .23638 | **.23625** | .23637 | .23674 |

Drie dingen die erbij horen:

1. **De curve is vlak tussen 0.7 en 1.0.** Ga hier niet op fijnregelen; 0.80 is ongeveer waar het
   optimum ligt, geen scherp getal.
2. **De splitsmethode voegt als kansbron vrijwel niets toe** — alleen xG is met .23674 nauwelijks
   slechter dan de beste mix. Ze blijft wél staan als **veto**: poort 5 eist dat beide methodes de
   markt dezelfde kant op verslaan, en die poort bespaart aantoonbaar geld (§6d). Meerekenen voor
   een vijfde, meebeslissen over ja/nee — dat is de rol.
3. **Dit maakt het model beter, niet goed.** Zie §1g.

### 1g. De herijking op uitslagen (toegevoegd 5 sep 2026)

```python
from scripts.recalibrate import load_fit, apply
fit     = load_fit()             # één keer per run
my_prob = apply(my_raw, fit)
```

**Waarom dit er is.** Over 552 afgerekende gevallen zegt het model gemiddeld 51.0% en gebeurt het
41.1% van de tijd — bijna tien procentpunt te optimistisch, en altijd dezelfde kant op. De
gemiddelde geclaimde edge is +9.7 pp. Het "voordeel" dat de routine meet is dus grotendeels haar
eigen fout, en wie selecteert op de grootste edge, selecteert op de grootste modelfout. Dat is ook
de verklaring voor de anomalie in §1e: een hógere drempel maakte de underdog-kant slechter in
plaats van beter.

**Waarom dit mag en de correctie van 31 aug niet mocht.** Die ingetrokken instructie mat de
afwijking tegen de **de-vigde marktkans**; dan hangt je kans af van de koers waartegen je hem
afzet en meet `edge_pp` niets meer (§2). Deze correctie meet tegen de **werkelijke uitslag**, en
een uitslag weet niet wat de prijs was. Dat is het hele onderscheid, en het is precies de route die
§1d zelf aanwijst: *"herzie hem op uitkomsten, niet op een redenering."*

**Uit-steekproef gecontroleerd.** Gefit op de eerste helft van de periode (196 gevallen t/m 28 aug)
en getest op de tweede helft, die bij het fitten geen rol speelde:

| | ruw | herijkt |
|---|---|---|
| ongewogen gemiddelde (oud) | .25624 | .24771 |
| 0.8/0.2-weging (nu) | .25343 | **.24741** |
| **de markt** | | **.23950** |

**Lees die onderste regel.** Ook herijkt en met de betere weging schat de bookmaker scherper dan
het model — en dat is nog een gunstige vergelijking, want in zijn getal zit zijn eigen marge, die
zijn score juist slechter maakt. Zolang die regel zo staat is elk gemeten voordeel eerder modelfout
dan marktfout, en is **"vandaag niets" op de meeste dagen het juiste antwoord, geen defect**. De
herijking maakt de routine eerlijker over wat ze weet; ze maakt haar niet winstgevend.

#### Wat de herijking blootlegt, en waarom je de drempel NIET moet verlagen

De drempel van 8.0 pp in §0 is op **ongecorrigeerde** kansen gemeten. Na de herijking gaat er
ongeveer tien procentpunt van elke schatting af, en dan komt er vrijwel niets meer boven de 8 uit.
Op de wedstrijden van 5 sep 2026: **zes bets onder de oude regels, nul onder de nieuwe.**

De verleiding is dan om de drempel mee te verlagen. **Doe dat niet.** Het is nagerekend op alle 552
afgerekende gevallen, met de herijkte edge, en er is géén drempel die geld oplevert:

| drempel op de herijkte edge | bets | trefkans | ROI |
|---|---|---|---|
| ≥ 0 pp | 156 | 38.5% | −13.0% |
| ≥ 2 pp | 115 | 39.1% | −6.1% |
| ≥ 3 pp | 100 | 38.0% | −5.9% |
| ≥ 4 pp | 85 | 37.6% | −6.5% |
| ≥ 6 pp | 63 | 36.5% | −8.9% |
| **≥ 8 pp** | **45** | **31.1%** | **−14.7%** |

Lees vooral de onderste regel: bij de hóógste geclaimde edge is het rendement het **slechtst**. Dat
is dezelfde anomalie als in §1e, nu over het hele logboek en na correctie — een signaal dat
averechts werkt naarmate het sterker wordt, is niet zwak maar kapot. Er is dus geen drempel te
kiezen waarop deze routine winst maakt; er is alleen een keuze tussen weinig verlies en veel
verlies.

**Nul bets is daarmee niet het probleem maar het antwoord.** §1 zegt het al: bets forceren om het
format te vullen is verboden. Dit is de kwantitatieve versie daarvan. Zolang de bookmaker scherper
schat dan het model (§1g hierboven), is elk gepubliceerd voordeel eerder modelfout dan marktfout,
en is stil blijven de enige eerlijke uitkomst. Wat dit wél mag veranderen is de **ambitie**: de
routine is hiermee een meetinstrument dat netjes bijhoudt hoe goed ze is, en dat is iets anders dan
een systeem dat geld verdient. Wie dat wil omdraaien heeft betere invoer nodig, geen scherpere
filters — zie "Openstaand" in `runs/2026-09-05-run-a.md`.

Praktisch: onder `recalibrate.MIN_OBSERVATIONS` (150 afgerekende gevallen) wordt er niet herijkt en
gaat `my_prob` ongewijzigd door. De fit loopt mee met het logboek en wordt elke run opnieuw
bepaald — het is een bewegend getal, geen constante. Neem `recalibrate.py show` op in het
runrapport onder "Stand van het logboek".

### Waarom poort 5 en 6 zo staan (herzien 11 aug 2026)

Van 9 t/m 11 aug luidde poort 5 "**beide** methodes moeten boven de drempel uitkomen" en poort 6
"`min_edge ≥ drempel`". Dat is drie keer dezelfde volle drempel op drie ruizige statistieken, en
dat bleek in de praktijk een filter dat vrijwel alles wegvangt: **acht kandidaten met een echte
edge, nul bets** over vier runs (10–11 aug, beide runs).

De constructie was ook statistisch te streng. `min(A, B) ≥ drempel` eisen van twee schatters van
dezelfde grootheid ligt veel hoger dan `gemiddelde(A, B) ≥ drempel`: het middelen van twee
schattingen verkleint juist de ruis, terwijl de min-regel de ruis maximaal laat meetellen. Wat je
wilt uitsluiten is niet "de tweede methode is wat lager", maar "de twee methodes wijzen
tegengesteld" — en dát is precies wat poort 5 nu toetst.

Op de acht kandidaten tot nu toe geeft de herziene regel 5 bets in plaats van 0, en houdt hij de
twee gevallen tegen waar de methodes werkelijk tegenover elkaar stonden (Sirius – Brommapojkarna
+3.4 / **−8.4** en Västerås – Djurgården +4.6 / **−4.3**). De aanleiding voor de oude poort,
Gil Vicente – Rio Ave op 9 aug (+10.3 / +2.7), zou onder de nieuwe regel wél doorgaan — met
`my_prob` op het gemiddelde, dus met een navenant lagere geclaimde edge.

**Dit is een verruiming zonder bewijs, en daarom loopt er vanaf nu een schaduwlogboek mee.** Er is
namelijk nooit gemeten of de oude poort iets opleverde: alle acht picks in `picks.jsonl` dateren
van vóór 9 aug, dus er is geen enkele afgerekende bet onder het oude regime. Zolang dat zo blijft
is "strenger is beter" een aanname, geen bevinding. §6d legt vast hoe elke afgewezen kandidaat
alsnog wordt afgerekend, zodat over enkele weken met cijfers te zeggen is of deze poorten geld
besparen of alleen bets.

**Een run met nul bets is geen mislukte run.** Nul bets rapporteren met een heldere reden is
correct gedrag; bets forceren om het format te vullen is dat niet.

Ga alle markten langs — 1X2, Double Chance, Draw No Bet, Asian Handicap, Over/Under, BTTS —
en publiceer alleen de sterkste. Geen "gevoel", geen reputatie-argumenten.

**Dit is tot 14 aug 2026 niet gebeurd, en het lag aan de code.** `MatchProbabilities` had velden
voor 1X2, Over/Under **2.5** en BTTS en verder niets; Asian Handicap en Draw No Bet waren niet uit
te rekenen, andere O/U-lijnen evenmin. Aan de oddskant was er wél een `fetch_totals` maar geen
`fetch_spreads`, en `fetch_event_markets` (voor BTTS en Double Chance) is nooit aangeroepen. Het
resultaat is te tellen in `data/picks.jsonl`: van de eerste 15 picks waren er **11 een 1X2, 3 een
Over/Under 2.5 en 1 een Double Chance** — nul Asian Handicap, nul BTTS, nul Draw No Bet. In
`data/shadow.jsonl` was 19 van de 20 een 1X2. De routine koos dus niet de sterkste markt maar de
sterkste van de twee die toevallig geïmplementeerd waren.

Sinds 14 aug 2026 kan het wel, en het kost niets extra aan modelwerk — alle markten komen uit
hetzelfde scoregrid dat `analyze_match` toch al berekent:

```python
p = analyze_match(...)                              # p.grid is nu beschikbaar
asian_prob(p.grid, -0.75, "home", odds)             # Asian Handicap, incl. kwart- en hele lijnen
dnb_prob(p.grid, "away", odds)                      # Draw No Bet (= de handicap op 0.0)
totals_prob(p.grid, 3.0, "over", odds)              # elke O/U-lijn, niet alleen 2.5
p.dc_1x, p.dc_x2, p.dc_12                           # Double Chance
p.btts                                              # BTTS
```

Aan de oddskant: `fetch_spreads(sport_key)` kost **1 credit**, precies zoveel als `fetch_totals`, en
levert de handicaplijnen van alle wedstrijden in een competitie. BTTS en Double Chance gaan via
`fetch_event_markets(sport_key, event_id, ["btts", "double_chance"])` en kosten 2 credits **per
wedstrijd** — vraag die dus pas op voor wedstrijden die al een kandidaat-edge tonen, niet voor de
hele kalender. `best_by_line(event, markt)` geeft de beste prijs per (uitkomst, lijn); vergelijk
nooit prijzen over verschillende lijnen heen, want een andere lijn is een andere bet.

Een handicap of totaal met push is geen gewone kans — bij een push komt de inzet terug — dus
`asian_prob` geeft de kans terug die bij díe koers dezelfde verwachtingswaarde oplevert, zodat
`edge_pp` en alle acht poorten er ongewijzigd op werken. Gebruik voor markten met push dus altijd
`asian_prob` / `dnb_prob` / `totals_prob` en nooit de kale winkans, anders staan de markten niet op
dezelfde schaal en is de rangschikking hieronder betekenisloos.

### 1d. De splitsmethode is multiplicatief (gewijzigd 23 aug 2026)

`analyze_match_from_splits` deed tot 23 aug `lambda = (aanval + verdediging) / 2`: twee
doelpuntgemiddeldes optellen en door twee delen. Dat is geen sterktemodel maar een gemiddelde, en
**middelen trekt naar het midden**. Omdat `my_prob` het ongewogen gemiddelde van deze methode en de
xG-methode is, sloeg die samendrukking door in elke gepubliceerde kans: over 165 waarnemingen
(22–23 aug) gaf de splitsmethode longshots +6.61 pp meer kans dan de markt en favorieten −11.86 pp
minder. Dat is de rekenkundige oorzaak van de 89% picks op de zwakkere kant uit §1c.

Geef daarom **altijd `league=` mee**. De methode rekent dan met verhoudingen tegen het
competitiegemiddelde, net als `analyze_match`, en beide schatters van §1 staan op dezelfde
grootheid — precies wat §6e als remedie aanwees. Gemeten op de 25 duels van 23 aug:

| | longshots | favorieten | gem. abs. fout |
|---|---|---|---|
| additief (t/m 22 aug) | +6.02 pp | −11.02 pp | 6.23 pp |
| **multiplicatief** | **+4.09 pp** | **−7.38 pp** | **5.61 pp** |

**Regresseer de splits niet — dat is geprobeerd en het werkt averechts.** Twee varianten zijn
gebouwd en gemeten: een vaste credibiliteitsweging `n/(n+9.5)` gaf +5.53 / −10.09, en een netjes
uit de competitiespreiding gemeten Bühlmann-credibiliteit (Z = 0.36 tot 0.76) gaf +6.09 / −11.11 —
slechter dan doen alsof er geen ruis is. Dat is geen toeval: regressie naar het gemiddelde ís de
samendrukking. Ze duwt elke wedstrijd richting "de ploegen ontlopen elkaar niet veel", en tegen een
markt die favoriet en underdog wél scheidt komt dat er als schijnedge op de zwakke kant uit. Ruis in
de invoer is een echt probleem, maar regresseren is er niet het antwoord op. Zie de docstring van
`analyze_match_from_splits` voor de volledige tabel.

**Wat hiermee níet is opgelost.** De scheefstand is kleiner, niet weg (+4.09 pp op longshots), en
het aandeel picks op de zwakkere kant bleef op de duels van 23 aug vrijwel gelijk (83% → 86%; in
absolute aantallen 10 → 6).

> **Ingetrokken op 31 aug 2026.** Hier stond tot die datum: *"zodra de longshotbak ~150
> waarnemingen heeft, hoort de gemeten afwijking van `my_prob` te worden afgetrokken vóórdat
> `edge_pp` wordt bepaald."* Die instructie is fout en moet **niet** worden uitgevoerd. Op 31 aug
> stond de longshotbak op 243 waarnemingen en is hij nagerekend; er kwamen twee bezwaren uit, en
> allebei zijn ze fataal:
>
> 1. **Hij is circulair.** De afwijking in §6e is gemeten tegen de **de-vigde marktkans**, niet
>    tegen uitkomsten. Trek je hem van `my_prob` af, dan hangt je kansschatting per definitie af
>    van de koers waartegen je hem afzet — precies wat §2 verbiedt. Dat §6e "meten tegen de markt
>    om te zien of de correctie werkt mag wel — dat is controleren, niet fitten" toestaat, maakt
>    het omgekeerde niet waar.
> 2. **Hij werkt de verkeerde kant op.** De correctie verhóógt de edge bij alles wat de markt
>    boven de 50% zet, want daar staat het model juist ónder de markt (−3.99 pp, n=125). Op de
>    tien duels van Run A op 31 aug zat géén van de acht bets in de longshotbak — ze lagen
>    allemaal tussen 47% en 61% marktkans — en de correctie zou elke edge hebben opgeblazen
>    (Sønderjyske +1.5 van +20.3 naar +24.3 pp) en er een negende bet bij hebben gemaakt. Een
>    regel die is bedoeld om te temperen en in de praktijk versoepelt, is geen voorzichtige regel.
>
> Wat de kalibratiereeks van §6e wél is en blijft: een **diagnose**, geen correctiefactor. Ze
> beantwoordt "staat het model scheef ten opzichte van de markt, en waar" — nuttig om te weten
> welke rekenstap de scheefstand veroorzaakt (§1d: de splitsmethode, niet `shrink`). Ze is geen
> getal om van je eigen kans af te trekken.
>
> Wat er in plaats daarvan is gebeurd, is de drempelverhoging in §0: gemeten op **uitkomsten**
> (179 afgewikkelde picks) in plaats van op de markt, en daarmee vrij van bezwaar 1. Dat is het
> antwoord op dezelfde vraag — "mijn geclaimde edge is te ruim, wat doe ik eraan" — via de enige
> maatstaf die geen bookmaker in zich heeft.

### 1a. Waar de prijzen vandaan komen — creditbudget (vastgesteld 15 aug 2026)

The Odds API is de gratis Starter met **500 credits per maand**. Op 15 aug verbruikten Run A en
Run B samen **132 credits op één dag** — een kwart van de maand — doordat alle zes markten voor het
eerst echt werden doorgerekend. Op dat tempo is het budget in twee dagen op, en een run zonder
prijzen levert per definitie nul bets. Daarom ligt vanaf nu vast wélke bron welke markt levert:

| Markt | Bron | Kosten |
|---|---|---|
| **1X2 — beste prijs** | `oddsapi.fetch_bulk(key, ["h2h","spreads","totals"])` | 1 credit per competitie |
| **1X2 — marktgemiddelde** | `betexplorer.fetch_league_fixtures(url)` | **gratis** |
| **Asian Handicap** | de `spreads` uit diezelfde bulk-aanroep | 1 credit per competitie |
| **Draw No Bet** | de **0.0**-lijn uit diezelfde `spreads` | **gratis, zit er al in** |
| **Double Chance** | de **±0.5**-lijn uit diezelfde `spreads` | **gratis, zit er al in** |
| Over/Under | de `totals` uit diezelfde bulk-aanroep | 1 credit per competitie |
| BTTS | `oddsapi.fetch_event_markets(...)` | 2 credits per wedstrijd |

### 1X2 op de beste prijs, niet op het marktgemiddelde (gewijzigd 5 sep 2026)

**Waarom dit is omgedraaid.** Tot 5 sep stond hier het omgekeerde, met dit argument: *"Ga niet
alsnog een h2h-bulkcall doen om dat recht te trekken: dat kost precies de 8 credits per run die
deze paragraaf bespaart."* Dat klopte — op het **500-creditplan**. Sinds 30 aug 2026 is het plan
20.000 credits per maand, en op 5 sep gebruikte Run A er 61 van een plafond van 381. Het argument
is dus niet fout maar verlopen, en het hield ondertussen de betrouwbaarste winst tegen die er te
halen is.

**Wat het oplevert, gemeten op 5 sep 2026** over 51 selecties in de Premier League en de
Championship:

| | |
|---|---|
| beste prijs t.o.v. het marktgemiddelde | **+7.78%** (mediaan +6.07%) |
| idem, na 2% beurscommissie | +6.89% |
| idem, zonder beurzen — alleen gewone bookmakers | +5.63% |
| **wat dat in edge doet** | **+1.84 procentpunt per selectie** |

Bijna twee procentpunt edge, gratis, op een drempel van 8.0 — dat is een kwart van de drempel
zonder één regel aan het model te veranderen. Dit is geen beter model maar **beter uitbetaald
krijgen voor hetzelfde model**, en dat is de enige verbetering in dit hele bestand waarvan de
omvang vooraf vaststaat.

**Reken altijd met `oddsapi.net_price`.** In 61% van de gevallen stond de beste prijs bij een
**beurs** (Betfair, Matchbook), en daar gaat commissie van je nettowinst af. De kale prijs is dan
niet de prijs die je krijgt: 3.00 bij 2% commissie is effectief 2.96. Wie dat overslaat overschat
zijn edge structureel — het scheelt hierboven bijna een vol procentpunt (+7.78% ruw tegen +6.89%
netto). Noteer bij de pick de kale prijs, de boeknaam **en** of het een beurs is.

**BetExplorer blijft, voor twee dingen die niet over de prijs gaan.** Verwar die twee rollen niet
en voeg ze niet samen:

1. **Het kalibratieblok van §6e** meet het model tegen het **marktoordeel**, en dat is het
   consensusgemiddelde over alle boeken — niet de gunstigste uitschieter. Blijf daar het
   BetExplorer-gemiddelde de-viggen.
2. **Poort 8** bepaalt wie de markt de mindere ploeg vindt. Dat is ook een oordeel en geen prijs;
   ook daar het gemiddelde.

Voor de **bet zelf** — `edge_pp`, `selection_score`, de gepubliceerde koers — geldt de beste prijs
na commissie. Kort: gemiddelde om te *meten*, beste prijs om te *spelen*.

**Voor competities zonder sportkey blijft BetExplorer de enige 1X2-bron.** Noteer dan bij de pick
dat het een marktgemiddelde is en dat de bookmaker niet herleidbaar is, precies zoals voorheen.

### Eén credit levert drie markten, niet één (gemeten 29 aug 2026)

`fetch_spreads` is de enige aanroep die voor **één** credit **drie** van de zes markten levert, en
dat is geen schatting maar een identiteit in de uitbetaling:

```
asian_prob(grid,  0.0, "home", odds) == dnb_prob(grid, "home", odds)     # AH 0.0  = Draw No Bet
asian_prob(grid, +0.5, "home", odds) == p.dc_1x  (bij dezelfde koers)    # AH +0.5 = Double Chance 1X
asian_prob(grid, +0.5, "away", odds) == p.dc_x2                          # AH +0.5 = Double Chance X2
```

Een handicap van +0.5 wint bij winst **en** bij gelijkspel — dat ís Double Chance; een handicap van
0.0 geeft bij gelijkspel de inzet terug — dat ís Draw No Bet. Nagerekend op het scoregrid komen ze
tot op zes decimalen uit.

**Dit betekent dat §1a stap 2 tot 29 aug 2026 geld weggooide.** Double Chance werd daar apart
gekocht via `fetch_event_markets`, à **2 credits per wedstrijd**, terwijl dezelfde bet voor
1 credit per héle competitie in de spreads-respons zat. De meting van 15 aug die DC en BTTS op
"30 credits per bet" zette, mat dus niet dat DC weinig oplevert — ze mat dat DC via de duurste
mogelijke weg werd ingekocht. Koop Double Chance nooit meer los; lees hem uit de ±0.5-lijn.

Bij het rapporteren: noem de bet zoals hij bij de bookmaker heet. Een +0.5 die je als Double
Chance publiceert, noteer je als `Double Chance` met de handicaplijn erbij in `notes`, zodat de
gebruiker hem terugvindt op de site waar hij hem speelt.

Gebruik **`fetch_league_fixtures`**, niet `fetch_league_odds`: die tweede leest de "Next matches"-
tabel en die toont er maar vijf. Op 15 aug had de Championship acht duels; drie zouden zonder 1X2
zijn gebleven. De fixtures-pagina geeft ze alle acht — gemeten op alle acht competities van die dag,
32 van de 32 wedstrijden gedekt, nul credits.

**Bepaal aan het begin van de run je plafond, verdeel het, en houd je eraan:**

```python
from scripts.oddsapi import CreditGuard, suggest_cap, split_budget
cap = suggest_cap(remaining_uit_api_check, dagen_tot_de_maandwissel)   # 2 runs per dag
n_spreads, n_totals = split_budget(cap, len(comps_met_sport_key))
guard = CreditGuard(cap=cap)
```

**Verdeel vóórdat je uitgeeft — de doelpuntenmarkt is een reservering, geen restpost**
(toegevoegd 30 aug 2026, op verzoek van de gebruiker). `split_budget` legt vooraf vast hoeveel
competities `spreads` krijgen en hoeveel `totals`. De volgorde van uitgeven verandert niet —
spreads blijft stap 0 — maar het aantal ligt vast in plaats van dat de doelpuntenmarkt krijgt wat
er toevallig overblijft.

Waarom dat nodig was: aan het begin van de maand is het plafond groter dan het aantal competities
en blijft er vanzelf geld over voor `totals`. Aan het eind van de maand niet. Op **30 aug 2026**
gaf `suggest_cap(68, 2)` een plafond van 12 bij elf inkoopbare competities; "zoveel mogelijk"
betekende toen elf keer spreads en één credit over, dus de doelpuntenmarkt dong mee in **één van
de twaalf** competities. De marktbalans-controle hieronder werd gehaald, maar met de kleinst
mogelijke marge — en dat is de spiegel van 29 aug, toen negen van de elf competities alleen een
doelpuntenmarkt hadden en 12 van de 14 bets uit die ene markt kwamen. Beide keren was de scheve
uitkomst de inkoop en niet de analyse. Met `split_budget(12, 11)` → `(9, 3)` wordt dat 9 om 3.

Geef de credits daarna uit in deze volgorde, en stop zodra `guard.can_afford(...)` False geeft:

0. **De bulk-aanroep eerst, voor `n_spreads` competities** (3 credits per competitie: h2h +
   spreads + totals). Dit was tot 5 sep 2026 alleen `spreads` à 1 credit; sindsdien gaan
   `h2h` en `totals` in dezelfde aanroep mee, omdat het budget dat ruimschoots toelaat en de
   beste 1X2-prijs +1.84 pp edge oplevert (zie hierboven). Eén aanroep levert nu **vijf van de
   zes markten**: 1X2 op de beste prijs, Asian Handicap, Draw No Bet (de 0.0-lijn), Double Chance
   (de ±0.5-lijn) en Over/Under.

   ```python
   from scripts.oddsapi import fetch_bulk
   for comp in comps_op_datakwaliteit[:n_spreads]:
       if guard.can_afford(3):
           guard.record(fetch_bulk(sport_key[comp], ["h2h", "spreads", "totals"]), comp)
   ```

   **Bij een krap plafond valt de bulk terug op het oude gedrag.** Kun je geen 3 credits per
   competitie betalen, koop dan `spreads` en `totals` los zoals hieronder en laat `h2h` vallen —
   BetExplorer levert dan het gratis marktgemiddelde. `split_budget` rekent nog met 1 credit per
   competitie, dus deel het plafond in dat geval zelf door drie voordat je het erin stopt, en
   noteer in het runrapport dat de beste prijs deze run niet is opgehaald.
1. **`totals` los** (1 credit per competitie) voor de `n_totals` competities die **vandaag aan de
   beurt zijn** in de rotatie — alleen nog nodig voor competities die in stap 0 buiten de
   bulk-aanroep vielen; wie de bulk kreeg heeft zijn doelpuntenmarkt al binnen:

   ```python
   from scripts.oddsapi import rotate_for_day
   vandaag_aan_de_beurt = rotate_for_day(comps_op_datakwaliteit, date.today(), take=n_totals)
   ```

   Roteren en niet altijd dezelfde nemen: steeds de bovenste vier pakken betekent dat de andere
   structureel nooit een doelpuntenmarkt krijgen. Dat is precies de stille blinde vlek die §6b-5b
   moest wegnemen.

   **Bij een plafond van 1 credit gaat die ene credit naar `totals`, niet naar `spreads`** —
   `split_budget(1, n)` geeft `(0, 1)`. Dat is geen afrondingsfout. Asian Handicap, Draw No Bet en
   Double Chance zijn alle drie **uitkomstmarkten**, net als het gratis 1X2; een run die alleen
   spreads koopt heeft dus geen enkele doelpuntenmarkt en faalt de marktbalans-controle hieronder.
   Drie markten voor één credit is hier minder wáárd dan één markt die de enige van zijn soort is.
2. `btts` per wedstrijd (2 credits) **alleen als er daarna nog credits over zijn** — in de praktijk
   dus zelden. Double Chance staat hier met opzet níet meer bij: die zit sinds 29 aug in stap 0.

   **Wat "een kandidaat-edge" is, staat sinds 13 sep 2026 vast: de vereniging van beide schalen.**
   Een wedstrijd krijgt BTTS zodra minstens één selectie binnen de koersband óf de herijkte
   `NEAR`-drempel haalt (3.0 bij `FULL`, 6.0 bij `LIGHT` — de grens waarboven een kandidaat als
   `near_miss` het schaduwlogboek ingaat), óf de volle drempel op de **ruwe** schaal (8.0 / 16.0 —
   de grens die `zonder_herijking` vult). Van 6 t/m 12 sep 2026 is alleen de eerste lezing
   gebruikt, en dat sloeg precies de duels over die §5a wil meten: op 12 sep kregen twaalf duels
   met een ruwe edge boven hun drempel geen BTTS, terwijl het schaduwlogboek per wedstrijd de
   sterkste ruw kwalificerende selectie boekt — was BTTS daar de sterkste geweest, dan stond er
   een andere regel dan de beste. De vereniging is nooit krapper dan de oude lezing, dus de reeks
   blijft vergelijkbaar, en ze kost 1 credit per duel: op 13 sep dertien duels op een plafond van
   535.

   **Gevolg voor de pipeline: de analyse draait twee keer.** Eerst de vijf markten uit de bulk,
   dan de BTTS-inkoop op grond van `kandidaat_edge`, dan opnieuw met BTTS erbij. Dat kost rekentijd
   en geen credits. Koop BTTS dus niet vooraf voor de bovenste `MAX_DEEP_ANALYSES` duels — dat deed
   de routine t/m 11 sep, en dan is "toont al een kandidaat-edge" geen criterium maar een
   rangschikking.

   **En noteer het eerlijk in `markets_checked`.** Een duel dat de tweede ronde niet kreeg hoort
   `"BTTS": "niet opgevraagd — geen kandidaat-edge in dit duel"` te krijgen, níet "opgevraagd, maar
   geen boek noteerde deze markt". Dat onderscheid bestond al voor het creditplafond (zie de regel
   hierboven over "bekeken met een reden") en geldt hier net zo goed: op 13 sep stond er eerst bij
   23 van de 36 duels dat de markt was opgevraagd terwijl er geen credit aan was uitgegeven.
   `progress.py verify` bleef daar groen van — wat precies de reden is dat het opvalt noch
   automatisch wordt gevangen. Zonder dit onderscheid is van buitenaf niet te zien of een ontbrekende
   BTTS-regel betekent dat geen boek hem noteerde of dat de routine hem niet heeft gekocht.

### Waarom deze volgorde op 29 aug 2026 is omgedraaid

Van 23 t/m 29 aug stond `totals` bovenaan en `spreads` in de rotatie. De aanleiding was goed — van
de eerste 113 picks ging 78% over de uitkomst tegen 22% over doelpunten, terwijl de doelpuntenmarkten
beter renderden (ROI −10.5% tegen −19.9%) — maar de remedie sloeg door naar de andere kant. Op
29 aug kocht Run A `totals` voor alle elf competities en `spreads` voor twee, en het resultaat was
**12 van de 14 bets op Over/Under**. De gebruiker noemde dat "weer te eenzijdig", en terecht: dit is
niet de analyse die spreekt maar de inkoop.

De rekensom die de omkering afdwingt:

| Aanroep | Kosten | Markten eruit | Markten per credit |
|---|---|---|---|
| `fetch_totals` | 1 | OU | **1** |
| `fetch_spreads` | 1 | AH + DNB + DC | **3** |
| `fetch_event_markets(["double_chance","btts"])` | 2 **per wedstrijd** | DC + BTTS | ~0,1 |

Met `spreads` bovenaan heeft élke competitie vier markten (1X2, AH, DNB, DC) in plaats van twee
(1X2, OU), en de rotatie zorgt dat de doelpuntenmarkt om de dag terugkomt in plaats van de
handicapmarkt. Dat de doelpuntenmarkten beter renderen blijft staan; het antwoord daarop is niet
"koop alleen doelpunten" maar "zorg dat alle zes de markten kúnnen meedingen en laat
`selection_score` kiezen".

**Marktbalans is vanaf nu een controle op de inkoop, niet op de uitkomst.** Geen enkele run mag
voor de hele runlijst maar één soort markt kopen. Concreet: als `guard` klaar is, moet gelden dat
er minstens één competitie met een doelpuntenmarkt én minstens één met een uitkomstmarkt in de
run zit — is dat niet zo, dan is het plafond te krap voor deze runlijst en meld je dat in het
runrapport. Sinds 30 aug 2026 zorgt `split_budget` daar vooraf voor in plaats van achteraf: die
controle hoort dus altijd te slagen, en slaagt hij níet, dan is er iets mis met de verdeling en
niet alleen met het plafond. Meld ook **hoe ruim** hij slaagt — één competitie met een
doelpuntenmarkt op twaalf is iets anders dan drie op twaalf, en dat verschil is van buitenaf
alleen te zien als je het opschrijft.
Noteer per run in `data/run-state/` onder `credits` de verdeling `markten_gekocht`,
en in het runrapport de verdeling van de gepubliceerde bets over doelpunten- en uitkomstmarkten.
Dat is geen quotum op bets — bets forceren om een verdeling te halen is precies wat §1 verbiedt —
maar het maakt zichtbaar wanneer een scheve uitkomst uit de portemonnee komt en niet uit de data.

Een markt die je door het plafond niet hebt opgevraagd is **bekeken met een reden**, niet een gat:
noteer hem in `markets_checked` als `"BTTS": "niet opgevraagd — creditplafond van de run bereikt"`.
Zo blijft `progress.py verify` groen zonder dat de administratie liegt. Neem `guard.report()` op in
het runrapport onder "Bronstatus deze run".

**De scheve vergelijking die dit oploste (historie, sinds 5 sep 2026 verholpen).** Zolang 1X2 van
BetExplorer kwam en de handicaps van The Odds API, stond de uitkomstmarkt op een **marktgemiddelde**
tegenover een **beste prijs**. Een 1X2 verloor daardoor de `selection_score` van een handicap ook
als hij in werkelijkheid beter was, en het runrapport moest dat elke keer als "mogelijk artefact van
de prijsbron" vermelden. Sinds de bulk-aanroep hierboven staan alle markten op dezelfde voet en is
die waarschuwing niet meer nodig.

Wat er wél blijft: **voor een competitie zonder sportkey is BetExplorer nog steeds de enige
1X2-bron.** Noteer daar `odds_source` als marktgemiddelde met het aantal boeken erbij, vermeld dat
de bookmaker niet herleidbaar is, en houd er rekening mee dat de edge daar systematisch te laag
uitvalt — conservatief, dus geen risico op te veel bets, maar niet vergelijkbaar met een duel waar
de beste prijs wél bekend is. Meld in het runrapport welke competities in die categorie vielen.

### Welke markt je publiceert: `selection_score`, hoogste wint

Dezelfde onderliggende inschatting levert vaak op vier tot zeven markten tegelijk een edge op.
Gemeten op Viborg – AGF (14 aug 2026): 1X2 +17.6 · AH +0.5 +15.5 · DNB +15.2 · Double Chance +12.2 ·
AH +1.0 +8.8 · Over 2.5 +5.1 · BTTS ja +3.0. Dat zijn geen zeven bevindingen maar **één, zeven keer
uitgedrukt**. De 0-of-1-bet-regel blijft dus onverkort gelden: "de sterkste" betekent één selectie
per wedstrijd, niet één per markt.

Welke van die uitdrukkingen je publiceert, is **vastgesteld op 14 aug 2026 op verzoek van de
gebruiker** en niet langer aan de run:

```python
from scripts.model import selection_score
selection_score(edge_pp, my_prob, data_tier)      # = edge_pp × my_prob × (FULL 1.0 | LIGHT 0.5)
```

Van alle selecties die **alle acht de poorten** halen, publiceer je die met de hoogste score. Dit is
dezelfde formule als bij de topselectie in §5 — één weegregel voor beide, zodat de bet die je kiest
en de plek die hij in de shortlist krijgt niet uit elkaar kunnen lopen.

Waarom deze en niet een andere. Er waren vier redelijke lezingen van "Edge × Probability ×
Data-betrouwbaarheid", en op de wedstrijden van 14 aug wezen ze niet dezelfde kant op:

| Lezing | Viborg – AGF | Cercle – St.Truiden | Telstar – Sparta |
|---|---|---|---|
| hoogste edge in procentpunten | 1X2 | 1X2 | 1X2 |
| **Edge × kans, letterlijk (gekozen)** | **AH +0.5** | **AH +0.25** | **1X2** |
| hoogste rendement per euro | 1X2 | 1X2 | 1X2 |
| grootste Kelly-inzet | AH +0.5 | AH +0.25 | 1X2 |

Tot die datum deed de routine feitelijk de eerste, zonder dat ooit te hebben opgeschreven. De
gekozen regel geeft de voorkeur aan een hogere trefkans boven een paar procentpunt extra edge. Dat
is een keuze over risicobereidheid — die hoort bij de gebruiker en niet bij de data — maar er is
één inhoudelijk argument dat dezelfde kant op wijst: de bekende zwakte van dit model (het kent geen
competitiesterkte) verschuift kansmassa tussen *winst* en *gelijkspel*. Een 1X2 is daar maximaal
gevoelig voor, want een gelijkspel is dan puur verlies; een handicap +0.5 of een Draw No Bet is er
ongevoelig voor, want daar wordt een gelijkspel gewonnen of teruggegeven. Zolang die fout er is,
kiest deze regel dus ook de minst blootgestelde uitdrukking van dezelfde mening.

**Het gewicht 0.5 voor LIGHT is afgeleid, niet gekozen:** het is `EDGE_THRESHOLD_FULL /
EDGE_THRESHOLD_LIGHT` = 8.0 / 16.0 (tot 31 aug 2026: 3.0 / 6.0). Zwakke data moet al twee keer zoveel edge opleveren om mee te
mogen doen; diezelfde verhouding bij het rangschikken houdt de twee met elkaar in de pas.

Noteer in het runrapport bij elke gepubliceerde bet **welke selectie tweede werd en met welke
score**. Zonder dat is niet na te gaan of deze weegregel iets doet, en dan staan we over een maand
weer waar we op 14 aug stonden.

---

## 2. Anti-circulariteitsregel (hard, niet optioneel)

`my_prob` mag **nooit** afgeleid zijn van de odds waartegen je hem afzet. Doe je dat, dan meet
`edge = my_prob − implied_prob` alleen je eigen afwijking van de markt, zonder onafhankelijk
anker — een getal dat overtuigend lijkt en niets betekent.

Daarom: elke bet heeft **minstens één onafhankelijke kansinput** in `prob_sources`, en die mag
géén bookmaker of odds-aggregator zijn. Geldig zijn o.a. xG/xGA, rolling-xG, shot- en
big-chance-data, gepubliceerde modelkansen, goal averages, BTTS%/O-U-percentages,
home/away-splits, blessures/schorsingen van sleutelspelers.

Is er voor een wedstrijd géén enkele onafhankelijke input? → `data_tier = NONE` → **GEEN BET**.
Niet "LIGHT met lage confidence" — geen bet. Vermeld bij elk cijfer de bron. Niet gevonden =
schrijf "niet gevonden", nooit gokken.

**Een "gepubliceerde modelkans"-site is niet automatisch schoon.** De expliciete bookmaker/
aggregator-uitsluiting (Oddschecker, BetExplorer, The Odds API e.d.) vangt niet alles: sommige
voorspellingssites nemen odds of marktbeweging zelf al op als invoer voor hun "modelkans" — hun
getal is dan een verkapte afgeleide van de markt, ook al staat het niet op een bookmakerpagina.
Controleer de methodetekst van een nieuwe bron voordat je hem als onafhankelijk aanmerkt.
Concreet voorbeeld, ontdekt op 8 aug 2026: prognosist.com noemt zelf "team form, xG, odds and
market movement" als invoer voor zijn "Model probability" — daarom staat die bron in
`coverage.json` met `"blends_market_data": true` en telt hij niet als schone onafhankelijke input
op zichzelf. Twijfel je over een bron? Zoek de "methodology"/"how it works"-pagina op en lees hem,
net zo goed als je bij een cijfer de bron leest.

**Uitzondering: prijsjacht (besluit van de gebruiker, 16 dec 2026).** Prijsjacht voorspelt niets
zelf. Het vergelijkt de prijs van een Nederlandse bookmaker met de eerlijke prijs van Pinnacle, en
die vergelijking ís de methode. Voor picks met `strategie = "prijsjacht"` geldt deze paragraaf
daarom niet. `ledger.py` keurt ze op hun eigen regels (`_prijsjacht_checks`): ev ≥ 2%, koersband
1,30–6,00, en `book` en `bron_eerlijk` ingevuld. Voor alle andere picks blijft §2 onverkort staan.
Prijsjacht mag ook nooit een uitweg worden om een modelpick langs §2 te krijgen: een pick is óf
prijsjacht (eerlijke prijs van Pinnacle of de vertaler, geen eigen kans) óf model.

---

## 3. Pipeline — filter vóór de analyse, niet erna

### Stage -2 — Eén werkbranch (vóór alles, ook vóór het lezen van deze regels)

Elke sessie krijgt een eigen branchnaam, en de twee geplande taken lopen los van elkaar. Zonder
maatregel schrijven Run A en Run B naar twee takken die elkaars werk niet zien. Dat is geen
theoretisch risico:

- **9 aug 2026** — de scheduler wees naar een branch die zeven commits achterliep.
- **10 aug 2026** — Run A en Run B schreven allebei naar een eigen tak, allebei met echt werk erop.
  Run A startte op de tak van Run B en miste daardoor poort 5 (§1.5) en de vroeg-seizoenscorrectie
  (Stage 5), regels die Run A zelf de dag ervoor had toegevoegd. Er is een bet gepubliceerd en
  verstuurd die onder de volledige regelset niet had gemogen, en twee picks van de dag ervoor bleven
  onafgewikkeld omdat hun tak nooit is aangeraakt.

Daarom, als allereerste handeling van elke run:

```bash
git rev-parse --is-shallow-repository        # ZIE HIERONDER — doe dit eerst
git fetch --unshallow origin || git fetch origin
git branch -r
for b in $(git branch -r | grep -v HEAD); do
  echo "$b: $(git rev-list --count HEAD..$b) commits die hier nog niet zijn"
done
```

**Haal eerst de volledige geschiedenis op, anders meet je iets anders dan je denkt.** De container
krijgt de repo als **ondiepe kloon** aangeleverd (`--is-shallow-repository` → `true`, en dat was op
20 aug 2026 opnieuw zo, in een verse container). Bij een ondiepe kloon ontbreekt alles van vóór de
knip, en dus ook het punt waar twee takken uit elkaar zijn gegaan: `git merge-base main <tak>` geeft
**niets** terug en `rev-list --count HEAD..<tak>` telt élke commit van vóór de knip als "nog niet
hier". Het resultaat is een vals alarm dat er precies uitziet als het echte geval van 10 aug —
takken met tientallen "eigen" commits die er in werkelijkheid allemaal al in zitten.

Zo zag dat er op 20 aug 2026 uit, dezelfde repo, vóór en na één commando:

| | ondiep (60 commits lokaal) | na `--unshallow` (109 commits) |
|---|---|---|
| takken met "eigen" commits | 7 van de 15 (3 t/m 39 stuks) | **0 van de 15** |
| `merge-base` met `main` | leeg | gewoon een commit |

Kost dit één extra opdracht per run, dan is dat het waard: zonder die stap doet elke run opnieuw
het handwerk van 19 en 20 aug (per tak de picks, de runrapporten en de scripts vergelijken) om
uiteindelijk vast te stellen dat er niets te mergen viel. Blijkt ná het unshallowen dat er tóch
takken met eigen commits zijn, dan is dat het echte geval en geldt alles hieronder onverkort.

Elke branch met méér dan 0 eigen commits wordt **gemerged**, niet weggegooid en niet vervangen.
"Pak gewoon de nieuwste" is expliciet fout: op 10 aug bevatten beide takken werk dat de ander niet
had, dus kiezen betekende hoe dan ook iets verliezen.

Bij conflicten:

| Bestand | Regel |
|---|---|
| `data/picks.jsonl` | **Vereniging.** Een pick die op één tak staat is een echte, gepubliceerde pick. Staat dezelfde id op beide takken, neem dan de versie die het meest weet — een afgewikkelde regel wint van `pending`. |
| `data/shadow.jsonl`, `data/calibration.jsonl`, `data/context-log.jsonl` | **Vereniging, per regel.** Zelfde redenering als bij `picks.jsonl`: het zijn metingen. Zie de waarschuwing hieronder — dit zijn precies de drie die vergeten worden. |

**Op de vereniging bestaat één uitzondering, en zonder deze alinea maakt de volgende merge hem
stil ongedaan.** Een rij die met opzet is **verwijderd omdat hij een dubbeltelling was**, hoort
niet terug te komen. Op 7 nov 2026 zijn vier rijen uit `shadow.jsonl` gehaald: Canada – Peru,
Croatia – England, Estonia – Luxembourg en Switzerland – Slovenia van 3 oktober, alle vier in de
categorie `underdog`. Elk van die vier stond er twee keer in — één keer via de `near_miss`-route
en één keer via `poort8_geblokkeerd` — en §1e punt 2 verbiedt dat met zoveel woorden ("nooit
dezelfde selectie twee keer"). De oorzaak is op 4 oktober in `shadow.py collect` gerepareerd; de
rijen zelf bleven staan tot Run D ze op 7 november vond.

De verwijderde id's zijn de **kale** vorm (`shadow-2026-10-03-c-canada---peru` en de drie andere);
de bewaarde zijn die met de `-p8-0`-suffix, want dat is de rij die de huidige `collect` zou
schrijven. Oudere takken dragen nog alle acht. **Vul ze bij een merge dus niet aan.** Loopt het
mis, dan valt het op: de dubbelcontrole van `scripts/meta.py integriteit` meldt ze opnieuw als
`FOUT`, en dat is het vangnet dat deze alinea niet hoeft te vervangen.
| `data/source-health.json`, `data/coverage.json` | **Vereniging.** Beide runs hebben echt gemeten; bewaar beide waarnemingen naast elkaar in `detail` in plaats van er een te laten winnen. |
| `prompts/_shared-rules.md`, `scripts/*` | De **nieuwste** versie wint. Regels en rekencode zijn geen metingen. |

**Controleer alle vijf de logboeken, niet alleen `picks.jsonl`** (toegevoegd 27 sep 2026). Deze tabel
noemde tot die datum `picks.jsonl`, `source-health.json` en `coverage.json`, en dat las als de
volledige lijst. Het gevolg is diezelfde ochtend gemeten: **Run A controleerde per record alleen de
pick-id's, vond niets, en concludeerde dat er niets te verenigen viel. Run B liep daarna alle vijf de
logboeken na en vond in `data/shadow.jsonl` vijf rijen van Run A van 19 september die `main` nooit
heeft gekregen** — Hibernian – Aberdeen, Korona Kielce – Raków, Paris FC – Straatsburg, Stuttgart –
Dortmund en Wrexham – Southampton, alle vijf `failed_gate = herijking` en alle vijf nog `pending`, uit
tak `claude/zealous-edison-elu4ga`. Vijf afgewikkelde schaduwrijen zijn bij de aantallen van §6d geen
detail: de `herijking`-reeks stond die dag op 47 gevallen, dus dit is ruim tien procent ervan.

Twee dingen die daaruit volgen:

1. **Een controle op `picks.jsonl` alleen is geen controle.** De gepubliceerde bets zijn juist het
   bestand dat het minst vaak uiteenloopt, want elke run raakt het bewust aan. De logboeken die een
   script bijwerkt (`shadow.jsonl`, `calibration.jsonl`, `context-log.jsonl`) lopen ongemerkt uiteen.
2. **Vergelijk op de inhoud en niet op de commitgraaf, ook ná een `--unshallow`.** Tak `elu4ga` telde
   na het unshallowen **0** eigen commits en zág er dus schoon uit, terwijl er vijf metingen op
   stonden die hier ontbraken. "0 eigen commits" is een uitspraak over de graaf; alleen een
   vergelijking per regel is een uitspraak over de metingen.

Lees deze regels pas ná de merge opnieuw: vóór de merge kun je een oudere versie van dit bestand in
handen hebben dan er in de repo bestaat. Kom je uit op een andere branch dan de scheduler noemt, meld
dat dan bovenaan het runrapport én in de notificatie — anders blijft het elke run handwerk.

Controleer na de merge of `picks.jsonl` openstaande picks bevat van een run die op de andere tak
nooit is afgewikkeld. Die horen bij Stage 0.

Deze stap ruimt op wat al uiteen is gelopen. Dat er niets nieuws bij komt, regelt §6a: je pusht
aan het eind naar `main`, niet naar de tak die deze sessie toevallig kreeg toegewezen. De twee
horen bij elkaar — Stage -2 alleen betekent dat je elke run opnieuw hetzelfde opruimwerk doet.

### Stage -1 — Onderbreking en hervatting (Claude-limiet)

Een sessie kan halverwege stoppen doordat de gebruiker zijn Claude-gebruikslimiet raakt. Zonder
maatregel begint de volgende poging weer bij wedstrijd 1 — met een cap van 30 tot 35 duels is dat
zonde van precies het werk dat al gedaan was. Daarom, **vóór Stage 0**:

```python
from datetime import date
from scripts.progress import load_or_start, is_completed, is_done, mark, save, mark_completed

state = load_or_start(RUN_ID, date.today())
```

- `is_completed(state)` is waar → deze run is vandaag al helemaal afgerond (rapport geschreven,
  picks gecommit). Stop meteen, doe niets — anders analyseer je dezelfde dag twee keer.
- `state["resumed_count"] > 0` → dit is een hervatting. Meld dat bovenaan het runrapport in één
  zin ("hervat om HH:MM na onderbreking, N competities al gedaan"). Geen drama, geen aparte
  sectie — gewoon vermelden.

  **Dat getal was tot 16 oktober 2026 niet te vertrouwen, en de bestanden van vóór die datum zijn
  dat nog steeds niet.** `load_or_start` verhoogde de teller bij **elke aanroep** op een bestaand
  voortgangsbestand, en één run roept hem meerdere keren aan: hier in Stage -1, daarna elk script
  dat de state nodig heeft (het publiceren, het afsluiten). De teller mat dus het aantal
  **aanroepen** en niet het aantal **hervattingen**. Op 16 oktober stond hij aan het eind van een
  ononderbroken Run B op 3, en over `data/run-state/` staan **88 bestanden met een waarde boven
  nul** terwijl vrijwel geen van die runs werkelijk is hervat.

  Waarom dat meer is dan een onzuiver cijfer: de regel hierboven zegt dat je bij `> 0` bovenaan het
  runrapport een hervatting meldt. Dat is dan een **onware mededeling**, en een teller die te hoog
  staat klaagt niet — dezelfde stille faalvorm als het Serie B-id (§run-b.md), `calibration.py
  settle` (§6b-5c) en de verhuisde BetExplorer-slug van Série A (16 okt).

  **Gerepareerd op 16 oktober 2026.** `progress.resumed_count` is nu **afgeleid** in plaats van
  opgeteld: `progress.session_id()` bepaalt in welke sessie je draait (de container-id, met de
  sessie-id en de kernel-identiteit als terugval), `state["sessies"]` houdt die id's bij, en
  `resumed_count = len(sessies) - 1`. Tien aanroepen binnen dezelfde sessie veranderen niets; een
  nieuwe sessie die hetzelfde bestand oppakt is een hervatting. Dat maakt `load_or_start` ook
  idempotent, wat een eis van zichzelf is. De tien gevallen staan in een zelftest:

  ```bash
  python3 scripts/progress.py selftest     # geen netwerk, geen repo nodig
  ```

  Twee dingen vallen daarbij bewust de **onderschattende** kant op, en dat is de juiste richting:
  is de sessie niet te bepalen, dan vallen alle aanroepen samen en blijft de telling op 0; en een
  voortgangsbestand van vóór de fix begint op 0 met zijn oude getal bewaard onder
  `resumed_count_voor_de_fix`. Liever geen melding dan een onware, en `competitions` laat hoe dan
  ook zien wat er al gedaan was.

  **Lees een `resumed_count` van vóór 16 oktober 2026 dus als een aantal aanroepen**, niet als
  hervattingen. `progress.py show` zegt dat er zelf bij: een bestand zonder `sessies` wordt met die
  waarschuwing afgedrukt. De oude getallen zijn niet herschreven — ze staan in tientallen oude
  runrapporten en zijn daarmee historie, geen meting.
- Loop je vervolgens door de runlijst (Stage 4/5): sla een competitie over met `is_done(state,
  naam)` als hij al in het voortgangsbestand staat, en verwerk alleen wat nog ontbreekt.
- **Commit en push het voortgangsbestand na elke afgeronde competitie** (`mark(...)` gevolgd door
  `save(...)`), niet pas aan het eind. Dit is de kern van hervatten: zonder tussentijdse commit
  overleeft niets een afgebroken sessie, want de container wordt weggegooid zodra hij stopt.
- Aan het eind van Stage 6, ná de normale vastlegging (rapport, picks, source-health, push): roep
  `mark_completed(state)` en `save(state)` aan. Dat is het signaal voor een eventuele latere
  aanroep diezelfde dag dat er niets meer te doen is.

`data/run-state/` staat **niet** in `.gitignore` (in tegenstelling tot `data/cache/`) — dit
bestand moet juist wél overleven tussen sessies, dat is zijn hele functie.

### Stage 0 — Afwikkelen (vorige runs)

```bash
python3 scripts/ledger.py open     # wat mag er af? beslist op de status van de bron (§0)
python3 scripts/shadow.py open     # dezelfde regel, dezelfde module
```

Beide geven per regel de reden erbij ("bron meldt afgelopen — 3 - 0" of "bron meldt nog niet
afgelopen"). Werk ze bij via `scripts/ledger.py settle` en `scripts/shadow.py settle`. **Wikkel de
echte picks en de schaduwpicks in dezelfde run af** — dat ze uiteenliepen is precies waar de
statusregel van §0 voor is gemaakt.

Reken 1X2, Double Chance, Draw No Bet, O/U en BTTS af op de stand **na 90 minuten inclusief
blessuretijd** (§6d), ook al meldt de bron een latere eindstand. Blessuretijd telt dus gewoon mee —
een doelpunt in de 90+4' is een doelpunt; wat niet meetelt is verlenging en strafschoppen. Zonder deze stap is de kwaliteit van de routine niet meetbaar.

#### Slotkoersen vastleggen (toegevoegd 3 dec 2026, op verzoek van de gebruiker — geldt voor Run A, B en C)

```bash
python3 scripts/closing.py capture     # elke pick sinds CAPTURE_FROM zonder slotkoers, aftrap voorbij
python3 scripts/closing.py stats       # CLV over de reeks, met t-waarde
```

**Waarom.** §9 noemt de slotkoers de snelste uitkomstmaat die deze repo kan hebben: vijftig bets met
een slotkoers zeggen ongeveer evenveel als vijfhonderd bets rendement. Hij ontbrak niet door geld
maar door een veld en een moment. The Odds API bewaart in het betaalde plan een momentopname per vijf
minuten, dus Stage 0 haalt de dag erna de stand van één minuut vóór de aftrap op. Er is **geen extra
run rond de aftrap** nodig.

**Wat het doet.** Per pick zoekt het event op competitie + exacte aftraptijd, vraagt de markt van de
pick op (bij AH en O/U met de alternatieve lijnen erbij, want Pinnacle sluit op één hoofdlijn) en
schrijft een `closing`-blok in `data/picks.jsonl`: Pinnacle op **exact dezelfde lijn** met
margevrije kans, de marktmediaan, de beursprijs, en `clv = odds × p_fair − 1`. Kosten: 11 tot 21
credits per pick, gemeten op 3 dec 2026 (twee picks, 42 credits). Een volle zaterdag blijft ruim
onder het standaardplafond van 400.

**Regels:**

1. **Draai het in élke run, na het afwikkelen.** Het pakt alle picks die nog geen slotkoers hebben,
   ongeacht welke run ze publiceerde, net als `ledger.py open`. Twee runs op één dag kunnen elkaar
   dus niet dubbel laten betalen: een pick met een `closing`-blok wordt overgeslagen.
2. **Een status anders dan `ok` is een meting, geen storing.** `geen_sportkey` (Eerste Divisie,
   Tsjechië, Kroatië, Hongarije, Roemenië, de meeste interlands), `geen_event`,
   `geen_pinnacle_op_deze_lijn` en `geen_lijn` blijven staan zoals ze zijn. Niet opnieuw opvragen en
   niet als actiepunt melden. Alleen `fout` (HTTP of quota) mag een volgende run opnieuw proberen:
   verwijder dan het blok van die ene pick en draai `capture` nog eens.
3. **Nooit terug in de analyse.** De slotkoers komt ná de beslissing. Hij meet de selectie en mag
   nooit in `my_prob`, een poort, een drempel of `selection_score` terechtkomen — dat is §2 in zijn
   zuiverste vorm. Wie er ooit een parameter op wil verzetten, legt dat eerst als besluit voor
   (§9, rem 3).
4. **Terugwerkend vastleggen is een besluit van de gebruiker.** `CAPTURE_FROM` staat op 1 dec 2026.
   De oudere picks (625 stuks sinds aug) kosten ongeveer 11.000 credits; `capture --since` doet dat,
   maar alleen op uitdrukkelijk verzoek.
5. **In het runrapport**, onder "Afwikkeling": één regel met het aantal vastgelegde slotkoersen en
   hun status, en per afgewikkelde pick de CLV naast de uitslag. Dat hoort bij de eerste vraag
   hieronder: een bet die verliest met een CLV van +4% was een goede bet met pech, een bet die wint met
   −6% was een slechte bet met geluk. Lees de reeks (`closing.py stats`) pas vanaf ~30 gevallen (§6d).
6. **Voorbehoud bij Pinnacle.** The Odds API haalt Pinnacle van de publieke website, met mogelijke
   vertraging. Een Pinnacle-prijs die langer dan 30 minuten vóór de aftrap is bijgewerkt, krijgt
   `oud = true` en telt in `stats` niet mee voor de Pinnacle-CLV. De marktmediaan staat er altijd
   naast als tweede maat.

#### Kijk ook naar de uitslagen, niet alleen naar won/lost (toegevoegd 12 okt 2026, op verzoek van de gebruiker)

**Afwikkelen is tot deze datum een boekhoudkundige stap geweest: koers, uitslag, vinkje, door.**
De uitslagen van gisteren zijn het enige harde signaal dat deze routine krijgt, en ze werden
alleen als rij in een tabel gebruikt. De gebruiker:

> *"En voortaan: iets meer reflectie bij uitslagen die je doorrekend van de vorige dag."*

Loop daarom bij elke afgewikkelde pick — en bij de schaduwrijen als groep — deze vier vragen na,
en schrijf het antwoord op waar het thuishoort: **feitelijk in het runrapport onder "Afwikkeling",
in gewone taal in het dagrapport van §6c.**

1. **Klopte de redenering, of klopte alleen de uitkomst?** Een Under die wint op 0–0 terwijl het
   model 2,9 doelpunten verwachtte, is gewonnen **en** verkeerd ingeschat. Een 1X2 die verliest
   terwijl de ploeg driemaal de lat raakte, is verloren en níet verkeerd ingeschat. Noem dus naast
   het resultaat de werkelijke uitslag tegen de eigen `lambdas`: zat de wedstrijd in de buurt van
   wat er was voorspeld, of niet? Dit is de kern van de vraag, want de routine selecteert op haar
   eigen schatting en niet op haar eigen winst.
2. **Deed de poort die hem tegenhield zijn werk, in dít geval?** De schaduwrijen van gisteren
   zeggen dat per rij, en dat is vaak leerzamer dan de gespeelde bets: een poort die een winnaar
   tegenhield op een wedstrijd die precies liep zoals voorspeld, is een andere waarneming dan een
   poort die een winnaar tegenhield op een wedstrijd die volledig uit de hand liep.
3. **Zat er een patroon in de dag dat geen toeval kan zijn?** Vijf van de vijf Unders die wonnen,
   of alle verliezers in dezelfde competitie, of drie keer een uitslag met vier doelpunten meer
   dan voorspeld. Noem het, met het aantal erbij.
4. **En dan de rem erop: wat betekent dit NIET?** Eén dag is geen reeks. §6d eist ~30 gevallen
   voordat een reeks gelezen mag worden en dat geldt hier onverkort — deze reflectie is er om te
   zien wát er gebeurde, niet om een drempel, een gewicht of een poort te verzetten. Schrijf dus
   bij elk patroon van vraag 3 hoe groot het is en waar het in de lopende reeks past. Een run die
   op grond van gisteren een parameter aanraakt, maakt precies de fout die §6d en §1g beschrijven.

**Wat dit niet is.** Geen aparte sectie met een eigen kopje per pick, en geen verhandeling bij een
dag waarop er niets te zeggen valt — "zes van de tien gewonnen, alle zes op wedstrijden die binnen
een halve goal van de voorspelling bleven" is een volledige reflectie. Het verschil met de oude
situatie is dat de uitslag zelf wordt gelezen in plaats van alleen geteld.

### Meetstand — geldt vanaf 7 dec 2026 tot de gebruiker hem opheft (Run A en B)

**Besluit van de gebruiker, 6 dec 2026**, na drie metingen op één dag:

- Fotmob geeft sinds 2 dec 401, dus de xG-methode van §1 heeft geen invoer en poort 5 is niet te
  halen.
- De terugwerkende slotkoersen geven een CLV van −1,9% over 528 bets (t = −5,9).
  Zie `runs/2026-12-06-slotkoersen-terugwerkend.md`.
- De backtest van de gratis route geeft geen enkele opzet met een CLV ≥ 0 na marge.
  Zie `runs/2026-12-06-backtest-gratis-route.md`.

Zijn woorden: *"B en C parallel"*, *"doe maar 1 en 2 en zodat ik het haal binnen de credits"*.

**Wat de meetstand is.** Run A en B draaien weer, maar **publiceren niets**. Ze rekenen één methode
door, leggen wat de lat haalt vast in de schaduw, en laten van de sterkste selecties de slotkoers
ophalen. Zo groeit er elke dag een CLV-reeks zonder dat er geld op staat.

1. **Niets in `picks.jsonl`** (tot en met 31 december 2026; daarna zie "Vanaf 1 januari 2027" hieronder). Ook niet als een selectie alle andere poorten haalt. Het dagrapport
   zegt bovenaan "Meetstand — geen bets" en verwijst naar deze paragraaf.
2. **Kansen.** `scripts/meetstand.py`:
   - `xg_proxy_probs(comp, thuis, uit, dag)` **selecteert**. Dat is de schoten-xG-methode,
     uitweg (c).
   - `split_probs(...)` wordt **ernaast gelogd** (`p_split` → `edge_split`). Dat is de
     splitsmethode, uitweg (b). De backtest liet zien dat die geen informatie draagt; ze telt
     daarom niet mee voor de selectie, maar staat in elke rij zodat Run D haar live kan
     naleggen.
   - Competities zonder schoten bij football-data.co.uk (KKD, CZE, HRV, HUN en de extra
     bestanden) rekent de meetstand **niet** door. Label ze `meetstand: geen schoten`. Dat is een
     gat in de meting, geen storing en geen actiepunt.
3. **Fixtures en prijzen.** Fixtures via BetExplorer en The Odds API `/events` (0 credits), omdat
   Fotmob dicht is. Prijzen zoals altijd (§1a): The Odds API bulk, BetExplorer voor 1X2 waar geen
   sportkey is.
4. **Lat en poorten.**
   - Edge op de schoten-xG-methode ≥ `meetstand.LAT_PP` (12,0 pp): één methode, dus vier punten
     boven §0.
   - Koersband 1,30–6,00 zoals altijd.
   - Poort 5 krijgt het label `niet meetbaar (meetstand)`; poort 7 (context) idem zolang Fotmob
     dicht is.
   - Hoogstens één rij per duel: de hoogste `selection_score`.
5. **Wegschrijven.** Elke rij via `meetstand.shadow_row(...)` naar `data/shadow.jsonl`, met
   `failed_gate = "meetstand"`. Daarna `meetstand.mark_top(rijen_van_deze_run)`: de beste
   `MAX_METEN_PER_RUN` (3 sinds 16 dec 2026, was 5) krijgen `meten: true`. Alleen die rijen
   krijgen een slotkoers.
6. **Stage 0 van de volgende run**, na het afwikkelen:

   ```bash
   python3 scripts/closing.py capture            # echte picks (er komen er geen bij, maar oude kunnen openstaan)
   python3 scripts/closing.py capture --shadow   # de gemarkeerde schaduwrijen
   python3 scripts/closing.py stats --shadow     # de meetreeks, in het runrapport
   ```

7. **Credits.** Sinds 16 dec 2026 (prijsjacht erbij): tot 3 + 8 gemarkeerde rijen per run, dus tot
   ~22 per dag × ~13 credits is ~290 per dag, plus ~50 voor de gewone inkoop. Dat is ~10.500 per
   maand van de 20.000.
   `closing.py` stopt vanzelf onder een stand van 2.500 (`DEFAULT_RESERVE`), zodat de runs hun
   eigen koersen altijd kunnen blijven inkopen. Op 1 januari staat het weer op 20.000.
8. **Wat je ermee meet.** De backtest voorspelt voor de schoten-xG-selectie een CLV rond −1,4%,
   en rond 0% alleen bij edges van 16 pp en meer. Ligt de live reeks na ~30 gemarkeerde rijen
   daar duidelijk boven, dan is dat nieuws. Ligt hij erop of eronder, dan bevestigt het de
   backtest. Leg de vraag wat daarna in beide gevallen één keer voor aan de gebruiker (§9, rem 3).
9. **Opheffen doet alleen de gebruiker.** Komt Fotmob terug, ga dan **niet** stil terug naar
   publiceren: meld het en laat de meetstand staan tot er een besluit is.

##### Punt 8 is op 27 december 2026 BEANTWOORD: de meting loopt door tot en met 31 december 2026

**Stel de vraag van punt 8 niet opnieuw vóór 1 januari 2027.** Run A van 27 december stelde vast
dat de reeks de ~30 van punt 8 had gehaald — **34 gemarkeerde rijen met een slotkoers, CLV −1,9%
(t = −1,80), slotkoers verslagen in 32,4%** — en dat is het bevestigingsgeval: de backtest van
6 december voorspelde voor deze methode een CLV rond −1,4%. Drie uitwegen zijn voorgelegd (laten
lopen, stoppen ten gunste van prijsjacht, of de lat van 12,0 naar 16,0). De gebruiker, op
27 december:

> *"Laat de meting nog maar lopen tot einde jaar"*

Wat daarmee vastligt:

1. **Niets verandert aan de opzet.** `meetstand.LAT_PP` blijft 12,0, `MAX_METEN_PER_RUN` blijft 3,
   en punt 1 t/m 7 hierboven gelden onverkort. Run A en B blijven elke dag doorrekenen, schaduwen
   en markeren, en publiceren uit dit spoor niets.
2. **De meting heeft nu een einddatum: 31 december 2026.** Dat is nieuw — tot 27 december liep ze
   "tot de gebruiker haar opheft" en nu loopt ze tot een datum. De eerstvolgende run **op of na
   1 januari 2027** legt de vraag opnieuw voor, met de stand van dat moment, en wacht daarop. Dat
   is dezelfde constructie als `sides.LAPSES_ON` op 25 september 2026: een datum in plaats van een
   open vraag, zodat niemand hem elke dag opnieuw stelt en niemand hem vergeet.
3. **Een run heft de meetstand op 1 januari NIET zelf op.** Punt 9 blijft staan en gaat vóór: ook
   als de reeks dan dieper in het rood staat, blijft de meetstand draaien tot er een besluit is.
   Een datum is een aanleiding om de vraag te stellen, geen automatisme — dezelfde terughoudendheid
   die §1e voor poort 8 voorschrijft.
4. **Noem de stand gewoon in het runrapport** onder "Stand van het logboek", zoals elke andere
   reeks, en schrijf er tot 31 december bij dat de vraag beantwoord is en wanneer hij terugkomt.
   Zet hem tot die datum **niet** in `todo` van het dagrapport: een genomen besluit is geen
   openstaande vraag (dezelfde regel als bij `API_FOOTBALL_KEY` in §3 en bij poort 8 in §1e).
5. **Wat er op 1 januari verder verandert en wat de vraag makkelijker maakt:** het maandtegoed van
   The Odds API gaat dan terug naar 20.000, dus de keuze tussen de twee sporen is op dat moment
   geen creditkeuze. Ze gaat over waar de aandacht heen moet.

##### Vanaf 1 januari 2027 staan de meetrijen als "analysebets op papier" in het dagrapport

**Besluit van de gebruiker, 30 december 2026** (§6h): het rapport toont voortaan twee soorten bets,
op analyse en op prijs. De meting loopt daarvoor door na 31 december, met dezelfde lat, hetzelfde
aantal, en **met geld**. De gebruiker, dezelfde dag: *"Vanaf 1 januari ook geld op de analysebets en
hou in de eerlijke stand separaat bij. Maar verander de inzet naar 1 euro."* Dit beantwoordt de vraag
uit punt 2 hierboven; stel hem op 1 januari dus **niet** opnieuw.

Dit gaat vóór regel 1 van de meetstand, maar alleen voor de gemarkeerde rijen:

```python
meetstand.mark_top(rijen)                                   # de beste 3 per run
picks, schaduw = meetstand.to_picks(rijen, captured_at=NU_ISO, bron_van=BOEK_VAN_RIJ)
# picks   -> scripts/ledger.py add  (strategie = "analyse", gekeurd op de lat van 12,0 pp)
# schaduw -> data/shadow.jsonl      (failed_gate = "meetstand", zoals altijd)
```

- Een selectie staat nooit in allebei de bestanden. Afwikkelen en de slotkoers gaan zoals bij elke
  pick, dus via `closing.py capture` zonder `--shadow`.
- **Inzet €1 per bet, voor analyse én prijs** (`prijsjacht.eenheid_euro`). Bets uit 2026 houden in
  het logboek hun €5. Hooguit 3 + 3 bets per run, dus €12 per dag over Run A en B.
- Mag dezelfde wedstrijd in beide lijsten staan? Ja. Het rapport zegt dat er dan bij.
- Zet in `data/run-state/` bij de wedstrijd `bet: true` en het `pick_id`, en houd `calibration` bij.
- Bij 30 afgewikkelde analysebets met een slotkoers legt Run D stand en CLV één keer voor.
- De poorten 5 en 7 blijven niet meetbaar zolang Fotmob dicht is. Dat staat in `dekking`.

#### Prijsjacht — tweede spoor van de meetstand, sinds 16 dec 2026 het hoofdexperiment

**Besluit van de gebruiker, 16 dec 2026** (*"Bouw je dan ook de vertaler?"*), na de eerste meting:
44 signalen waar Unibet NL ≥ 2% boven de eerlijke Pinnacle-prijs zat, CLV +2,8% (t = 3,1), oplopend
met de edge. Zie `runs/2026-12-16-prijsjacht-unibet-nl.md`. Geen eigen voorspelling.

10. **Wat de run doet.** Op de koersen die de run toch al koopt (bulk `h2h,spreads,totals`, regio
    `eu`), voor elk duel:

    ```python
    from scripts import prijsjacht
    sigs  = [s for ev in events for s in prijsjacht.signals(ev)]   # Unibet NL ≥ 2% boven eerlijk
    rows  = prijsjacht.shadow_rows(sigs, day=DAG, run=RUN, competition=COMP)   # max. 1 per duel
    prijsjacht.mark_top(rows)        # de 8 hoogste EV per run krijgen meten: true
    # rows erbij in data/shadow.jsonl
    ```

    De eerlijke prijs komt van Pinnacle als die precies dezelfde markt en lijn noteert. Anders komt
    hij van `scripts/vertaler.py`, die λ thuis/uit fit op de Pinnacle-prijzen en daarmee elke lijn
    prijst. Gemeten op 99 duels: afwijking 0,3 pp van Pinnacle's eigen handicap.
11. **Alleen Unibet NL.** Van de Nederlandse bookmakers van de gebruiker staat alleen `unibet_nl` in
    The Odds API, en die levert daar alleen 1X2 en Over/Under. Zet in het dagrapport bij de
    signalen deze waarneming van de gebruiker: **Betcity, Hommerson en Oranje Casino lopen meestal
    gelijk met Unibet; bij Holland Casino, bet365, Circus en Toto zelf kijken.**
12. **Niets publiceren, wel tonen.** Het blijft de meetstand: niets in `picks.jsonl`. Het dagrapport
    toont de prijsjachtsignalen van de dag wél in een kort lijstje: duel, selectie, prijs, hoeveel
    boven eerlijk. Bovenaan staat "meetsignalen, geen advies". De gebruiker beslist zelf wat hij
    ermee doet.
13. **Meten.** De slotkoers gaat via dezelfde `closing.py capture --shadow` als het eerste spoor.
    Run D leest de twee sporen apart: `methode = "prijsjacht"` tegen `methode = "schoten_xg"`.
    De verwachting uit de meting van 16 dec: CLV rond +2 à +3%. Let op: die meting gebruikte prijzen
    van 08:00 UTC, en de runs draaien rond 02:30–03:30 UTC.

#### Prijsjacht met echte bets — vanaf 17 dec 2026 (besluit van de gebruiker, 16 dec 2026)

*"Direct. Dat wil ik. Zodat we in het restant van december gaan testen met echte bets."* Dit gaat
vóór regel 1 en 12 van de meetstand, maar **alleen voor prijsjacht**. Schoten-xG blijft schaduw.

14. **Welke signalen een bet worden.** Na regel 10:

    ```python
    picks = prijsjacht.to_picks(sigs, day=DAG, run=RUN, competition_of=..., captured_at=NU_ISO)
    # max. 3 per run (BETS_PER_RUN), max. één per duel, alleen duels binnen 36 uur, hoogste ev eerst
    # via scripts/ledger.py add naar data/picks.jsonl (die keurt ze op _prijsjacht_checks)
    ```

    De overige signalen gaan als schaduw met `meten: true` door (regel 10). Een duel dat een bet
    wordt, komt niet óók als schaduwrij in het logboek.
15. **Vaste inzet: 1 eenheid per bet = €1 vanaf 1 januari 2027** (besluit van de gebruiker, 30 dec
    2026); de verliesgrens van −50 eenheden is dan −€50. Tot en met 31 december gold 1 eenheid = €5. Besluit van de gebruiker, 16 dec 2026: testbudget €500,
    eenheid 1%. Toon in het dagrapport en de notificatie bij elke bet "inzet €5", en de lopende stand
    in eenheden én euro (1 eenheid = €5). De verliesgrens van regel 18 is dus −50 eenheden = −€250. Maximaal 6 bets per dag over Run A en B. Geen hogere inzet
    bij een groter signaal.
16. **In het dagrapport**, bovenaan: de bets met duel, selectie, prijs bij Unibet NL, hoeveel boven
    eerlijk, en de clusterzin van regel 11. Zet er ook bij dat de prijs gemeten is om het tijdstip
    in `odds_captured_at` en dat hij sindsdien bewogen kan zijn: **de gebruiker zet alleen in als
    de prijs bij zijn bookmaker nog minstens even hoog is.** In de notificatie (§7) komen de bets
    als eerste regel.
17. **Afwikkelen en meten** gaat zoals bij elke pick: `ledger.py settle` en `closing.py capture`
    (de slotkoers van een prijsjachtpick wordt dus vanzelf opgehaald). `closing.py stats` toont
    `per strategie`: prijsjacht apart van het oude model.
18. **Stop- en doorgaregel, één keer voorleggen (§9, rem 3):**
    - Zodra er **30 afgewikkelde prijsjachtpicks met een slotkoers** zijn: is de gemiddelde CLV tegen
      Pinnacle **onder 0**, leg de gebruiker dan voor om te stoppen. Ligt hij erboven: doorgaan.
    - **Verliesgrens:** komt de lopende stand van de prijsjachtpicks op **−50 eenheden** (de helft van
      een testbudget van 100 eenheden), meld dat dan direct bovenaan het dagrapport en in de
      notificatie, los van de CLV.
    - Rendement over minder dan ~100 bets is ruis (rem 1 van §9). Lees dus de CLV, niet de winst.

### Stage 1 — Fixtures van vandaag
Bepaal zelf de actuele datum. Haal fixtures op; probeer meerdere bronnen (zie
`data/source-health.json` voor wat laatst werkte).

**"Vandaag" is het inzetvenster en niet de UTC-dag** (gewijzigd 24 sep 2026):

```python
from scripts.runwindow import days_needed, matches_for_run
fixtures = {d: fotmob.fetch_fixtures(d) for d in days_needed(DAY)}   # DAY en DAY + 1
per_comp = matches_for_run(DAY, fixtures, RUNLIST_IDS)               # {naam: [RunMatch, ...]}
```

Een wedstrijd hoort bij de run wiens inzetvenster hem nog kan bedienen: `[08:00 NL op de rundag,
08:00 NL een dag later)`. De gebruiker zet tussen 07:00 en 08:00 in (§0), dus alles wat ná 08:00
afgetrapt wordt is voor hem speelbaar en alles ervoor niet.

Tot deze datum las elke run "vandaag" als "UTC-datum is de rundag", en dat gaat precies mis bij
competities die in een Amerikaanse tijdzone spelen. Op 24 sep 2026 stond het enige duel van de Run
B-runlijst — Seattle Sounders FC – Real Salt Lake, MLS — op `2026-09-24T01:40Z`, oftewel **03:40
NL**; bij het eerste verzoek van die run was het al 89 minuten onderweg. De run van 23 september had
het duel gezien en opgeschreven als "hoort bij de run van morgen", en dat was net verkeerd om: het
hoorde bij de run van 23 september. Vandaag kostte dat één wedstrijd; op een volle MLS-speelronde
(tien tot veertien duels) kost het de hele ronde, en het runrapport ziet er dan normaal uit met een
nette nul erin.

Wat je van deze module moet weten:

- **Geen competitielijst en geen tijdzone-vlag.** Een Europese avondwedstrijd verschuift niet; alleen
  de band van 00:00 tot 08:00 NL gaat een dag naar voren, en dat is exact de band die onspeelbaar bij
  de run aankwam. De regel is daarom óók goed voor Run A en Run C (een CONCACAF-duel om 02:00 NL
  heeft hetzelfde probleem).
- **Twee daglijsten, geen extra verzoek.** `days_needed` geeft `DAY` en `DAY + 1`; die tweede haalden
  de runs toch al op, juist om deze reden.
- **`RunMatch.source_day`** zegt op welke daglijst het duel stond. Staat er `DAY + 1`, noem dat dan in
  het runrapport — anders leest de lijst als een gewone speeldag.
- **`RunMatch.playable = False`** betekent: al afgetrapt voordat de gebruiker kon inzetten. Zo'n duel
  hoort in het rapport als `GEEN BET` met de aftraptijd als reden, nooit als bet.
- **Eenmalig bij de overstap:** de eerste run die deze module gebruikt geeft `include_carry_over=True`
  mee. De band `[00:00, 08:00)` NL van de eigen rundag is anders door niemand bekeken — de oude regel
  gaf hem aan de run van vandaag (te laat) en dit venster aan die van gisteren (die hem niet zocht).
  Daarna weglaten, want anders staat dezelfde wedstrijd in twee runrapporten.
- **`kickoff_nl`** rekent met `zoneinfo` en dus met echte zomer-/wintertijd. De rest van de repo
  gebruikt nog een hardgecodeerde `+02:00`; dat is een eigen openstaand punt vanaf de laatste zondag
  van oktober.

### Stage 2 — Competitiepoort
Competities uit je runlijst **zonder** wedstrijden vandaag: overslaan, één regel in de
dekkingstabel, geen verdere aandacht. Rapporteer ze niet als "gat" — buiten het seizoen is geen
storing.

### Stage 3 — Bronprobe + datadekkingspoort

Begin met de sleutelcontrole — dit is de eerste opdracht van elke run na het afwikkelen:

```bash
python3 scripts/api_check.py
```

Neem de uitvoer letterlijk over in het runrapport onder "Bronstatus deze run". Wat je eruit haalt:

- **Beide sleutels ontbreken** → er is geen API-bron. Ga verder met de scrape-bronnen uit
  `coverage.json`; verwacht dat vrijwel alles `BUITEN DATADEKKING` wordt. Meld in het rapport dat
  de sleutels ontbreken, met verwijzing naar `README.md` → "Sleutels toevoegen".
- **`API_FOOTBALL_KEY` ontbreekt** → dat is **geen gat en geen actiepunt**. Zie
  "`API_FOOTBALL_KEY` komt er niet — besluit van de gebruiker" hieronder.
- **`API_FOOTBALL_KEY` werkt** → er is een onafhankelijke kansbron. Deze competities kunnen nu de
  datadekkingspoort passeren. Trek per competitie na of er daadwerkelijk xG in de respons zit:
  zo ja `FULL`, zo nee `LIGHT` op basis van teamstatistieken, doelgemiddelden en home/away-splits.
- **Een sleutel wordt afgewezen** → meld de exacte foutmelding in het rapport en stuur een
  notificatie (§7, "nieuwe blokkade"). Een stilzwijgend afgewezen sleutel is het soort storing dat
  maanden onopgemerkt blijft.
- **Quota bijna op** → verlaag het aantal opvragingen deze run en meld het. Bij The Odds API kost
  een verzoek `markten × regio's`; houd het op één regio en maximaal twee markten.

#### `API_FOOTBALL_KEY` komt er niet — besluit van de gebruiker (27 september 2026)

**De gebruiker wil hier geen geld aan uitgeven. Dat is besloten en het is geen openstaand punt meer.**

De aanleiding: op 27 september is de ontbrekende sleutel voor het eerst niet als constatering maar
als vráág aan de gebruiker voorgelegd, met twee uitwegen (§6c, "Elk actiepunt zegt wat de gebruiker
moet doen"). Zijn antwoord was "Dat wil ik niet." Dat is een keuze over geld en die hoort bij hem en
niet bij de data — dezelfde redenering als bij `selection_score` (§1a) en bij het vervallen van
poort 8 (§1e).

**Wat dat betekent voor elke run vanaf nu:**

1. **Meld het niet als gat, niet als actiepunt en niet in de notificatie.** De regel hierboven ("een
   stilzwijgend afgewezen sleutel is het soort storing dat maanden onopgemerkt blijft") gaat over een
   **afgewezen** sleutel. Een sleutel die er met opzet niet is, is iets anders: daar is niets aan
   stuk. Zet hem dus niet meer in `todo` van het dagrapport en niet in "Wat ik nog moet doen".
2. **Blijf hem wel feitelijk noemen onder "Bronstatus deze run".** Eén regel: de sleutel ontbreekt,
   dat is een besluit van 27 sep 2026, en de kanskant komt van Fotmob en Understat. Dat is
   boekhouding en geen vraag — en het is de enige manier waarop een latere run ziet dat de stilte
   een keuze was en geen vergeetachtigheid.
3. **De uitzondering, en dit is waarom punt 1 geen risico is.** De sleutel wordt een echt probleem
   zodra de gratis kansbronnen wegvallen. Meld het dus **wel**, vooraan in de notificatie, zodra
   **Fotmob** niet meer levert: dat is voor vrijwel elke competitie de enige xG-bron, en Understat
   dekt er maar vijf (§4). Valt Fotmob om, dan is er geen onafhankelijke kansinput meer, wordt élke
   wedstrijd `data_tier = NONE` (§2) en levert elke run gegarandeerd nul bets — en dan is "de
   betaalde bron alsnog nemen" een reële vraag in plaats van een aanbod zonder aanleiding.
   Schrijf er dan bij dat het besluit van 27 september onder ándere omstandigheden is genomen.
4. **Draai `api_check.py` onveranderd.** Het script blijft melden dat de statistiekenbron niet
   beschikbaar is; dat is waar. Het dringt sinds deze datum niet meer aan op het zetten van de
   sleutel, want dat is tegen een besloten keuze in aandringen.

**Wat het niet verandert:** `api_football` blijft in de `prob_sources`-lijsten van `coverage.json`
staan, precies zoals hij daar sinds 10 augustus staat met status `plan_limited`. Hem eruit schrappen
zou de lijsten moeten herschrijven voor iets wat vanzelf weer meedoet als er ooit tóch een plan komt,
en de datadekkingspoort slaat hem nu al over.

Werk daarna `data/source-health.json` bij met wat je gemeten hebt: de statusregels van
`api_check.py` én de scrape-bronnen die je deze run hebt geprobeerd (inclusief HTTP-status bij
falen). Zet de sleutelbronnen op `ok` of op de foutmelding, niet meer op `untested`.

Bepaal dan per resterende competitie of er een werkende, onafhankelijke kansbron is. Competities
zonder dekking gaan naar **"buiten datadekking"** en worden niet geanalyseerd.

**Niet doen:** de Cloudflare-challenge op fbref, Forebet, FootyStats of PredictZ omzeilen. Die
sites sluiten bots bewust af (zie `README.md` → "Waarom de bronnen dicht zitten"). Blijft hun
status `cloudflare_challenge`, dan is dat de uitkomst — probeer geen headless browser, geen
challenge-solver en geen proxy om er langs te komen.

Deze stap maakt de routine zelfherstellend: zodra een bron terugkomt of er een API-key
beschikbaar is, stroomt het werk automatisch weer door — zonder de prompt te wijzigen.

### Stage 4 — Rangschikken en afkappen

Rangschik de overgebleven wedstrijden en neem de top `MAX_DEEP_ANALYSES` mee naar de diepe analyse
(30 op ma–do, 35 op vr–zo). Noteer expliciet hoeveel wedstrijden hierdoor zijn afgekapt —
**stille truncatie is verboden**; een afgekapte lijst leest anders als volledige dekking.

```python
from scripts.ranking import max_deep_analyses, data_richness, sort_key
from scripts import squad
```

De sortering heeft vier sleutels, in deze volgorde:

1. **datakwaliteit** — `FULL` boven `LIGHT` boven `NONE`. Onveranderd, dit blijft de primaire regel.
2. **datarijkdom** — `ranking.data_richness(...)`, zie hieronder.
3. **aantal beschikbare markten** — bij gelijke informatie krijgt het duel waar vier markten om de
   publicatie kunnen strijden de plek, boven een duel waar er maar één ligt. Dit is een eigenschap
   van de *prijs* en niet van de kansinput, en staat daarom achteraan.
4. **aftrap**, zodat de volgorde reproduceerbaar is.

#### De datarijkdom-score (ingevoerd 29 aug 2026, op aanwijzing van de gebruiker)

Tot deze datum was de tie-break binnen `FULL` het aantal speeldagen dat de **competitie** dit
seizoen al gespeeld had. Dat criterium is op 29 aug afgeschaft omdat het bijna niets meet: de
teamsterktes komen bij álle competities uit het volledige vorige seizoen, en het aantal speeldagen
van dit seizoen gaat alleen de gepoolde vroeg-seizoenscorrectie in — die is competitie-overstijgend.
Het gevolg die dag was dat de **hele Bundesliga** (vier duels met volledige dekking) uit de run
viel omdat die competitie pas één speeldag had gespeeld. De gebruiker noemde die regel nutteloos,
en dat is hij ook: hij gooide vier analyses weg op een getal dat aan die vier analyses niets
verandert.

De vervangende vraag is: **hoe goed beschrijft wat ik weet, deze twee ploegen vandaag?** Dat is te
meten, en het kost geen credits — alles komt gratis van Fotmob:

| Onderdeel | Punten | Bron |
|---|---|---|
| **selectiecontinuïteit** | 0–3 | `squad.turnover(team_id, squad_value)` — transfers sinds 1 juni, gewogen op marktwaarde. Een ploeg die de helft van zijn selectiewaarde heeft omgezet, wordt door de cijfers van vorig seizoen slechter beschreven dan een ploeg die intact bleef. |
| **opstelling** | 0–2 | `lineupType`: bevestigd (2) boven voorspeld (1) boven niets (0). |
| **blessures/schorsingen** | 0–2 | het opstellingsblok bestaat voor beide ploegen, dus poort 7 kan werkelijk werken. Een lege uitvallerslijst telt als informatie, niet als gat. |
| **vorm en rust** | 0–2 | `matchFacts.teamForm`: een reeks van ≥ 3 duels én bekende rustdagen, per ploeg. |
| **lopend seizoen** | 0–1 | de duels die **déze twee ploegen** dit seizoen al speelden — een teammaat, geen competitiemaat. |

**Ontbrekende metingen krijgen het middenpunt, nooit nul.** Een meting die er niet is, is geen
bewijs van een probleem — dezelfde regel als bij poort 7 (§1c). Een wedstrijd waarvan de context
niet op te halen was, zakt daardoor niet stilletjes naar de achterkant van de lijst.

**De sortering scheidt niet — gemeten 5 sep 2026.** Over alle rundagen tot dan, met de
doorgerekende duels op deze score gerangschikt, is de betkans **vlak**: 29.1% op plek 1–10, 31.4%
op 11–20, 31.4% op 21–30 en 30.0% op 31–35. Het duel dat als 33e binnenkomt levert dus net zo vaak
een bet op als het duel dat als 3e binnenkomt. Twee gevolgen, en het tweede is het belangrijkste:

1. **Afkappen kost naar rato.** Er gaat geen slechtere groep weg maar een willekeurige. Daarom is
   `MAX_DEEP_ANALYSES` op 5 sep verhoogd naar 40/55 — zie §0.
2. **Deze score doet nog niet wat hij belooft.** Hij is ingevoerd om te bepalen wíe er afvalt, en
   hij blijkt daar niets over te zeggen. Dat is geen reden om hem weg te gooien — er moet iets
   afvallen als de cap knelt, en rangschikken op gemeten informatie blijft beter te verantwoorden
   dan op aftraptijd alleen. Maar wie hem ooit verfijnt: begin met de vraag of hij überhaupt iets
   voorspelt, niet met de gewichten.

**De gewichten zijn niet gefit, en dat staat er met opzet bij.** Er is geen enkele meting die zegt
hoeveel een bevestigde opstelling waard is ten opzichte van een lage transferomzet. Wat de score
wél doet, is de rangschikking baseren op gemeten aanwezigheid van *actuele* informatie in plaats
van op een proxy die met de wedstrijd niets te maken heeft. Leg de score en de deelscores per duel
vast in `data/run-state/` onder `datarijkdom`, en noem in het runrapport de score van de laagste
wedstrijd die het nog haalde en van de hoogste die afviel — zonder die twee getallen is niet na te
gaan of de afkapping ergens op sloeg.

**Haal de context dus vóór de afkapping op, niet erna.** Dat is een Fotmob-verzoek per kandidaat
en kost geen credits. Doe je het pas na de afkapping, dan rangschik je opnieuw op iets dat je niet
gemeten hebt.

**Gebruik `scripts/fotmob.py`, `scripts/betexplorer.py`, `scripts/oddsapi.py`, `scripts/xgscore.py`,
`scripts/context.py`, `scripts/squad.py`, `scripts/ranking.py` en `scripts/model.py` voor
Stage 3-5** in plaats van de ophaal- en rekenlogica opnieuw te schrijven.
Dat is precies wat de vorige aanpak duur maakte: niet het aantal wedstrijden, maar het aantal
**nieuwe, nog niet opgehaalde competities** — voor elke competitie moet één keer een team-xG-
dossier worden opgebouwd (`fotmob.fetch_league_stats`, met caching per dag), maar zodra dat er
is, kost een extra wedstrijd binnen diezelfde competitie bijna niets: alleen nog
`model.analyze_match` en `model.robustness_check` aanroepen. Reken dus niet met wedstrijden als
eenheid van "hoeveel kan ik aan vandaag", maar met **hoeveel competities voor het eerst worden
opgehaald**. Een dag met 30 wedstrijden in 3 al-bekende competities is goedkoop; een dag met
10 wedstrijden in 10 nieuwe competities is duur — ook al is het aantal wedstrijden lager. Val bij
twijfel terug op de volgorde uit deze paragraaf (FULL boven LIGHT), en meld in het runrapport
welke competities deze run voor het eerst zijn opgehaald (en dus in `data/cache/fotmob/` zijn
gecached voor de volgende run).

### Stage 5 — De volgorde van de analyse (vastgesteld 20 sep 2026, op verzoek van de gebruiker)

**Vier stappen, in deze volgorde, en de prijs komt pas als derde.** De gebruiker:

> *"Eerst kijken naar de context, daarna naar wat de voorspellingen op het internet zeggen, daarna
> wat de marktodds zeggen en daarna de vergelijking en edge en bets."*

De reden dat dit een regel is en geen smaak: zolang de analyse bij de koers begint, is elke
redenering erna een verantwoording achteraf. Begin je bij de wedstrijd, dan is de koers iets om je
mening aan te toetsen in plaats van iets om een mening bij te zoeken.

1. **De wedstrijd.** Wie spelen er, wat voor duel is het, wat is de onderlinge historie, wat is er
   over deze ploegen geschreven, wat is er in hun laatste duels werkelijk gebeurd, en wat is de
   stand van het heden: blessures, schorsingen, vorm, rustdagen. `scripts/dossier.py` levert dit
   per wedstrijd uit de Opta-respons die de routine toch al ophaalt (§4, "Het wedstrijddossier").
2. **Wat anderen voorspellen.** Geschreven tips en modelkansen van derden. Wat hiervan bereikbaar
   is, staat hieronder — het is minder dan je zou hopen.
3. **De marktodds.** Beste prijs per selectie over alle aanbieders, beurskoersen na commissie.
4. **De vergelijking, de edge en de bet.** Pas hier komen `my_prob`, `edge_pp` en §5b in beeld.

#### Wat er van stap 2 werkelijk bereikbaar is (gemeten 20 sep 2026)

| Bron | Status |
|---|---|
| Pinnacle, artikelroute | **404** — `/betting-articles/soccer/` bestaat niet meer |
| Matchbook, blog | **530** — de server ligt eruit |
| Betfair, betting-blog | **403** achter Cloudflare |
| Forebet | **403** achter Cloudflare (onveranderd sinds 8 aug) |
| voetbalwedden.net | **200**, maar de voorspellingenpagina bevatte geen van de 57 wedstrijden van die dag |
| xgscore | 301, `fetch_today()` gaf 0 regels |

**Geschreven voorspellingen zijn dus grotendeels niet te halen, en dat moet eerlijk in het rapport
staan in plaats van stilzwijgend te worden overgeslagen.** Wat er wél is en wat stap 2 in de
praktijk invult:

- **De prijs van Pinnacle apart.** Pinnacle is de scherpste bookmaker van de markt — op 19 sep een
  marge van 3,4 tot 4,9% tegenover 6 tot 10% bij de rest — en zijn de-vigde 1X2 is het beste
  publieke expertoordeel dat beschikbaar is. Zet die naast je eigen kans, **los van** de beste
  prijs uit stap 3: de een is om je aan te toetsen, de ander is waar je op speelt.
- **De waarnemingen van Fotmob** (`insights`): feitelijke notities uit de wedstrijddata, geen
  voorspelling.

**En de grens van §2 blijft hard.** Alles uit stap 2 en 3 is marktafgeleid en mag nooit in
`my_prob` of in `prob_sources` terechtkomen. Het hoort in de lezing en in de vergelijking, niet in
de kansschatting. Anders meet `edge_pp` alleen nog je afstand tot een getal dat zelf uit de markt
komt.

#### Wat er in het dagrapport hoort (§6c)

Vaste kopjes, in deze volgorde: **Bets vandaag** (de top `MAX_SHORTLIST`, elk met een
VOORBESCHOUWING — zie §6c, "Elke gepubliceerde bet krijgt een VOORBESCHOUWING") · per wedstrijd de
vier stappen hierboven · **Wat in beeld was maar het niet haalde** · **Dekkingsrapportage** · **De
eerlijke stand** (`ledger.py stats`) · **Bevinding** · **Wat ik nog moet doen** · **De termen** ·
en onderaan de disclaimer van §5, letterlijk.

### Stage 5 — Analyse en output
Analyseer de geselecteerde wedstrijden volgens §4 en §5.

**Zet eerst het doelpuntenniveau goed.** Haal per competitie de teamstatistieken van zowel het
vorige als het lopende seizoen op, en corrigeer de competitiebasis voordat je één wedstrijd
doorrekent:

```python
from scripts.model import uplift_observations, early_season_uplift, league_level
seizoenen = {comp: (vorig, huidig) for elke competitie}      # antwoorden van fetch_league_stats
obs, overgeslagen = uplift_observations(seizoenen)           # laat de rijpe seizoenen weg
factor, pooled, total_md = early_season_uplift(obs)
keuze = league_level(vorig, huidig, uplift_factor=factor)    # per competitie
league = keuze.league
```

Waarom de correctie moet: met teamsterktes uit vorig seizoen komt het niveau óók uit vorig seizoen,
en begin seizoen wordt er meer gescoord dan over een heel jaar gemiddeld. Op 9 aug 2026 lag het
model daardoor over 17 wedstrijden gemiddeld 3.0 pp onder de markt op P(Over 2.5) — tien van de
zeventien keer dezelfde kant op — waardoor zeven Under-kandidaten dezelfde scheefstand zeven keer
telden. Na de correctie: +0.9 pp, gemiddelde absolute fout van 4.5 naar 3.9 pp. De correctie dooft
vanzelf uit naarmate het seizoen vordert.

**`league_level` kiest de route, en dat is nieuw op 24 sep 2026.** Reken het niveau niet meer zelf
uit en roep `scale_level` niet meer rechtstreeks aan: deze functie doet het voor alle drie de runs
op één plek, en ze geeft terug wélke route ze nam. Leg dat blok per competitie vast in
`data/run-state/` onder `niveau` (`keuze.as_dict()`) en noem in het runrapport de route en de
overgeslagen competities uit `uplift_observations` — een stil weggelaten waarneming is hetzelfde
probleem als een stille truncatie in Stage 4.

| route | wanneer | niveau |
|---|---|---|
| `vorig+uplift` | lopend seizoen jonger dan `SEASON_MATURE_SHARE` (= de helft) van zijn speeldagen | vorig seizoen × `factor` |
| `lopend` | lopend seizoen op of boven de helft | het lopende seizoen zelf, ongeschaald |

Drie dingen die die tweede route oplost en die je moet kennen voordat je eraan sleutelt:

1. **Bij een halverwege lopend seizoen meet `lopend / vorig` iets anders dan waar de correctie voor
   is.** Dan is het geen tijdseffect binnen een seizoen maar een echt niveauverschil tussen twee
   seizoenen, en naar 1.0 terugtrekken gooit dat verschil gedeeltelijk weg. Voor MLS op 24 sep 2026:
   gemeten verhouding 1.0301 tegen een uplift-factor van 1.0232 — 0,7% te laag, en dat gat groeit met
   de rest van het seizoen mee. Dit is openstaand punt 3 van `runs/2026-09-20-run-b.md`.
2. **Het poolen loopt andersom voor de anderen.** De pool is competitie-overstijgend, dus een rijp
   seizoen drukt zijn eigen niveauverschil in de factor van álle andere. Op 20 sep 2026 tilden
   Eliteserien (21 speeldagen) en Allsvenskan (22) de gepoolde factor over zeven competities naar
   1.0600. Narekening van 24 sep: zonder die twee wordt het 1.0565 — **−0,33% voor de vijf vroege
   competities**, dus dat deel was kleiner dan het rapport van die dag suggereerde. Het effect op de
   twee kalenderjaarcompetities zelf is wél groot: Eliteserien +2,94% en Allsvenskan −2,19% ten
   opzichte van wat de oude route gaf, en drie van de vijf bets van die dag stonden in die twee.
3. **De noemer was stil fout, in élke wedstrijd van élke run.** `avg_xg_per_match` is niet het niveau
   maar de noemer waartegen `team_strength` normaliseert, en de teamsterktes komen sinds 3 sep uit
   `blend_seasons` — dus uit een **weging** van beide seizoenen. De noemer hoort diezelfde weging te
   krijgen en kreeg die niet: elk runscript gaf het `avg_xg` van één seizoen mee. Een noemer die 0,7%
   te hoog staat gaat in aanval én verdediging mee, dus in `lambda` kwadratisch: ongeveer 1,4% te
   weinig doelpunten. `league_level` zet de blend erin.

Twee valkuilen die de functie nu zelf afdekt en die je dus niet meer per run hoeft over te typen: de
**seizoenslengte** wordt gemeten aan het vorige seizoen (MLS heeft dertig ploegen en 34 speeldagen, dus
`2 × (n − 1)` is daar fout), en bij een competitie **zonder xG** is het doelpuntgemiddelde de noemer.

#### De niveaucorrectie van §6g staat in de lambdaketen — geef `today` mee (2 nov 2026)

```python
p_xg = analyze_match(hs, as_, lg, today=DAY)                 # §6g — model.LEVEL_SCALE
rob  = robustness_check(hs, as_, lg, select, odds, today=DAY)
```

`model.LEVEL_SCALE` = 1.032 schroeft de twee lambdas van de **xG-methode** symmetrisch op en bindt
vanaf **3 november 2026**. Drie dingen die je hier moet doen en laten:

- **Geef `today` mee met de rundag, bij élke aanroep.** Zonder dat argument kijkt `level_scale`
  naar de systeemklok, en dan krijgt een herberekening van een oudere dag stil de correctie van
  vandaag in plaats van die van de dag zelf. Exact dezelfde val als bij `sides.check` (§1e), en
  hier extra vervelend: `margins.py` en `gridfit.py` rekenen op opgeslagen lambdas, dus een
  verkeerd gerekende herberekening vervuilt juist de meting waarmee deze correctie beoordeeld
  moet worden.
- **Raak de splitsmethode niet aan.** `analyze_match_from_splits` kent geen `scale` en hoort die
  niet te krijgen; zie §6g, "Het besluit van 2 november 2026", punt 1.
- **Run C geeft `scale=1.0` mee.** De correctie is uitsluitend op clubduels gemeten.

**Verwar hem niet met de correctie hieronder.** `early_season_uplift` / `scale_level` rekent een
competitieniveau van vórig seizoen om naar dit seizoen en **dooft uit** naarmate het seizoen
vordert; `LEVEL_SCALE` is een residu dat op uitkomsten is gemeten, geldt voor alle competities en
dooft niet uit. Ze staan naast elkaar en mogen nooit tot één factor worden samengevoegd.

**Regel de correctie nooit af op de markt.** Ze komt volledig uit xG-waarnemingen; zou je
`prior_matchdays` of `SEASON_MATURE_SHARE` bijstellen tot de afwijking tegenover de bookmakers nul is,
dan is `my_prob` alsnog van de odds afgeleid en meet de edge niets meer (§2). Meten tegen de markt om
te zien of de correctie werkt mag wel — dat is controleren, niet fitten. Meld de gemeten afwijking
vóór en na in het runrapport, zodat een volgende run ziet of de correctie nog klopt. `SEASON_MATURE_SHARE`
is **niet gefit**; omdat `league_level` de route per competitie vastlegt, is over een paar weken met
het kalibratielogboek na te gaan of de `lopend`-route beter gekalibreerd is dan de uplift-route, en
dát is waarop hij herzien hoort te worden.

### Stage 6 — Vastleggen
Volg §6. Zonder commit is de run niet gebeurd.

---

## 4. Datahiërarchie en labels

**Twee onafhankelijke xG-bronnen sinds 31 aug 2026.** Naast Fotmob levert
`scripts/understat.py` team-xG voor vijf competities (PL, La Liga, Bundesliga, Serie A, Ligue 1),
gratis en zonder sleutel. Dat is er niet om `my_prob` te veranderen — dat blijft het gemiddelde van
de twee methodes uit §1 — maar om drie dingen:

- **Redundantie.** Tot 31 aug kwam élke kansinput van Fotmob. Viel die om, dan faalde §2 voor elke
  wedstrijd en leverde elke run nul bets. Nu niet meer, voor de competities waar het meeste omgaat.
- **Een echt onafhankelijke tweede bron in `prob_sources`.** Fotmob-xG en Fotmob-splits zijn twee
  doorsnedes van dezelfde meting; Understat is een ander xG-model.
- **Rollende xG over de laatste 5–8 duels** (`understat.rolling_xg`). Dat staat hieronder al vanaf
  het begin als categorie-1-input, maar er was geen bron voor — Fotmob geeft alleen seizoenstotalen.

Let op één gemeten verschil vóór je ze door elkaar gebruikt: **Understat ligt structureel ~0.13 xG
per ploeg per duel hoger dan Fotmob** (gemeten 31 aug 2026 over alle vijf competities: 1.529 tegen
1.398 in de PL, 1.501 tegen 1.354 in La Liga, enzovoort), terwijl beide exact dezelfde doelpunten
geven. Dat is een niveauverschil tussen twee xG-modellen, geen meningsverschil over welke ploegen
goed zijn. Het valt weg zodra je normaliseert op het **eigen** competitiegemiddelde van die bron —
`understat.league_context()` geeft dat — maar meng nooit een Understat-teamsterkte met een
Fotmob-competitiegemiddelde, want dan telt dat verschil van 9% wél mee.

`p_xg_understat` gaat sinds 31 aug mee in het kalibratieblok (§6e), zodat over enkele weken met
cijfers te zeggen is of het ene xG-model beter voorspelt dan het andere. Pas dán is het een vraag
of `my_prob` erop moet worden aangepast; vandaag is het een meting, geen wijziging.

1. **Hard data** (indien beschikbaar): team xG/xGA (seizoen); rolling xG-trend (laatste 5–8);
   match-level predicted xG (home/away); shots, SOT, big chances; fitheid, blessures/schorsingen
   key-players.
2. **Bij ontbrekende xG**: gepubliceerde modelkansen (Forebet, FootyStats, xGscore, Prognosist
   e.d.); goal averages, BTTS%, over/under-lijnen; home/away-splits; recente vorm (5–6).

**Consistentie-check:** benoem waar data onzeker of conflicterend is.

| Label | Voorwaarde |
|---|---|
| `FULL` | ≥ 2 onafhankelijke inputs, waarvan ≥ 1 uit categorie 1 |
| `LIGHT` | ≥ 1 onafhankelijke input, maar niet genoeg voor FULL |
| `NONE` | geen onafhankelijke input → geen bet |

**Vroeg seizoen (speeldag 1–5):** "rolling xG laatste 5–8" bestaat dan niet. Eis het niet en
verzin het niet. Gebruik xG van vorig seizoen en markeer expliciet transfers en
selectiewisselingen als onzekerheid. Bij promovendi/nieuwkomers zonder vergelijkbare historie:
`LIGHT` of `NONE`.

### Het lopende seizoen weegt mee (toegevoegd 3 sep 2026, op verzoek van de gebruiker)

Tot deze datum kwamen de teamsterktes **uitsluitend** uit het vorige seizoen. De routine wist in mei
dus precies evenveel over een club als in augustus: het lopende seizoen kwam alleen binnen als
competitiebreed doelpuntenniveau (`early_season_uplift`), en dat is een correctie die juist
*uitdooft*. Er zat geen enkel mechanisme in dat met de tijd bijleerde over ploegen.

Bouw de teamsterkte daarom altijd zo op:

```python
from scripts.model import blend_seasons, blend_weight
prior = TeamStats(xg=r["xg"], xga=r["xga"], matches_played=r["mp"])       # vorig seizoen
cur   = TeamStats(xg=cr["xg"], xga=cr["xga"], matches_played=cr["mp"])    # lopend seizoen
stats = blend_seasons(prior, cur)        # gewicht_nu = n / (n + 8)
```

Op speeldag 1 verandert dit niets (gewicht 0), na 4 duels weegt het lopende seizoen voor eenderde
mee, na 8 duels even zwaar als het hele vorige seizoen. **Hierdoor wordt de analyse vanzelf beter
naarmate het seizoen vordert**, zonder dat er iets aan de knoppen hoeft.

**`k` stond van 3 t/m 5 sep 2026 op 16 en is toen op verzoek van de gebruiker op 8 gezet.** Dat is
een stap wég van het gemeten optimum en dat hoort er eerlijk bij te staan. Exact nagemeten op
dezelfde backtest (1263 duels, 2025/26):

| | alleen vorig seizoen | k=16 (optimum) | **k=8 (nu)** | alleen dit seizoen |
|---|---|---|---|---|
| Brier | 0.61761 | **0.61269** | 0.61331 | 0.62396 |

k=8 houdt daarmee **87%** van de winst die blenden überhaupt oplevert. De prijs is reëel maar
klein, en er staat iets tegenover dat deze backtest niet kán meten: hij draait op één testseizoen
in vijf grote competities met stabiele selecties. Bij een ploeg die in de zomer half is omgebouwd —
en daar zitten de promovendi en de kleinere competities vol mee — is "reageer sneller op wat je dit
seizoen ziet" een argument dat niet in deze cijfers zit. Wie k terugzet naar 16 heeft de meting aan
zijn kant; wie hem op 8 laat kiest voor sneller bijleren tegen 13% van de blendwinst. Beide zijn
verdedigbaar, geen van beide is gratis.

De volledige tabel en de uit-steekproefcontrole staan in de docstring van `blend_seasons`.

Drie dingen die je moet weten voordat je hieraan sleutelt:

1. **Blenden, niet omschakelen.** Alleen het lopende seizoen gebruiken is *slechter* dan alleen het
   vorige. De winst zit in het wegen.
2. **De winst groeit mee met het seizoen** — bij 25+ gespeelde speeldagen is hij vier keer zo groot
   als vroeg in het seizoen (+0.0116 in-steekproef, +0.0112 uit-steekproef). Dat is het hele punt.
3. **Het is een bescheiden effect.** De blend is beter in 51% van de wedstrijden, niet in 60%
   (in-steekproef t=+2.11, uit-steekproef t=+1.71). Verwacht er geen ommekeer van.

Dit is géén regressie naar het competitiegemiddelde — dat is geprobeerd en werkte averechts (§1d).
Twee steekproeven van dezelfde ploeg tegen elkaar wegen trekt een ploeg niet naar het midden maar
naar zijn eigen recentere cijfers.

**De splitsmethode blijft op vorig seizoen.** Die heeft thuis/uit-doelpunten nodig en die zijn voor
het lopende seizoen pas laat betrouwbaar; met vier thuisduels is een thuis/uit-splitsing ruis.

#### Rollende xG is gemeten en afgewezen (5 sep 2026)

§4 noemt "rolling xG-trend (laatste 5–8)" vanaf het begin als categorie-1-invoer, en
`understat.rolling_xg` bestaat — maar `blend_seasons` gebruikt het **vlakke** gemiddelde over alles
wat er dit seizoen gespeeld is. Op verzoek van de gebruiker is nagegaan of een recenter gewogen
schatting beter is. Zelfde backtest als hierboven, over twee seizoenen (het tweede is
uit-steekproef), gepaard per wedstrijd. Positief = beter dan wat de routine nu doet:

| methode | 2025/26 (n=1263) | t | 2024/25 (n=1297) | t |
|---|---|---|---|---|
| laatste 5 duels | −0.01100 | **−2.94** | −0.00735 | −1.75 |
| laatste 8 duels | −0.00813 | **−2.98** | −0.00322 | −0.99 |
| laatste 12 duels | +0.00007 | +0.04 | −0.00178 | −0.79 |
| exponentieel h=4 | −0.00321 | −1.48 | −0.00047 | −0.19 |
| exponentieel h=8 | −0.00046 | −0.37 | +0.00099 | +0.72 |
| exponentieel h=12 | +0.00004 | +0.05 | +0.00100 | +1.06 |

**Een kort venster is niet neutraal maar aantoonbaar schadelijk** — de laatste 5 en de laatste 8
zijn in het eerste seizoen significant slechter (t rond −3), en de schade zit vooral laat in het
seizoen (in de bak van 25+ speeldagen −0.029 respectievelijk −0.026). Dat is precies te begrijpen:
een venster gooit data weg, en wat het aan recentheid wint weegt niet op tegen wat het aan
waarnemingen verliest. Dezelfde les als bij `blend_seasons` ("blenden, niet omschakelen") en bij
§1d ("regresseer de splits niet"): meer waarnemingen verslaan hier elke keer weer de slimmere
bewerking.

De enige variant die in beide seizoenen niet schaadt is een zeer milde exponentiële weging
(h=12), en die staat op t = +0.05 en +1.06 — een orde van grootte kleiner dan de winst van het
seizoensblenden zelf (+0.0049) en ver onder de lat die voor `k` is gehanteerd (t = +2.11 / +1.71).
**Daarom niet ingevoerd.** Wie hier ooit opnieuw naar kijkt: h=12 is de enige kandidaat die het
proberen waard is, en dan met meer seizoenen, niet met een fijnere afstelling van h.

**`shrink` hoeft niet af te lopen** — ook gemeten: in deze backtest verslaat `shrink=0.8`
`shrink=1.0` bij elke waarde van k. Let op wat dat wél en niet zegt: het is een meting over álle
duels in vijf grote competities in één seizoen, op gemiddelde Brier. Op de wedstrijden die de
routine zélf doorrekent wijst het de andere kant op, en dáárom staat `shrink` sinds 19 sep 2026 op
1.00 — zie §6e, "De `shrink`-vraag". Wat hier blijft staan is de conclusie over het *aflopen*: er
hoeft geen mechanisme te komen dat hem met het seizoen laat bewegen.

Leg per doorgerekend duel in `data/run-state/` onder `seizoensweging` vast hoeveel duels er dit
seizoen meetellen, met welk gewicht, en de xG per duel vorig/dit/gewogen. Zonder dat is niet na te
gaan of de weging deed wat ze hoort te doen.

### Het wedstrijddossier — wat er per duel te weten valt (toegevoegd 20 sep 2026)

```bash
python3 scripts/dossier.py show --match-id 5795455
python3 scripts/dossier.py show --match-id 5795455 --history 5   # spelersdata van oude duels
```

De gebruiker vroeg of er Opta-cijfers, oude wedstrijdverslagen en de lezing van andere sites bij
konden. Het onderzoek gaf één groot antwoord en drie kleine.

**Groot: de Opta-data zat er al in, en werd weggegooid.** `context.py` haalde per wedstrijd de
volledige Fotmob-respons op (50 KB), nam daaruit alleen de uitvallers en de vorm, en liet de rest
liggen. Die respons draagt `"source": "Opta"` en geeft per speler een `optaId`. Vóór de aftrap zit
erin: **h2h** (balans plus de laatste ontmoetingen met uitslag), **insights** (Fotmob's eigen
voorbeschouwing in gewone taal — *"Have scored 11 goals in their last 5 matches"*, *"Evanilson is
ranked 3 in big chances created"*), **vorm en rust**, **uitvallers met marktwaarde**, de
**voorspelde basiself**, de **stand**, **topspelers** en het **weer**. Ná afloop komen daar
`stats` per helft, `playerStats` (40 spelers met `optaId`), `shotmap` met x/y/minuut per schot,
`momentum` en `attackingZones` bij — het materiaal waarmee een spelersvergelijking te bouwen is.

**Wees ruimhartig in wat je ophaalt.** Een matchDetails-verzoek duurt mediaan **0,15 seconde**
(gemeten 20 sep 2026). 57 wedstrijden is negen seconden; tien historische duels per wedstrijd
erbij is 627 verzoeken en blijft onder de twee minuten, op een run van 14,6 minuten met ruim twee
uur tot de deadline. **De 20.000 credits gaan hier niet over** — dat is het budget van The Odds API
en dat staat op 54 van 793 verbruikt. Fotmob kost geen credits. Schrijf dus nooit dat iets
"nul extra verzoeken kost" alsof dat een argument is; de enige grens die telt is de tijdsgrens van
§0, en die is voorlopig niet in zicht.

**Klein 1 — Betfair en Matchbook zitten al in de prijzen.** Ze staan bij de 25 aanbieders die The
Odds API teruggeeft (op 19 sep 2026: Betfair bij 115 events, Matchbook bij 81), en hun koers wordt
al meegenomen in de beste prijs, inclusief `net_price` voor de commissie. `betfair.com` zelf geeft
403 achter Cloudflare; dat hoeft ook niet.

**Klein 2 — bereikbaar maar marktafgeleid.** `voetbalwedden.net` (HTTP 200, server-side inhoud),
`soccerway.com` (200) en `bbc.com/sport/football` (200, met wedstrijdverslagen) zijn te lezen.
`whoscored.com` is 403 achter Cloudflare en blijft dicht (§3: niet omheen werken).

**Klein 3 — Opta heeft geen publieke API, maar Opta-cijfers zijn wél gewoon publiek.** Hier stond
eerst "een publieke Opta-bron bestaat niet", en dat was fout: het haalde *Opta verkoopt geen open
API* door elkaar met *Opta-data is niet te krijgen*. `optasports.com` resolvet inderdaad niet en
`statsperform.com` is een bedrijfspagina — maar de statistiek van elke gespeelde wedstrijd staat
gewoon bij de licentienemers, en Fotmob is er daar één van. Per afgelopen duel levert één verzoek:

- **Teamstatistiek, ruim vijftig velden in acht blokken:** balbezit, xG (apart voor open spel,
  standaardsituaties en zonder strafschoppen), **xGOT**, schoten binnen/buiten de zestien,
  geblokte schoten, grote kansen en gemiste grote kansen, passes per veldhelft, lange ballen,
  voorzetten, tackles, onderscheppingen, blocks, clearances, keepersreddingen, grond- en
  luchtduels, geslaagde dribbels, **afgelegde afstand, sprintafstand en aantal sprints**, kaarten
  en overtredingen.
- **Per speler (40 per duel):** rating, minuten, `optaId`, positie, en per positie de relevante
  cijfers — voor een keeper reddingen, `xGOT faced` en `goals prevented`; plus topsnelheid,
  afgelegde afstand en sprints.
- **Per schot:** schutter, minuut, **x/y-coördinaat**, xG, wel of niet op doel, geblokt,
  `situation` (RegularPlay, SetPiece, …) en `shotType` (welk been of het hoofd).

Dat is het materiaal voor een spelersvergelijking — welke vleugel werd bespeeld, wie won zijn
duels, waar kwamen de schoten vandaan. Op 20 sep 2026 is eerst geschreven dat zoiets met de
beschikbare bronnen niet te bouwen was; dat klopte niet en is diezelfde dag rechtgezet.

### Hoe vaak ging deze markt eerder op? (toegevoegd 17 okt 2026, op verzoek van de gebruiker)

```python
from scripts import marketform
blok = marketform.match_block(league_id, season_cur, season_prev, home, away)
```

**Aanleiding.** De gebruiker merkte op dat de onderbouwing van een Over/Under- of BTTS-bet nooit
noemt hóe vaak het eerder gebeurde:

> *"Wat mij opvalt is dat je nooit in de beschrijving van de bets meeneemt hoevaak een ploeg
> bijvoorbeeld o/u 2,5 of BTS heeft gehad (in de laatste 5 wedstrijden bijvoorbeeld, of over een
> heel seizoen) als je dat tipt. Je zet alleen wedstrijdvorm (WWVDW) volgens mij. Bekijk je dat
> soort statistieken niet? of bekijk je het wel maar geef je het niet aan. Indien niet, wil ik wel
> dat je dat soort waardevolle informatie meeneemt."*

**Het antwoord was "niet bekeken", niet "bekeken maar niet gemeld".** Er stond nergens in
`scripts/` een telling van dit soort frequenties; `context.py` las uit `teamForm` alleen de
`resultString` (de `WWDLW`-reeks) en gooide de uitslagen die er in datzelfde veld staan weg. Het
model rekent met team-xG en met thuis/uit-doelpuntensplits, dus met **gemiddelden**, en een
gemiddelde zegt niets over de verdeling.

**Waarom dit meer is dan een leesbaarheidswens.** De verdeling is precies de grootheid waarvan
§6g heeft gemeten dat het model haar fout heeft: te weinig massa op 4 en 5 doelpunten, waardoor
`P(Under)` bij élk duel ruim twee procentpunt te hoog staat. Een telling van wat er werkelijk
gebeurde is dus geen versiering naast de modelkans maar de waarneming waartegen de zwakste
aanname van het model te toetsen is — en bij een gepubliceerde Under is dat de eerste vraag die
een lezer hoort te kunnen stellen.

Per doorgerekende wedstrijd (dus niet bij `tier = NONE`, daar valt niets te tellen) legt de run
een `marktvorm`-blok in `data/run-state/`, met per ploeg vier reeksen:

| reeks | wat erin zit |
|---|---|
| `lopend_recent` | de laatste `marketform.RECENT` (= 5) competitieduels van dit seizoen |
| `lopend` | het hele lopende seizoen |
| `lopend_kant` | alleen de thuisduels (thuisploeg) of alleen de uitduels (uitploeg) |
| `vorig` | het hele vorige seizoen |

en per reeks het aantal duels boven elk van `marketform.LINES` (1.5, 2.5, 3.5), het aantal duels
waarin beide ploegen scoorden, doelpunten voor en tegen, clean sheets, keren niet gescoord en de
uitslagen zelf. `scripts/report.py` rendert die telling onder elke bet uit — automatisch, uit de
run-state en niet uit de prose, zodat ze er ook staat als de prose haar vergeet (dezelfde
constructie als het contextblok van §6c).

**Sinds 8 nov 2026 heeft ze geen eigen kopje meer.** Ze stond tot die datum onder
*"Hoe vaak dit eerder gebeurde"*; op besluit van de gebruiker zijn de vier gegevensblokken onder
een bet samengevoegd tot twee, en deze telling valt nu onder **"Wat er eerder gebeurde"**, samen
met de onderlinge duels. **De eis hierboven is daarmee niet versoepeld:** de telling wordt nog
steeds automatisch uit de run-state gerenderd en staat er ook als de prose haar vergeet. Alleen
het opschrift erboven is verdwenen. Zie §6c, "Geen tussenkopjes en minder AI-tells", en
`report.bet_data`.

**Vier dingen die hierbij vastliggen:**

1. **Het gaat NIET in `my_prob`.** Een frequentie met een gewicht in de kansschatting stoppen zou
   een getal verzinnen waarvoor geen meting bestaat, en dat is wat §2 en §4 verbieden — dezelfde
   reden dat poort 7 een rem is en geen bijstelling (§1c). De telling staat ernaast, in de lezing
   en in de onderbouwing. Wie haar ooit wél wil meewegen: meet eerst op **uitkomsten** of ze de
   Brier-score verbetert, zoals §1f voor de 80/20-weging heeft gedaan, en niet op een redenering.
2. **Noem haar ook als ze de bet tegenspreekt, en noem dat dan expliciet.** Dat is de hele reden
   dat de gebruiker erom vroeg. Op 17 oktober stond Union Berlin – Borussia Dortmund als Under 3,5
   op de lijst met een modelkans van 65,8%, terwijl Union Berlin dit seizoen in **vier van de vijf**
   duels boven 3,5 doelpunt uitkwam en gemiddeld op 4,40 stond. Zo'n tegenspraak hoort vóóraan in
   de `why`-tekst en niet in een voetnoot.
3. **Het kost geen extra verzoek en geen credit.** `fotmob.fetch_league_stats` haalt
   `api/data/leagues?id=..&season=..` al op voor de stand en laat `fixtures.allMatches` liggen —
   daar staan alle duels van het seizoen in met `status.scoreStr`. `marketform.season_results`
   haalt diezelfde URL met een eigen dagcache in `data/cache/marketform/`.
4. **Twee valkuilen zijn in de module afgedekt en moeten afgedekt blijven.** Een promovendus staat
   niet in de stand van vorig seizoen, dus `team_form` geeft daar `found = False` in plaats van een
   nul die als gemeten nul leest (zeventien van de 47 duels van 17 oktober hadden een omgerekende
   ploeg). En de namen worden gekoppeld met `teamnames.norm` en **niet** met `fotmob._fold`: die
   tweede laat de Poolse **ł** staan, waardoor "Śląsk Wrocław" en "Slask Wroclaw" naar twee
   sleutels vouwen — dezelfde stille faalvorm als de æ-ligatuur van 13 september, en hij zou op
   17 oktober een gepubliceerde bet hebben geraakt. `python3 scripts/marketform.py selftest` dekt
   beide gevallen af (14 controles, geen netwerk nodig).

**De `WWDLW`-reeks blijft erbij staan en betekent iets anders.** Die komt uit `teamForm` en bevat
óók beker- en Europese duels; `marketform` telt uitsluitend competitieduels, zodat de frequenties
op dezelfde populatie staan als het model, dat op het competitiegemiddelde is genormaliseerd.
Lopen de twee uiteen, dan is dat geen fout maar dit verschil — en de pagina zegt dat zelf onder de
telling.

#### De harde grens: wat mag in `my_prob` en wat niet

Het dossier voedt **de lezing**, niet de kansschatting. Dat is §2 en het is geen smaakkwestie:

| Bron | Lezing | `my_prob` |
|---|---|---|
| xG, doelpunten, schoten, opstellingen, blessures, vorm, h2h | ja | **ja** |
| `insights` van Fotmob | ja | **nee** — het is een selectie van feiten die Fotmob interessant vindt, geen volledige beschrijving |
| beurskoersen (Betfair, Matchbook) | ja, als marktbeeld | **nooit** |
| tipsites, "modelkansen" die odds meewegen | ja, als andermans lezing | **nooit** |

Een getal dat uit de markt komt en dan als `my_prob` tegen die markt wordt afgezet, meet niets meer
(§2). Dat is precies de fout waarop de correctie van 31 aug is ingetrokken. Zet marktafgeleide
bronnen daarom altijd in een eigen blok in `data/run-state/`, nooit in `prob_sources`.

### Promovendi: eerst omrekenen, dan pas `NONE` (toegevoegd 30 aug 2026)

Een ploeg die niet in de tabel van vorig seizoen staat, is bijna nooit een ploeg zonder historie —
hij heeft die historie alleen in de divisie eronder. Reken hem daarom eerst om, en zet hem pas op
`NONE` als dat aantoonbaar niet kan:

```python
from scripts.promotion import convert, TIER2, PromotionError
c = convert("Eredivisie (NED)", "ADO Den Haag", "2025/2026", league)   # league ná scale_level
c.tier      # "LIGHT" binnen het gemeten bereik, "NONE" erbuiten — nooit FULL
c.stats, c.splits, c.note
```

`scripts/promotion.py` haalt de stand van de divisie eronder bij **Fotmob** (dertien
divisieparen in `TIER2`, alle dertien op naam en land geverifieerd) en rekent hem om met
`convert_strength` uit `scripts/footballdata.py`. Welke factor daarbij hoort, bepaalt
`gap_and_range()` in drie stappen:

1. het gemeten divisiepaar bij football-data.co.uk (E0/E1, SP1/SP2, D1/D2, I1/I2, F1/F2, SC0/SC1);
2. anders `promotion.MEASURED_TIER2_GAP` — **zelf gemeten op 31 aug 2026** over de seizoenen
   2016/2017 t/m 2024/2025, op Fotmob, voor NED, DEN, POR, BEL, TUR en POL;
3. en pas als laatste `POOLED_GAP`.

Die meting van 31 aug was geen detail: op 30 aug leverde de gepoolde factor de grootste edge van
de run op (ADO Den Haag +2.5 bij Feyenoord, +23.6 pp). Ze bevestigde Nederland grotendeels
(0.614/1.564 tegen 0.605/1.513 gepoold) maar corrigeerde **Denemarken** duidelijk: de
verdedigingsfactor is daar 1.807 in plaats van 1.513, oftewel een Deense promovendus incasseert
fors meer dan de gepoolde factor aannam.

> **Hier stond tot 9 okt 2026 bij dat "na stap 2 geen enkele competitie uit de runlijst nog op een
> gepoolde factor draait". Dat was onwaar, en het is drie keer in een runrapport overgenomen.**
> De zin klopte op 31 augustus en is daarna niet meegegroeid: `Czech First League (CZE)` en
> `Swiss Super League (SUI)` zijn op 2 september aan `TIER2` toegevoegd en `Eliteserien (NOR)` en
> `Allsvenskan (SWE)` op 5 september, alle vier **zonder** eigen meting — dus alle vier op
> `POOLED_GAP`. De notities in `promotion.py` zeggen dat er zelf eerlijk bij; deze regel sprak ze
> tegen. En het is geen dode letter: op 9 oktober is **Västerås SK** (Allsvenskan) op de gepoolde
> factor omgerekend en met die sterkte doorgerekend.
>
> **Stand sinds 9 okt 2026.** Op die dag zijn, op besluit van de gebruiker, eerst
> `Romanian SuperLiga (ROU)` en daarna de laatste vier gepoolde paren gemeten — CZE, SUI, NOR en
> SWE. Van de twintig paren in `TIER2` draaien er nu acht op football-data.co.uk en twaalf op een
> eigen meting; **in de richting omhoog staat er geen enkel paar meer op `POOLED_GAP`.**
>
> Zet hier evengoed geen samenvattende zin neer die morgen weer achterhaald is: dat is precies hoe
> de vorige onwaarheid is ontstaan. **Lees de stand per selectie uit `GapResult.direction`**, die
> zelf "gepoold — ... niet apart gemeten" zegt, en neem die tekst over in het runrapport. Zodra er
> een nieuw paar aan `TIER2` wordt toegevoegd staat het weer op de pool tot iemand het meet.
>
> **En let op de richting OMLAAG, want die is nog niet af.** `MEASURED_TIER2_GAP` meet uitsluitend
> omhoog. `TIER1` heeft één paar zonder `fd_pair` — `Keuken Kampioen Divisie (NED)` →
> `Eredivisie (NED)` — en `convert_relegated` valt daar dus nog wél op `POOLED_GAP` terug
> (x1.654 aanval / x0.647 verdediging, n=240). Dat is geen randgeval: op 9 oktober liepen FC
> Volendam, Heracles en NAC Breda alle drie langs die tak, en één ervan is een gepubliceerde bet
> geworden. Het paar is die dag wél gemeten — **x1.772 / x0.621 over n=23**, dus een Nederlandse
> degradant houdt méér aanval over dan de pool aanneemt — maar niet toegepast: daarvoor is een
> eigen tabel voor de neerwaartse richting nodig en dat is meer dan een regel bijschrijven. Het
> staat als besluit bij de gebruiker.

### De laatste vier gepoolde paren zijn op 9 oktober 2026 gemeten

**`Czech First League (CZE)`, `Swiss Super League (SUI)`, `Eliteserien (NOR)` en
`Allsvenskan (SWE)` staan sinds die datum in `MEASURED_TIER2_GAP`**, op besluit van de gebruiker
en met dezelfde `measure_gap` als de acht paren ervoor:

| Paar | Aanval | Verdediging | n | tegen gepoold 0.605 / 1.513 |
|---|---|---|---|---|
| Allsvenskan (SWE) / Superettan | **0.551** | **1.723** | 22 | op **beide** kanten ongunstiger |
| Czech First League (CZE) / FNL | 0.608 | **1.835** | 12 | verdediging als Denemarken (1.807) |
| Eliteserien (NOR) / 1. Divisjon | 0.600 | 1.592 | 22 | bevestigt de pool |
| Swiss Super League (SUI) / Challenge League | 0.625 | **1.434** | 12 | verdediging milder |

**Waarom dit moest, en het is geen opruimwerk.** Deze vier zijn op 2 en 5 september aan `TIER2`
toegevoegd, ná de meting van 31 augustus, en draaiden sindsdien op de gepoolde factor — terwijl de
regel hierboven beweerde dat dat niet meer voorkwam. Op 9 oktober is **Västerås SK** op die
gepoolde factor omgerekend en doorgerekend, in dezelfde run die het gat vond. Zweden is precies
het paar waar de pool het meest naast zat, en in dezelfde richting op beide kanten: een Zweedse
promovendus houdt minder aanval over (0.551 tegen 0.605) én incasseert meer (1.723 tegen 1.513),
dus de pool schatte hem dubbel te sterk in.

Vier dingen die erbij horen:

1. **Twee van de vier bevestigen de pool, en dat is óók een uitkomst.** NOR (0.600 / 1.592) en SUI
   (0.625 / 1.434) liggen zo dicht bij 0.605 / 1.513 dat de meting daar vooral vastlegt wat werd
   aangenomen. Dat is winst: het staat nu zwart op wit in plaats van dat het hoopvol wordt
   overgenomen uit zes andere landen.
2. **CZE en SUI staan op n=12, het kleinste van alle twaalf paren** (BEL was met 13 de vorige
   ondergrens). Lees die twee met meer terughoudendheid dan NOR en SWE (beide n=22). De Tsjechische
   reeks begint bovendien bij 2018: id 253 heeft voor 2016/2017 en 2017/2018 geen bruikbare stand.
3. **NOR en SWE zijn met `calendar_year=True` gemeten.** Zonder die vlag bestaat "2016/2017" daar
   niet en gaf `measure_gap` stil **factor 1.000 / 1.000 over n=0** terug — het getal dat zegt dat
   er helemaal geen divisiegat is. Die val is op dezelfde dag gerepareerd: de functie weigert nu
   luidruchtig bij nul waarnemingen. Dat is ook de reden dat de notities in `TIER2`, die een
   volgende run al opdroegen deze meting te doen, hem niet hadden kunnen uitvoeren.
4. **Dit is niet met terugwerkende kracht op de run van 9 oktober toegepast**, net als bij
   Roemenië. Nagemeten wat het die dag zou hebben gedaan: bij IFK Göteborg – Västerås SK verdubbelt
   de edge op de thuiszege van +2,97 naar +5,96 pp, en de LIGHT-ondergrens om in de rangorde mee te
   dingen is 6,0 pp (`toplist.NEAR`). De selectie mist die grens dus met **0,04 procentpunt** en de
   gepubliceerde lijst van die dag blijft exact gelijk — op een haar, en dat hoort er zo bij te
   staan in plaats van als "geen effect".

### Roemenië is er op 9 oktober 2026 bij gekomen, Kroatië kan niet

**`Romanian SuperLiga (ROU)` / `Liga II (ROU)` staat sinds die datum in `TIER2` én in
`MEASURED_TIER2_GAP`: aanval 0.541, verdediging 1.811, n=16.** Op besluit van de gebruiker, nadat
Run B op 9 oktober de **hele Roemeense speelronde** op `NONE` had moeten zetten — Corvinul
Hunedoara – FC Voluntari (beide ploegen promovendus) en Sepsi OSK – Dinamo București. Het
Fotmob-id (9113) komt uit `api/data/allLeagues` onder ccode ROU en is bevestigd doordat Liga II op
10 en 11 oktober met acht respectievelijk twee duels in de daglijst stond.

**Lees dat aanvalsgetal, want het is het grootste dat tot nu toe is gemeten.** 0.541 tegen 0.614
(NED) t/m 0.716 (ESP) voor de andere zeven paren, en tegen 0.605 gepoold. Een Roemeense
promovendus houdt dus ongeveer de helft van zijn aanval over waar de pool tweederde aannam, en
zijn verdedigingsfactor (1.811) ligt óók fors boven de gepoolde 1.513 — allebei dezelfde kant op.
Had deze competitie op de gepoolde factor gedraaid, dan was een Roemeense promovendus op beide
kanten tegelijk te sterk ingeschat. Dat is de echte opbrengst van deze meting en ze is groter dan
het dichten van het gat zelf.

Twee dingen die erbij horen:

1. **n=16 over zes seizoenen, niet negen.** Id 9113 heeft voor 2016/2017 en 2017/2018 geen
   bruikbare stand, dus de meting loopt over de promovendi van 2018/2019 t/m 2024/2025. Lees 0.541
   als "ongeveer waar het ligt", net als bij de andere zeven.
2. **De factor bond niet met terugwerkende kracht.** Hij is ná de run van 9 oktober gemeten,
   terwijl het runrapport, het dagrapport en de notificatie van §7 al verstuurd waren. Dezelfde
   redenering als bij het terugzetten van poort 8 op 30 september: een al gepubliceerde run
   aanvullen zou een herberekening van die dag een andere uitkomst geven dan de run zelf gaf, en
   §7 kent één notificatie per run. Nagemeten wat het die dag zou hebben gedaan
   (`tmp-run/rb_oct09_roucheck.py`): beide duels rekenen door, maar élke selectie sneuvelt op
   poort 5, dus de dagranglijst was ongewijzigd gebleven. **Meet een nieuwe factor dus liever vóór
   de analyse van de dag, niet erna** — dan hoeft deze afweging niet.

**Voor Kroatië is er geen factor, en dat is een bronbevinding en geen openstaand werk.** Dezelfde
opdracht van 9 oktober vroeg hetzelfde voor `Croatian HNL (CRO)`, waar HNK Gorica – Rudeš op
`NONE` uitkwam. Fotmob heeft de Kroatische tweede divisie **niet**: `api/data/allLeagues` geeft
onder ccode CRO precies drie competities, en geen daarvan is een divisie — HNL (252), Croatian Cup
(275) en Super Cup (276). In veertien opeenvolgende daglijsten (9 t/m 22 oktober) komt er ook geen
tweede Kroatische competitie voorbij behalve de beker. Zonder stand van de Prva NL is er geen
relatieve invoersterkte en dus niets te meten: **niet "nog niet gemeten" maar niet meetbaar op
deze bron.** Een gepoolde factor erop zetten zou het gat wél dichten en is precies wat §2 en deze
paragraaf verbieden. Een Kroatische promovendus blijft daarom `NONE`. Wie dit ooit wil oplossen
heeft een andere bron voor de Prva NL nodig, geen regel in `promotion.py` — en hoeft dus niet
opnieuw naar een `fotmob_id` te zoeken.

### Griekenland en Oostenrijk zijn er op 11 oktober 2026 bij gekomen, Hongarije kan niet

**`Greek Super League (GRE)` / `Super League 2 (GRE)` en `Austrian Bundesliga (AUT)` /
`2. Liga (AUT)` staan sinds die datum in `TIER2` én in `MEASURED_TIER2_GAP`**, op besluit van de
gebruiker, gemeten met dezelfde `measure_gap` over de promovendi van 2016/2017 t/m 2024/2025:

| Paar | Aanval | Verdediging | n | tegen gepoold 0.605 / 1.513 |
|---|---|---|---|---|
| Greek Super League (GRE) / Super League 2 | **0.482** | **2.712** | 11 | op **beide** kanten veruit het ongunstigst dat tot nu toe is gemeten |
| Austrian Bundesliga (AUT) / 2. Liga | 0.615 | **2.009** | 10 | aanval als de rest, verdediging fors erboven |

Aanleiding: drie van de 42 duels van Run B op 11 oktober kwamen op `NONE` uit omdat deze tabel
geen ingang had voor de hoogste divisie van Griekenland, Hongarije en Oostenrijk — Iraklis,
Kispest Honvéd en Austria Lustenau zijn alle drie promovendus.

**Lees het Griekse verdedigingsgetal, want het is het grootste dat voor welk paar dan ook is
gemeten.** 2.712 tegen 1.434 (SUI) t/m 1.835 (CZE) voor de andere elf paren, en tegen 1.513
gepoold: een Griekse promovendus incasseert bijna tweemaal zoveel als de pool aannam, en houdt
tegelijk nog geen helft van zijn aanval over (0.482 tegen 0.605 gepoold). Beide kanten dezelfde
richting op, net als bij Roemenië, maar forser. Het is geen uitschieter van één seizoen: negen
van de elf waarnemingen liggen boven 1.6 en de reeks loopt van 2016 tot 2024.

**En let op n.** Elf en tien waarnemingen is het kleinste van alle veertien paren (CZE en SUI
stonden met 12 op de vorige ondergrens). Lees deze twee met navenant meer terughoudendheid, en
onthoud dat `conversion_in_range` ze ook smal maakt: het gemeten invoerbereik is GRE
1.282–1.949 aanval / 0.259–0.905 verdediging en AUT 1.183–1.508 / 0.519–0.814.

**Wat het op de dag zelf zou hebben gedaan, nagerekend en niet toegepast** (§4 hierboven: meet
een nieuwe factor liever vóór de analyse dan erna, en een al gepubliceerde run aanvullen zou een
herberekening een andere uitkomst geven dan de run zelf gaf). Van de drie duels:

- **Iraklis – Levadiakos** rekent door op `LIGHT`: relatieve aanval 1.627 valt binnen
  1.282–1.949, verdediging 0.622 binnen 0.259–0.905.
- **Hartberg – Austria Lustenau** blijft `NONE`, maar nu om een **gemeten** reden in plaats van
  bij gebrek aan een tabel: de relatieve aanval van Austria Lustenau is 1.077 en dat ligt ónder
  het gemeten bereik van 1.183. Dat is `conversion_in_range` die precies doet waarvoor hij
  bestaat (de Coventry-val), en het is een beter antwoord dan het oude, ook al verandert de
  uitkomst niet.
- **Kispest Honvéd – Újpest** blijft `NONE`, zie hieronder.

#### Voor Hongarije is er geen factor, en het is een derde soort bevinding

Niet Griekenland (meetbaar) en niet Kroatië (de divisie bestaat niet bij de bron), maar iets
daartussen — en het is de gevaarlijkste van de drie. **De NB II bestaat wél bij Fotmob**
(`api/data/allLeagues` geeft onder ccode HUN het id 9117), maar **dat id negeert de
seizoensparameter**: `fetch_league_stats(9117, <seizoen>)` geeft voor elk opgevraagd seizoen
exact dezelfde stand terug — zestien ploegen met `played = 9`, oftewel de lopende, half
gespeelde competitie van 2026/2027. Nagemeten over vijf ver uit elkaar liggende seizoenen: vijf
verzoeken, één stand. Bij Liga II (9113), Super League 2 (8815) en 2. Liga (119) geeft diezelfde
controle vier à vijf verschillende standen met `played` 18 tot 36.

**Dit is dezelfde stille faalstand die deze repo al twee keer heeft gekost, in een derde
gedaante.** `prompts/run-b.md` beschrijft hem voor de seizoensnotatie van
kalenderjaarcompetities (*"Fotmob geeft op een onbekende seizoensnotatie geen fout maar valt
stil terug op het lopende seizoen"*) en `measure_gap` kreeg er op 9 oktober een rem voor bij nul
waarnemingen. Hier komt hij terug op een id dat de parameter volledig negeert, en de uitkomst
zou **geen foutmelding** zijn geweest maar een factor uit één halve tabel, vergeleken met negen
verschillende NB I-seizoenen. Dat het op 11 oktober toch een fout gaf is toeval: de lopende NB II
stond op negen speeldagen en `min_played` is tien. Eén speeldag later was er een getal uitgekomen.

**`measure_gap` weigert zo'n meting sinds 11 okt 2026 luidruchtig** (`_tier2_heeft_historie`):
twee ver uit elkaar liggende seizoenen opvragen en vergelijken, en bij een identiek antwoord een
`PromotionError` met de reden erbij. Dat kost twee Fotmob-verzoeken en geen credits. Wat die
controle **niet** vangt is een bron die per seizoen wel iets anders geeft maar het verkeerde;
daar is geen goedkope controle voor.

Een Hongaarse promovendus blijft daarom `NONE`. Wie dit ooit wil oplossen heeft een andere bron
voor de NB II nodig, niet een regel in `promotion.py` — en hoeft niet opnieuw naar een
`fotmob_id` te zoeken, want 9117 is het juiste id en het probleem zit niet in het id.

### De Spaanse derde divisie is er op 5 oktober 2026 bij gekomen

**`LaLiga2 (ESP)` / `Primera Federación (ESP)` staat sinds die datum in `TIER2` én in
`MEASURED_TIER2_GAP`: aanval 0.716, verdediging 1.581, n=28.** Op besluit van de gebruiker
gemeten, met dezelfde `measure_gap` als de zes paren van 31 augustus.

Aanleiding: **vier runs op rij kostte dit gat een duel**, en elke keer een andere ploeg — Sabadell
op 2 en 3 oktober, Celta Fortuna op 4 oktober, Tenerife op 5 oktober, die laatste de énige
wedstrijd die Run B die dag in het inzetvenster had. Er bestond geen Spaans divisiepaar onder
LaLiga2, dus viel de omrekening terug op de TIER1-tak (degradant uit La Liga) en kwam er `NONE`
uit met een foutmelding die alleen over La Liga sprak.

Drie dingen die hierbij vastliggen:

1. **De divisie speelt in twee parallelle groepen, en dat is geen administratief detail.** De
   Primera Federación heeft Group 1 en Group 2 van elk twintig ploegen, met **eigen**
   competitiegemiddeldes: 1.366 thuis / 1.058 uit tegen 1.316 / 0.937 (2025/2026). Een ploeg hoort
   tegen de stand van zijn **eigen** groep te worden genormaliseerd. `promotion.lower_table()`
   zoekt die groep op en `fotmob.fetch_league_stats(..., group=...)` haalt hem; `measure_gap` meet
   per groep. Zonder dat levert `fetch_league_stats` stil de eerste van de twee en klopt de
   normalisatie bij geluk in plaats van bij ontwerp.
2. **Verwar een opdeling niet met een kampioenssplitsing.** Fotmob gebruikt hetzelfde veld voor
   beide, maar bij een splitsing (Denemarken, België, Schotland) **overlappen** de groepen met de
   volledige stand — Lyngby staat in zowel "Promotion Group" als "1. Division" — en dáár is de
   grootste groep wél het juiste antwoord. `fotmob.partitioned_groups()` geeft groepsnamen alleen
   bij een echte, disjuncte opdeling. Dat onderscheid is niet theoretisch: de zelftest van
   `promotion.py` ving een eerdere versie die Lyngby weigerde.
3. **Het bereik blijft een poort, en het bindt hier meteen.** Van de drie ploegen die de lacune
   zichtbaar maakten komen er twee door (Tenerife `LIGHT`, Sabadell `LIGHT`) en blijft de derde
   `NONE`: de relatieve verdediging van **Celta Fortuna** is 1.042 tegen een gemeten maximum van
   0.925, dus `conversion_in_range` weigert. Dat is correct gedrag en precies de Coventry-val
   waarvoor die poort bestaat — een beloftenelftal dat promoveerde met een verdediging zwakker dan
   alles wat ooit is gemeten, is geen geval om op te extrapoleren.

Wat de meting zelf zegt, en het wijst de andere kant op dan Denemarken: **op de aanvalskant is het
gat kleiner dan de gepoolde factor aannam** (0.716 tegen 0.605), dus de pool was hier te streng en
een Spaanse promovendus houdt méér van zijn aanval over. De verdediging (1.581 tegen 1.513) scheelt
nauwelijks. En de twee tijdperken van die divisie — Segunda B met vier groepen t/m 2019/20, Primera
Federación met twee vanaf 2022/23 — geven apart gemeten bijna hetzelfde antwoord (0.695/1.637 bij
n=16 tegen 0.719/1.544 bij n=12). **Dát is de reden dat ze samen één factor vormen**, niet de wens
om n groter te maken; lopen ze ooit uiteen, dan hoort alleen het Primera Federación-tijdperk te
blijven.

**Meet zo'n gat nooit met een soepele naamvergelijking.** De eerste poging koppelde `Jong Ajax` aan
`Ajax` en `Jong FC Utrecht` aan `FC Utrecht` — beloftenelftallen spelen permanent in de Eerste
Divisie en promoveren nooit — en dat gaf een "promovendus behoudt zijn aanval"-factor van 1.010.
`measure_gap` eist daarom exacte of genormaliseerd-exacte namen, en `find_team` accepteert een
afkorting alleen als **voorvoegsel** (`Ipswich` op `Ipswich Town` wel, `Ajax` op `Jong Ajax` niet).

Aanleiding: op 30 aug 2026 kregen vier duels `NONE` — Feyenoord – ADO Den Haag, Willem II – SC
Heerenveen, Cambuur – FC Twente en Lyngby – OB — omdat football-data.co.uk de Eerste Divisie en de
Deense 1. Division niet dekt. Fotmob heeft die divisies wél, met doelpunten en thuis/uit-splits
voor alle vier de ploegen. Er was dus geen datagat maar een bronngat, en het kostte vier analyses.

Twee dingen die hier blijven gelden:

- **`conversion_in_range` is een poort, geen aantekening.** Buiten het gemeten bereik is er geen
  meting, dus geen onafhankelijke kansinput op het niveau waarop gespeeld wordt: `NONE`, geen bet.
  Dat is de Coventry-val uit de docstring van die functie, en hij kost anders +21 pp schijnedge die
  alle andere poorten haalt.
- **Een omgerekende ploeg is nooit `FULL`.** `RESIDUAL_SPREAD` houdt na correctie nog ~0.16
  relatieve sterkte over. De omrekening haalt de systematische fout eruit, niet de onzekerheid.

### In een beker ligt de basis per WEDSTRIJD, niet per toernooi (toegevoegd 15 sep 2026)

Een beker heeft zelf geen stand en dus geen competitiegemiddelde om ploegen op te normaliseren.
Daarom hangt elk toernooi aan één vaste basisdivisie — `promotion.CUP_BASE`: de League Cup en de
FA Cup aan de Premier League, de Coppa Italia aan de Serie A, de KNVB Beker aan de Eredivisie, de
DFB Pokal aan de Bundesliga. Een ploeg die daar niet in staat wordt omgerekend uit de divisie
eronder, en dat gaat **één** divisie diep, want verder is er geen meting.

Tot 15 september viel een duel daarmee op `NONE` zodra een ploeg twee divisies lager speelde. Dat
is juist zolang de twee ploegen op **verschillende** niveaus staan: dan is het krachtsverschil
tussen die niveaus precies wat je moet kennen en niet hebt. **Maar spelen ze allebei in dezelfde
divisie, dan is er niets te overbruggen.** Het duel is gewoon door te rekenen in de context van
die divisie, net als een competitiewedstrijd daar — dat het in een beker wordt gespeeld verandert
aan de rekensom niets. De omweg langs de basisdivisie liep dan naar een muur die er niet stond.

```python
sd = promotion.shared_lower_division(promotion.CUP_BASE.get(comp, comp), home, away, season)
if sd is not None:          # beide ploegen in dezelfde divisie onder de basis
    primaryId, basis_comp = sd.fotmob_id, sd.competition
```

De functie loopt de `TIER2`-keten af (standaard drie diep) en geeft de **eerste** divisie terug
waarin **beide** namen voorkomen, of anders `None`. Nooit een gok, nooit een gepoolde factor.

Twee dingen die daarbij vastliggen:

1. **Dit lost een duel tussen verschillende divisies niet op, en dat is de bedoeling.** Op 15 sep
   bleef Reading – Brentford (League One tegen Premier League) `NONE`, en terecht: daar is het
   niveauverschil wél de vraag. Alleen Peterborough United – Barnsley, twee League One-ploegen,
   werd gered. Op 8 september gold hetzelfde: Leyton Orient – Bradford wel, Bournemouth – Lincoln
   niet.
2. **De tier komt uit de gevonden divisie zelf, niet uit de beker.** Heeft die divisie xG bij
   Fotmob, dan is het duel `FULL` — er is immers niets omgerekend, dus de regel "een omgerekende
   ploeg is nooit `FULL`" is hier niet van toepassing. League One en League Two hebben xG; een
   divisie zonder xG levert `LIGHT`.

Leg `basis_per_wedstrijd` vast in `data/run-state/`, net als de promovendi-omrekening, en let op
de cachesleutel: de gevonden divisie deelt zijn competitiegemiddelde **niet** met de beker.

### Kruis-grens: Europese duels zijn doorrekenbaar (toegevoegd 8 sep 2026, op verzoek van de gebruiker)

**Dit vervangt de regel die van 18 aug t/m 8 sep 2026 gold: "kruis-grens → `data_tier = NONE`".**

Die regel was juist zolang er geen meting was. Bij een duel tussen ploegen uit verschillende
LANDEN staan de twee sterktes op onvergelijkbare schalen — elke ploeg is genormaliseerd op het
gemiddelde van zijn eigen competitie — en het niveauverschil tussen die twee competities kende
het model niet. Wat er dan uitkwam was dat ontbrekende niveauverschil, verkleed als edge: op
19 aug 2026 zeventien procentpunt op één uitwinst bij Atlético – Málaga.

Dat gat is nu gemeten. `scripts/interleague.py` bevat per competitie een aanval- en een
verdedigingsfactor, gefit op **2111 kruis-grensduels** uit UCL, UEL en UECL over de seizoenen
2021/2022 t/m 2025/2026. Gebruik hem zo:

```python
from scripts import interleague

lg = interleague.reference_league()          # het Europese niveau: thuis 1.572 / uit 1.179
ch = interleague.convert_team(home_id, home_name, "2025/2026")   # laatst AFGERONDE seizoen
ca = interleague.convert_team(away_id, away_name, "2025/2026")
if not (ch.in_range and ca.in_range):
    tier = "NONE"                            # buiten het gemeten bereik → geen bet
else:
    tier = "LIGHT"                           # nooit FULL, zie hieronder
    p_xg = analyze_match(ch.stats, ca.stats, lg)
    p_sp = analyze_match_from_splits(ch.splits, ca.splits, league=lg)
```

`convert_team` gooit `InterLeagueError` zodra een poort dichtgaat — geen gemeten factor voor dat
land, ploeg speelt niet in de hoogste divisie, of geen bruikbare stand. Vang die af en zet
`data_tier = NONE`; stil terugvallen op factor 1.0 is precies de fout die deze module wegneemt.
Leg `ch.note` en `ca.note` vast in `data/run-state/` onder `kruis_grens`, net als bij de
promovendi-omrekening.

**Vier dingen die vastliggen en die je niet moet versoepelen:**

1. **Een omgerekende ploeg is nooit `FULL`.** Zelfde regel en zelfde reden als bij de promovendi:
   de omrekening haalt de systematische fout eruit, niet de onzekerheid. `LIGHT` betekent
   `EDGE_THRESHOLD_LIGHT` = 16.0 pp, en daar gaat de herijking van §1g nog overheen.
2. **27 competities hebben een factor, de rest niet.** Onder `interleague.MIN_MATCHES` = 40
   Europese duels is de factor vrijwel volledig door de regularisatie bepaald en dus een aanname
   in plaats van een meting. Slowakije, Slovenië, Finland, Ierland, IJsland, Wales en de andere
   kleine competities blijven daarom `NONE` — en dat is ook waar het model het minst weet.
3. **`in_range` is een poort, geen aantekening.** Buiten het waargenomen bereik van de omgerekende
   aanval (0.585–2.432) en verdediging (0.388–1.446) is er geen meting. Dezelfde Coventry-val als
   bij `promotion.conversion_in_range`.
4. **Dit maakt het model niet beter dan de bookmaker.** Op de zes Champions League-duels van
   8 sep 2026 week het na omrekening gemiddeld 11.9 pp af van de de-vigde marktkans, en er kwam
   **nul** bets uit: de hoogste herijkte edge was +10.1 pp tegen een drempel van 16.0. Zonder de
   herijking zouden er zeven selecties zijn gekwalificeerd, alle zeven op AEK Athens – LASK — het
   duel waar het model 20.4 pp van de markt af zat. Dat is exact het patroon waar §1g voor
   waarschuwt: de grootste geclaimde edge is de grootste modelfout.

De volledige meting, de uit-steekproefcontrole en de afgewezen varianten staan in de docstring van
`scripts/interleague.py`. Wat je daaruit moet onthouden voordat je eraan sleutelt: zonder deze
factoren haalde het model op kruis-grensduels een 1X2-Brier van 0.66249 tegen 0.66667 voor
1/3-1/3-1/3 gokken — **niet te onderscheiden van blind gokken**, en dát is waarom de NONE-regel van
18 augustus goed was. Met de factoren wordt dat 0.56869, uit-steekproef gemeten op 489 duels die
bij het fitten geen rol speelden.

**Hermeten na afloop van het Europese seizoen 2026/2027.** De drift is echt: tussen 2021-2023 en
2024-2026 zakt Nederland van 1.25 naar 0.87 en stijgt Frankrijk van 1.35 naar 1.64. Recentere
seizoenen zwaarder wegen is geprobeerd en werkt niet (halfwaardetijd 1 jaar is aantoonbaar
slechter dan vlakke gewichten) — het antwoord is opnieuw meten met méér data, niet slimmer wegen.

---

## 5. Outputformat

### Dekkingsrapportage (bovenaan, verplicht)

Een tabel met elke competitie uit je runlijst en precies één status:

| Status | Betekenis |
|---|---|
| `GEANALYSEERD` | wedstrijden vandaag + datadekking |
| `GEEN WEDSTRIJD` | niets op de kalender vandaag |
| `BUITEN DATADEKKING` | wedstrijden vandaag, maar geen werkende onafhankelijke kansbron (noem welke bron faalde + status) |
| `AFGEKAPT` | wel dekking, maar buiten `MAX_DEEP_ANALYSES` gevallen (noem het aantal) |
| `BUITEN DE RUNLIJST` | er wordt gespeeld, maar het toernooi staat vandaag niet op de lijst — de zes bekers in de eerste seizoenshelft (`cups.reason`, zie `prompts/run-a.md`). **Dit is géén `GEEN WEDSTRIJD`**: dat zou hetzelfde zijn als een stille truncatie in Stage 4 |

Doe niet alsof de dekking volledig is als dat niet zo is.

#### De overige wedstrijden staan op GESCHIKTHEID, niet per competitie (18 nov 2026, op besluit van de gebruiker)

**Onder de statustabel hierboven komt een tweede tabel: élke bekeken wedstrijd die geen bet werd,
aflopend op `selection_score`.** De gebruiker:

> *"Daarnaast wil ik, in de dekkingsrapportage, dat je de overige wedstrijden die je ook hebt
> bekeken rangschikt op geschiktheid om te betten (nu groepeer je ze volgens mij op competitie).
> Dus als je op donderdag 3 bets hebt, en er maar twee mag publiceren, dan staat die derde bet
> waar geen enkel filter iets op tegen had en die ook genoeg voordeel toonde, bovenaan in de
> dekkingsrapportage, met daarbij een groene markering. Daarna rangschik je de rest, zonder een
> markering. Zo zie ik tenminste wat er buiten valt."*

Wat daarmee vastligt, en `scripts/report.py` rendert het zelf uit `data/run-state/` — **niet
overtypen**:

1. **Bovenaan, groen gemarkeerd: de gekwalificeerde selecties die niet zijn gepubliceerd.** Dat
   zijn de selecties waar géén enkele poort iets op tegen had en die hun drempel haalden, en die
   alleen op `MAX_SHORTLIST` strandden — de `lijstlengte`-rijen van §5b. Groen betekent hier
   precies één ding: *dit was een volwaardige weddenschap en alleen de lengte van de lijst hield
   hem tegen.* Ze staan bovenaan ook als hun score lager is dan die van een afgewezen kandidaat,
   want het onderscheid is een ander: niet "beter" maar "niets op tegen".
2. **Daarna de rest, op score, zonder markering**, met per regel de poort waarop de selectie
   sneuvelde.
3. **Onderaan de wedstrijden waar niets is doorgerekend** (`tier = NONE`, geen prijzen), met een
   **streepje** in de scorekolom en niet met een nul. Een wedstrijd zonder kandidaten heeft geen
   onderkant — dezelfde regel die Stage 4 voorschrijft voor de datarijkdom van een lege lijst.
4. **De score is dezelfde `selection_score` als in §1a en §5**: voordeel in procentpunten ×
   kans × (FULL 1.0 | LIGHT 0.5), toegepast op de sterkste kandidaat van die wedstrijd. Eén
   weegregel voor de bets, de topselectie én deze tabel, zodat de drie niet uiteen kunnen lopen.
5. **Wedstrijden die wél een bet werden, staan hier niet in.** Die staan in de topselectie
   erboven; ze twee keer tonen maakt de lijst langer en niet duidelijker.

`python3 scripts/report.py selftest` pint dit vast — dat de groene regel bovenaan staat ook als
haar score lager is, dat er precies één markering per gekwalificeerde selectie komt, en dat een
wedstrijd zonder selectie een streepje krijgt.

**6. Is de lijst leeg, dan staat er dát er niets afviel — de sectie verdwijnt nooit** (toegevoegd
19 nov 2026, op aanwijzing van de gebruiker). Tot die datum gaf `render_coverage_ranked` bij nul
rijen een lege string terug en viel de hele rangschikking stilzwijgend van de pagina. Op een dag
zonder wedstrijden zag de gebruiker daardoor **niets** staan, en van buiten af is dan niet te
onderscheiden of er niets afviel of dat de tabel nooit gebouwd is. Dat is exact het bezwaar dat
deze paragraaf hieronder bij "Net niet" maakt, en het geldt hier net zo goed: het verschil tussen
*geen enkele kandidaat* en *vijf die net afvielen* is precies wat deze tabel moet laten zien.
Schrijf in de lege stand dus uit **dat** de rangschikking er is, **wat** er normaal in staat en
**waarom** hij vandaag leeg is — geen lege tabel met alleen een kop.

### Per wedstrijd

Bij een **bet**:

```
[Thuis] – [Uit] · [aftrap lokale tijd NL] · [competitie]
Data: FULL | LIGHT
Bet: [markt + selectie] — Odds: best [x.xx] ([bron]) of target ≥ [x.xx]
Implied prob: xx.x%  •  My prob: xx.x%
Edge: +x.x pp  •  Confidence: High | Medium | Low
Inputs: [de sturende onafhankelijke inputs, met bron per cijfer]
Onderbouwing: [max 5 zinnen, data-gedreven]
```

Bij **geen bet**:

```
[Thuis] – [Uit] · [aftrap] · [competitie]
Data: FULL | LIGHT | NONE
GEEN BET — [reden in één regel: edge onder drempel / geen onafhankelijke input /
             odds buiten band / data conflicterend]
```

### Topselectie

Rangschik alle gepubliceerde bets op **Edge × Probability × Data-betrouwbaarheid**, met dezelfde
formule waarmee je in §1 de markt binnen een wedstrijd hebt gekozen:

```python
from scripts.model import selection_score
selection_score(edge_pp, my_prob, data_tier)      # = edge_pp × my_prob × (FULL 1.0 | LIGHT 0.5)
```

Eén weegregel voor beide, zodat de selectie die je publiceert en de plek die hij in de shortlist
krijgt niet uit elkaar kunnen lopen. Zet de score in de tabel, zodat de volgorde na te rekenen is
in plaats van te geloven.

Geef de top `MAX_SHORTLIST`, met per bet: Probability • Edge • Score • Risicoklasse
(Low/Medium/High) • waarom deze wél en de eerstvolgende net niet. Maximaal
`MAX_LIGHT_IN_SHORTLIST` bets met `LIGHT`.

**Deze topselectie hoort óók op de HTML-pagina van §6c, niet alleen in het markdown-runrapport.**
Dat is toegevoegd op 22 aug 2026, op verzoek van de gebruiker, nadat hij hem in beide dagrapporten
miste. En terecht: `report.py` rendert de bets sinds zijn bestaan ongeordend onder elkaar en deed
niets met het `shortlisted`-veld dat wél in `picks.jsonl` staat — `grep -c shortlisted scripts/report.py`
gaf 0. Op een dag met dertien bets bleef daarmee precies de vraag onbeantwoord die de gebruiker
stelt: welke zou ik nou spelen. `render_shortlist()` doet dat nu, en `rank_picks()` zet ook de
bets zelf op scorevolgorde, zodat de twee rapporten van dezelfde run niet uiteen kunnen lopen.

Het opgeslagen `shortlisted`-veld is daarbij leidend, want dat is het besluit van de run zelf
(inclusief `MAX_LIGHT_IN_SHORTLIST`). **Zet dat veld dus goed** — staat het op elke pick `false`,
dan valt de pagina terug op de bovenste `MAX_SHORTLIST` op score en gaat `MAX_LIGHT_IN_SHORTLIST`
verloren. `report.py` leidt de dagsoort zelf af uit de datum (`max_shortlist()`: 3 op ma–do, 5 op
vr–zo), dus die hoeft nergens te worden meegegeven.

**Risicoklasse is iets anders dan score, en dat blijft zo.** De score rangschikt; de risicoklasse
waarschuwt. Een bet kan bovenaan staan én High risico zijn — dat was op 14 aug het geval bij AGF,
waar de markt 18 procentpunt afweek van het model. Vervang het een niet door het ander.

Zijn er minder gekwalificeerde bets dan `MAX_SHORTLIST`? Lever er minder. **Vul niet aan.**

### 5b. De drempel snijdt aan het eind, niet aan het begin (gewijzigd 20 sep 2026, op verzoek van de gebruiker)

**`EDGE_THRESHOLD_FULL` is geen poort meer maar een afkapping.** De volgorde was: per wedstrijd
alles doorrekenen, per selectie toetsen aan 8,0 procentpunt, en wat overbleef publiceren. Dat
leverde veertien dagen achtereen niets op. De gebruiker stelde de omkering voor:

> *"Kun je niet die drempel naar achteren trekken, eerst van alle wedstrijden die je onderzoekt
> ophalen wat de beste kansen zijn, die op een rijtje zetten en pas als er 'te veel zijn' de lijn
> bij 8,0 zetten?"*

Vanaf nu dus:

1. Reken elke wedstrijd door zoals altijd, over alle zes de markten.
2. Neem **per wedstrijd de sterkste selectie** op `selection_score` (§1a) — de 0-of-1-bet-regel
   verandert niet, dit is dezelfde keuze als voorheen.
3. Zet die op één rij over de hele runlijst, aflopend op score.
4. **Publiceer de bovenste `MAX_SHORTLIST`** (2 op ma–do, 3 op vr, 5 op za, 4 op zo — §0).
5. **Snijdt `EDGE_THRESHOLD_FULL` pas hier**: staan er méér dan `MAX_SHORTLIST` selecties bóven de
   drempel, dan is de drempel de grens en niet de rangorde. Staan er minder — wat sinds 5 september
   vrijwel altijd het geval is — dan bepaalt de rangorde de lijst en gaat de drempel mee als
   **label** per regel, niet als veto.

De zeven andere poorten (koersband, anti-circulariteit, datatier, tegenstrijdige methodes,
robuustheid, context, underdog) blijven **wél** poorten. Die houden tegen omdat de selectie zelf
niet deugt; de drempel hield alleen tegen omdat het er te weinig waren. De underdog-poort stond
van 25 t/m 30 september 2026 stil en is vanaf 1 oktober weer een poort (§1e).

#### Wat er gebeurt met een gekwalificeerde selectie die niet past (vastgelegd 26 sep 2026)

Stap 5 hierboven beschrijft het geval dat er **méér** selecties boven de drempel staan dan er
regels in de lijst passen. Wat er dan met de selecties gebeurt die afvallen, stond hier niet, en
dat is sinds 24 september twee keer voorgekomen: Run C liet op die dag Portugal – Wales (BTTS ja
@ 2.30, rang 4 bij `MAX_SHORTLIST` = 3) buiten de lijst, en Run B had er op 26 september twee —
zeven selecties haalden alle acht de poorten én hun drempel, en er passen vijf regels in.

Zo'n selectie is geen afgewezen kandidaat: er is geen enkele poort die haar heeft tegengehouden.
Ze is ook geen bet. Leg haar daarom vast als:

1. een `gekwalificeerd_niet_gepubliceerd`-blok op de wedstrijd in `data/run-state/`, met de
   selectie, de koers, de edge, de `selection_score`, de **rang** in de dagranglijst en de reden;
2. een `near_miss` met **`failed_gate = "lijstlengte"`**, zodat `shadow.py collect` haar afrekent.

**Gebruik precies die naam en verzin geen tweede.** Het is één vraag — wat kost de lijstlengte ons
— en twee namen zouden één populatie in twee reeksen splitsen, waarna geen van beide ooit de ~30
afgewikkelde gevallen haalt die §6d eist. Op 26 sep 2026 stond de reeks op 3 rijen, waarvan 1
afgewikkeld (verloren).

> **Stand op 18 november 2026: de reeks haalde de 30 van §6d, en de gebruiker heeft de lijst
> daarop KORTER gemaakt. Lees dit voordat je iets met deze reeks doet.**
>
> Run A van 18 november stelde vast dat `lijstlengte` voor het eerst de ~30 afgewikkelde gevallen
> haalde die §6d eist: **30 bets, 15 winnaars, +6,24u = +20,8%**, op **t = +0,89** — positief maar
> niet van nul te onderscheiden. Die run heeft er daarom géén besluit aan verbonden en geen
> parameter aangeraakt, precies zoals §1e dat voor poort 8 voorschrijft.
>
> **De gebruiker heeft vervolgens de andere kant op besloten dan het cijfer wijst:**
> `MAX_SHORTLIST` gaat van 3/5 naar **2 (ma–do) · 3 (vr) · 5 (za) · 4 (zo)** (§0). Dat is geen
> vergissing en het hoort niet als zodanig te worden gelezen. Twee dingen volgen eruit:
>
> 1. **De reeks groeit vanaf nu sneller**, want er vallen per dag meer gekwalificeerde selecties
>    buiten de lijst. Dat is ook de reden dat ze zichtbaar wordt gemaakt: §5 schrijft sinds deze
>    datum voor dat zo'n selectie **bovenaan de dekkingsrapportage staat, groen gemarkeerd**.
> 2. **De gebruiker kijkt opnieuw bij 100 afgewikkelde gevallen** — zijn woorden: *"Na 100
>    gevallen wil ik even kijken wat we ermee gaan doen."* Noem de stand daarom elke run onder
>    "Stand van het logboek", mét het aantal, en leg de vraag **bij 100 voor** en niet eerder.
>    Dat is een hogere lat dan de ~30 van §6d, en met opzet: bij 30 stond t op +0,89 en dat is te
>    weinig om een lijstlengte op te kiezen.
>
> **Een run verandert `MAX_SHORTLIST` nooit op eigen initiatief**, ook niet als deze reeks bij 100
> gevallen hard positief staat. Het gaat over risicobereidheid en hoeveel regels de gebruiker 's
> ochtends wil lezen — dezelfde redenering als bij `selection_score` (§1a) en poort 8 (§1e).

**En tel `lijstlengte` nooit bij `edge` op.** `edge` betekent "te weinig voordeel"; deze rij
betekent "genoeg voordeel, maar andere wedstrijden hadden er meer". Dat zijn twee populaties en een
gezamenlijke ROI beantwoordt geen van beide vragen — dezelfde regel als bij `herijking` (6 sep) en
`underdog_ruw` (15 sep).

Let ten slotte op wat dit betekent voor `poort8_vervallen`: het veld `gepubliceerd` daarin zet de
analyse op `True` zodra de wedstrijd een bet oplevert, en dat klopte zolang elke bet ook
gepubliceerd werd. Met de lijstlengte als bindende afkapping niet meer — zet het bij zo'n selectie
terug op `False`, anders meet de reeks van §1e kanten waarop nooit is gespeeld.

**Schrijf er per regel bij waar hij staat.** Elke gepubliceerde regel draagt zijn edge én of hij de
oude lat haalt, zodat de lijst leesbaar blijft als "dit is het beste van vandaag" en niet wordt
gelezen als "dit is een gevonden voordeel". Dat onderscheid is de hele reden dat deze wijziging
mag: §1g heeft op 552 afgerekende gevallen gemeten dat er **geen** drempel op de herijkte edge
bestaat die geld oplevert, en dat het rendement het slechtst is bij de hóógste geclaimde edge. Een
lijst van vijf is dus geen selectie van winnaars maar een rangschikking van wat het model het
sterkst vindt — en dat is precies wat de gebruiker wil zien.

**Wat dit kost, eerlijk.** Het schaduwlogboek zegt dat de groep die net onder de drempel viel op
+0,3% staat over 207 afgewikkelde gevallen — niet beter dan de rest, maar ook niet slechter. Deze
wijziging maakt de routine dus niet winstgevender; ze maakt haar weer leesbaar. Verwacht ongeveer
`MAX_SHORTLIST` regels per run in plaats van nul, met een rendement in de orde van −10%.

**En let op waarop je rangschikt.** Op 19 september bestond de top vijf onder de oude sortering uit
vier selecties op de underdog-kant — precies de eentonigheid waar de gebruiker over viel. Na de
`shrink`-correctie van die dag (§6e) wordt diezelfde lijst aangevoerd door Galatasaray dat wint bij
Trabzonspor en Osasuna −1, allebei favorieten. De rangorde is dus gevoeliger voor de kalibratie van
het model dan voor de plek van de drempel. Blijft de lijst dagen achtereen uit één hoek komen, dan
is dat een signaal over het model en niet over deze regel.

### 5a. De dagelijkse top-N, twee keer gerekend (toegevoegd 6 sep 2026, op verzoek van de gebruiker)

De topselectie hierboven bevat alleen **gepubliceerde bets**, en die zijn er sinds de herijking
van §1g vaak nul. Daarmee verdween ook het zicht op wat er dan wél bovenaan stond. Elke run levert
daarom **twee ranglijsten** van elk `MAX_SHORTLIST` regels — 2 op ma–do, 3 op vr, 5 op za en 4
op zo (§0), dezelfde
parameter, geen nieuwe:

```bash
python3 scripts/toplist.py --run <a|b> --date YYYY-MM-DD
```

| Lijst | Rangschikt op | Waarvoor |
|---|---|---|
| **herijkt** | `selection_score(edge_pp, my_prob, tier)` — ná `recalibrate.apply` | dit is de lijst waaruit bets komen |
| **ruw** | `selection_score(edge_raw, my_raw, tier)` — vóór de herijking | wat de routine tot 5 sep zou hebben gezien |

Beide lijsten geven **één regel per wedstrijd** (§1, 0-of-1-bet: dezelfde mening in vier markten
is één bevinding), en noemen per regel de koers, de kans, de edge en de poort waarop de selectie
sneuvelde. Ze staan in het markdown-runrapport én op de HTML-pagina van §6c; `scripts/report.py`
rendert ze uit `data/run-state/`, dus **niet overtypen**.

**Publiceren verandert hier niet door.** Een bet moet alle acht poorten halen op de **herijkte**
`my_prob`, precies zoals §1 al zei. Omdat de herijking een kans **binnen de speelbare koersband** (1.30–6.00, dus een kans tussen 16.7% en 76.9%) altijd verlaagt, haalt een selectie
die de herijkte drempel haalt hem ook ruw — "hij haalt beide modellen" is dus dezelfde eis, hardop
gezegd, en geen versoepeling.

Dat is nagerekend en niet aangenomen: met de fit van 6 sep (`a=0.909, b=-0.445`) verhoogt
`recalibrate.apply` een kans alleen onder ongeveer **0.7%**, en dat komt overeen met een koers van
ruim 140 — ver buiten `MAX_ODDS`. Poort 2 sluit dat gebied dus al af. Toch controleert de analyse
het per selectie met een `bet_beide`-vlag in plaats van erop te vertrouwen: de fit loopt mee met
het logboek en is elke run een ander getal (§1g), en een toekomstige fit die binnen de band wél
verhoogt zou anders stilzwijgend een bet doorlaten die maar één van de twee modellen haalt.

> **Die toekomstige fit is er, sinds 20 september 2026 — lees de alinea hierboven dus als
> historie en niet als de huidige stand.** Sinds `recalibrate.observations()` op de
> ongeselecteerde waarnemingen uit `data/calibration.jsonl` fit in plaats van op picks + shadow,
> staat de fit op **`a=1.030, b=0.019`** (gemeten 23 sep 2026 op 2346 afgerekende gevallen): het
> ruwe model zei gemiddeld 33,3% en het gebeurde 33,3%. Die fit **verhoogt** een kans over vrijwel
> de hele speelbare band — +0,2 pp op 40%, +0,5 pp op 50%, +0,9 pp op 70%, +1,0 pp op 80% — en
> verlaagt alleen onder ongeveer 35%. "Herijkt haalt de drempel, dus ruw ook" is daarmee **niet
> langer automatisch waar**: een selectie boven 35% kan de herijkte lat halen en de ruwe net niet.
> Dat is precies het geval waarvoor `bet_beide` is gebouwd, dus er hoeft niets aan de code te
> veranderen — maar vertrouw de redenering niet meer, vertrouw de vlag. En let op de omvang
> voordat iemand hier een conclusie op bouwt: het gaat om tienden van procentpunten, waar de oude
> fit er tien hele afhaalde.

**De ruwe lijst is een meting en geen tip.** Lees haar met §1g ernaast: daar is op 552 afgerekende
gevallen gemeten dat er géén drempel op de herijkte edge bestaat die geld oplevert, en dat het
rendement het **slechtst** is bij de hoogste geclaimde edge. De ongecorrigeerde edge is precies de
grootheid waarvan dat is gemeten. De lijst laat dus zien wat de routine zónder correctie zou
hebben gespeeld — niet wat ze aanraadt.

**En daarom wordt die lijst afgerekend.** Elke selectie die alle acht poorten haalt op de ruwe kans
maar niet op de herijkte, gaat als schaduwpick naar `data/shadow.jsonl` met
`failed_gate = "herijking"` en wordt daar net zo afgewikkeld als elke andere kandidaat (§6d). Drie
dingen die daarbij vastliggen:

1. **Op de ruwe schaal geboekt.** De rij toetst de hypothese *"het ongecorrigeerde model had
   gelijk"*, dus `my_prob` en `edge_pp` zijn daar de **ruwe** getallen. De herijkte kans erin
   zetten zou de correctie tegen zichzelf laten getuigen: dat is juist het model dat zegt "niet
   spelen", en dan meet de kalibratieregel van §6d niets meer. De herijkte waarden staan ernaast
   in `my_prob_herijkt` en `edge_pp_herijkt`.
2. **Eén rij per wedstrijd.** Een `near_miss` die zelf op `herijking` sneuvelde wordt overgeslagen,
   want het blok `zonder_herijking` beschrijft die wedstrijd al. Zonder die uitzondering krijgt
   één wedstrijd twee rijen in dezelfde categorie en telt haar opbrengst dubbel — dezelfde fout
   die §1e bij poort 8 benoemt.
3. **`robustness_check` draait nu op beide schalen.** Tot 6 sep werd poort 6 alleen bepaald als de
   herijkte edge de drempel haalde. Voor een kandidaat die ruw wél en herijkt niet door de
   edge-poort komt was poort 6 dus nooit geëvalueerd, en dan is "zou dit zonder de correctie een
   bet zijn geweest" niet te beantwoorden maar alleen te raden. Eén aanroep bedient beide schalen:
   het `(shrink, rho)`-grid varieert alleen `analyze_match` en weet van de herijking niets af.

Over enkele weken staat er onder `shadow.py stats` dus een regel **"viel af op: herijking"** met
een eigen hit rate en ROI. Is die structureel negatief, dan bespaart de correctie geld en blijft ze
staan. Is hij structureel positief, dan houdt ze winnende bets tegen en hoort ze herzien. Dat is
dezelfde route waarlangs poort 5 en poort 8 worden beoordeeld, en dezelfde waarschuwing geldt:
onder ~30 afgewikkelde gevallen is elk verschil ruis (§6d) — niet lezen vóór die tijd, en zeker
niet op één dag een drempel aanpassen.

### Marktbalans — verplicht, elke run (toegevoegd 29 aug 2026)

Zet onder de topselectie een tabel met **welke markten er te koop waren en wat eruit kwam**:

| Markt | Competities met prijzen | Selecties doorgerekend | Bets |
|---|---|---|---|
| 1X2 | 11 van 11 (gratis) | 33 | … |
| Asian Handicap · DNB · Double Chance | … | … | … |
| Over/Under | … | … | … |
| BTTS | 0 — niet opgevraagd | 0 | 0 |

Reden: op 29 aug 2026 kwamen 12 van de 14 bets uit één markt, en de gebruiker las dat — terecht —
als een eenzijdige analyse. Het was geen analyse maar inkoop: `Over/Under` was in negen van de elf
competities de enige betaalde markt. **Zonder deze tabel is dat verschil van buitenaf niet te
zien**, want het runrapport toont alleen wat eruit kwam. Twee bets uit één markt op een dag dat
alleen die markt te koop was, is iets heel anders dan twee bets uit één markt op een dag dat alle
zes meededen.

Dit is een rapportageplicht, geen quotum. Als alle zes markten meedingen en er komt toch een
eenzijdige lijst uit, dan is dat de uitkomst — bets forceren om een verdeling te halen is precies
wat §1 verbiedt.

### "Net niet" — verplicht, ook (juist) bij nul bets

Elke afgewezen kandidaat die een echte edge liet zien, krijgt een regel met **het cijfer per poort**.
Niet alleen de poort die hem afwees: alle drie de getallen, zodat zichtbaar is of het één poort was
of een breed tekort.

| Kolom | Wat erin staat |
|---|---|
| xG-model | `edge_pp` uit `analyze_match`, mét de vroeg-seizoenscorrectie |
| 2e methode | `edge_pp` uit `analyze_match_from_splits` |
| zwakste stand | `min_edge` uit `robustness_check` — het laagste punt van het (shrink, rho)-grid |
| valt af op | `edge` / `robuustheid` / `tweede_methode` / `odds` / `data` |

Leg die cijfers vast in `data/run-state/` onder de wedstrijd, als `near_miss`:

```json
{"match": "Silkeborg – OB Odense", "tier": "FULL", "bet": false,
 "near_miss": {"market": "1X2 — OB Odense wint", "odds": 2.58,
               "edge_xg": 7.29, "edge_split": 0.54, "edge_robust_min": 5.65,
               "failed_gate": "tweede_methode"}}
```

`scripts/report.py` rendert daar de sectie "Net niet" van het dagrapport uit. **Typ die tabel niet
over in het prosebestand** — dan lopen de twee rapporten van dezelfde run uiteen, en dat is precies
de fout die `report.py` moest wegnemen.

Waarom dit moet (verzoek van de gebruiker, 10 aug 2026): een run met nul bets leest anders als "er
was niets", terwijl het verschil tussen *geen enkele kandidaat* en *drie kandidaten die op een haar
afvielen* precies is wat je over meerdere dagen wilt kunnen zien.

**En "verplicht ook bij nul bets" betekent dat de sectie ook bij nul kandidaten op de pagina
staat** (aangescherpt 19 nov 2026, op aanwijzing van de gebruiker). `render_near_misses` gaf tot
die datum bij nul rijen een lege string terug, waarmee de hele sectie van het dagrapport viel —
precies de twee gevallen die deze regel wil onderscheiden zagen er dus identiek uit, namelijk als
stilte. Bij nul kandidaten hoort er een uitgeschreven lege stand te staan die zegt wat er normaal
in deze sectie staat en waarom hij vandaag leeg is. `report.py selftest` pint dat vast, voor deze
sectie én voor de rangschikking van §5 hierboven. Het is ook de enige manier om te
merken dat één poort structureel alles wegvangt: valt er een week lang alles af op `tweede_methode`,
dan is de vraag of de twee methodes systematisch uiteenlopen — en dat is een bevinding, geen ruis.
Neem dezelfde tabel op in het markdown-runrapport onder de topselectie.

### Aftraptijden

Rapporteer in **NL-tijd**. Let op de tijdzone van de bron: Britse sites (Sporting Life, Oddschecker,
BBC) geven doorgaans UK-tijd, wat in de zomer NL −1 uur is. Labelt een bron de tijdzone niet
expliciet, dan reken je om, **zeg je dat je hebt omgerekend**, en controleer je één aftraptijd tegen
een tweede bron als sanity-check. Een aftraptijd die er een uur naast zit maakt de hele bet
onbruikbaar.

### Odds

Noteer het tijdstip van uitlezen — odds bewegen. Geef beste prijs + bookmaker als die te bepalen
is; anders "target minimum odds ≥ …". Een geaggregeerde beste prijs zonder herleidbare
bookmaker: noteer de aggregator als bron en zeg dat de bookmaker niet herleidbaar was.

**Is de beste prijs van een beurs** (Betfair, Matchbook, Smarkets, Betdaq), zeg dat er dan bij en
noem beide getallen: de genoteerde koers en de koers na commissie. `edge_pp` en `selection_score`
rekenen met de koers ná commissie (`oddsapi.net_price`); de gebruiker ziet op de site de koers
ervóór, en zonder die twee naast elkaar klopt het rapport niet met wat hij op zijn scherm heeft.
Zo bijvoorbeeld: *"Betfair 3.55 (na 2% commissie 3.50)"*.

### Onderaan, letterlijk

> Beslissingsondersteuning, geen winnend systeem. Na de bookmakermarge is de verwachtingswaarde negatief.

---

## 6. Vastleggen in de repo

### 6a. Waar je naartoe pusht: `main`

Stage -2 ruimt aan het begin van de run op wat al uiteen is gelopen. Deze paragraaf zorgt dat er
niets nieuws bij komt: **je pusht naar `main`.** Niet naar de branch die de omgeving je deze sessie
heeft toegewezen — die naam is elke run anders, en dat is precies hoe de waaier aan takken ontstaat
die Stage -2 moet opruimen.

```bash
git push origin HEAD:main
```

Drie dingen om te weten:

- **Toestemming.** Een sessie weigert standaard naar een andere branch te pushen dan de toegewezen.
  Beide scheduler-teksten geven daarom expliciet toestemming om naar `main` te pushen. Ontbreekt die
  toestemming in de prompt waarmee je draait, push dan naar je eigen branch, **meld bovenaan het
  runrapport en in de notificatie dat de run niet op `main` staat**, en vraag om de scheduler-tekst
  bij te werken. Dan weet de volgende run dat er iets te mergen valt.
- **Botsing.** Wordt de push geweigerd omdat `main` intussen is opgeschoven (de andere run was je
  voor), fetch dan opnieuw, merge volgens de conflictregels van Stage -2, en push nog een keer.
  Forceer nooit: aan de andere kant hangt een echte run met echte picks. Dit is geen randgeval — het
  gebeurde op 10 aug 2026 al bij de eerste poging, omdat de twee runs elkaar overlapten.
- **Tussentijds.** Het voortgangsbestand na elke afgeronde competitie (Stage -1) push je ook naar
  `main`. Wacht daar niet mee tot het eind: de container wordt weggegooid zodra de sessie stopt.

### 6b. Wat je vastlegt

Elke run, ook een run met nul bets:

1. **Runrapport** → `runs/YYYY-MM-DD-run-<a|b>.md` (zie `runs/TEMPLATE.md`).
2. **Picks** → append één JSON-regel per gepubliceerde bet aan `data/picks.jsonl`
   (schema: `schema/pick.schema.json`; valideer met `scripts/ledger.py validate`).
3. **Bronstatus** → werk `data/source-health.json` bij met wat je deze run gemeten hebt.
4. **Afwikkeling** → uitkomsten van Stage 0 verwerkt in `data/picks.jsonl`.
5. **Schaduwlogboek** → `python3 scripts/shadow.py collect --date <datum> --run <a|b>`, en de
   schaduwpicks van vorige runs afwikkelen (zie 6d).
5c. **Kalibratielogboek** → een `calibration`-blok per doorgerekende wedstrijd in
   `data/run-state/`, en daarna **twee** commando's, in deze volgorde:

   ```bash
   python3 scripts/calibration.py collect --run <a|b> --date <datum>
   python3 scripts/calibration.py settle        # VERPLICHT — zie de waarschuwing hieronder
   ```

   Zie 6e; neem `calibration.py stats` op in het runrapport.

   **`settle` is hier op 30 september 2026 bijgeschreven, en het ontbreken ervan heeft elf dagen
   stil schade gedaan.** Tot die datum eiste deze regel alleen `collect` — anders dan 5d, waar
   `ctxlog.py settle` er vanaf het begin bij staat. Gevolg: `calibration.py settle` is van
   18 t/m 29 september door geen enkele run gedraaid, en 1023 van de 1077 waarnemingen van
   19 t/m 29 september stonden onafgewikkeld. `recalibrate.load_fit()` leest sinds 20 september
   uit ditzelfde logboek (zie de docstring van `recalibrate.observations`), dus de herijking van
   §1g rekende elf dagen door op `fitted_through = 2026-09-18`.

   **Waarom dat niet opviel, en waarom deze regel daarom expliciet moet zijn.** Een niet
   afgewikkeld logboek geeft geen foutmelding: `load_fit()` levert gewoon een geldige fit op de
   laatste stand die hij heeft, elke run past hem netjes toe en schrijft netjes op dát hij is
   toegepast. Dat is dezelfde stille faalstand als het Serie B-id (`idcheck.py`) en als
   `settled_note` op 27 september — een stap die overgeslagen kan worden zonder dat iets klaagt.
   Draai `settle` dus élke run, ook een run met nul bets: het logboek van gisteren wordt door de
   run van vandaag afgewikkeld, precies zoals Stage 0 dat voor de picks doet.

   **Controleer het aan één getal.** `recalibrate.load_fit().fitted_through` hoort op de vorige
   rundag te staan of daarna. Staat er een oudere datum, dan is `settle` blijven liggen. Neem dat
   getal op in het runrapport onder "Stand van het logboek", zodat het niet nog eens elf dagen kan
   wegvallen.
5d. **Contextlogboek** → `python3 scripts/ctxlog.py collect --run <a|b> --date <datum>`, gevolgd
   door `ctxlog.py settle`. Dit vraagt om een contextblok bij **elke** wedstrijd waarvoor de context
   is opgehaald, dus ook bij de duels die `MAX_DEEP_ANALYSES` heeft afgekapt. Zie §1c; neem
   `ctxlog.py stats` op in het runrapport.
5f. **Margelogboek** → `python3 scripts/margins.py stats`, en zodra er genoeg dagen zijn ook
   `--since 2026-09-20`. Zie 6f; neem beide op in het runrapport. Dit is de enige controle die
   ziet of het scoregrid de vórm van een uitslag goed heeft en niet alleen de winnaar, en het is
   de reden dat handicapbets op de underdog met argwaan gelezen moeten worden.

   **De eindstand wordt sinds 2 dec 2026 weggeschreven in plaats van elke run opnieuw
   opgehaald, en dat hoef je niet apart aan te roepen.** Deze drie controles — `stats`,
   `goalbias` en `gridfit.py measure` — haalden de eindstand van élke oude wedstrijd elke run
   opnieuw op via `settling.DayIndex` → Fotmob. Op 2 december liep dat stuk: Fotmob gaf HTTP 401
   en alle drie meldden **nul** duels waar ze de dag ervoor nog over 2712 rekenden, met als enige
   toelichting "2834 wedstrijd(en) zonder bruikbare eindstand overgeslagen". Er was niets
   verloren; de uitslagen stonden alleen nergens. `calibration.py settle` doet het andersom
   (`won` gaat naar `data/calibration.jsonl`) en bleef daarom wél leesbaar — dat verschil is de
   hele bevinding. `margins.attach_results` schrijft nu wat het vindt weg als `eindstand` naast
   de lambdas in `data/run-state/`, alleen aanvullend en nooit overschrijvend, en gebruikt die
   stand daarna zonder verzoek. Controleer het met `python3 scripts/margins.py selftest` (zes
   controles, geen netwerk).

   **Twee dingen om te weten bij het lezen van de reeks.** De reparatie haalt geen uitslag van
   vóór 2 december terug: een stand die nooit is weggeschreven en niet meer op te halen is,
   blijft weg. En `attach_results` probeert sinds diezelfde dag **drie** daglijsten in plaats van
   één — de rundag, de dag erna, de dag ervoor — dezelfde volgorde als `settling._days_to_try` en
   `calibration.py settle` sinds 3 okt 2026. Dat repareert dezelfde lek in een tweede script: 84
   van de 2834 duels met een lambdapaar (69 MLS, 15 Série A) hebben een `kickoff_utc` op een
   andere kalenderdag dan de rundag en waren met één daglijst onvindbaar. **De reeks groeit
   daardoor met maximaal die 84 duels zodra de bron weer antwoordt; dat is een gat dat dichtgaat
   en geen drift — noem het in het runrapport van de eerste run die het ziet.**
5g. **Doelpuntenlogboek** → `python3 scripts/margins.py goalbias`, **elke run**, en neem de
   uitvoer op in het runrapport naast 5f. Toegevoegd 11 okt 2026 op verzoek van de gebruiker; zie
   6g voor de meting die eronder ligt. Dit is de enige controle die de doelpuntenkant **per
   gespeelde kant** uitsplitst, en dat onderscheid is precies wat 5f niet maakt: `stats` meet de
   hele populatie en ziet daardoor niets, terwijl de Under-kant van de picks er meetbaar naast
   zit. Lees de twee regels nooit als één getal — de bovenste meet het model, de onderste de
   selectie.
5i. **Voorbeschouwingsblok** → `preview.match_block(...)` per GEPUBLICEERDE bet in
   `data/run-state/` onder `voorbeschouwing`: onderlinge historie met uitslagen, Fotmob's
   waarnemingen per ploeg, topspelers, weer en het weekoverzicht vóór en ná de rundag (met de
   Europese duels apart). Draai dit **na** `toplist.py` — pas dan is bekend wélke duels een bet
   zijn. Zie §6c, "Elke gepubliceerde bet krijgt een VOORBESCHOUWING". Geen credits.
5j. **Stijlcontrole op het prosebestand** → `python3 scripts/prosecheck.py --date <datum>
   --run <a|b|c>`, **elke run, ook bij nul bets** (gewijzigd 12 dec 2026). Zie §6c, "Minder
   tekst" en "Geen tussenkopjes en minder AI-tells"; neem de uitvoer op in het runrapport onder
   de topselectie. Dit is een **hulpmiddel en geen poort** — anders dan `progress.py verify`
   houdt het niets tegen, want het kan geen sjabloon zien dat met andere woorden is geschreven,
   en het kan niet zien of een korte tekst ook een leesbare tekst is.

   **Hier stond tot 12 dec 2026 "elke run met minstens één bet" en "bij nul bets valt er niets
   te meten", en dat was onwaar.** Het script las alleen `bets[*].why`, dus onder de meetstand —
   waar er per ontwerp nooit bets zijn — meette het nooit iets en gaf het afsluitcode 0 terug
   over een prosebestand van 3843 woorden. De verhalende secties (`verdict`, `settled_note`,
   `coverage_notes`, `finding`, `next_best`, `todo`, `sources`) vallen sindsdien onder
   `prosecheck.SECTIE_NORM` en worden **altijd** gemeten.

5h. **Marktvormlogboek** → een `marktvorm`-blok per doorgerekende wedstrijd in
   `data/run-state/`, via `marketform.match_block(...)`. Zie §4, "Hoe vaak ging deze markt eerder
   op?". `report.py` rendert het zelf onder elke bet; het hoeft dus niet in de prose, maar de
   `why`-tekst moet de telling wél noemen zodra ze de bet **tegenspreekt**. Geen extra verzoek en
   geen credit: de uitslagen zitten in de competitierespons die de run toch al ophaalt.
5e. **De dagelijkse top-N, twee keer** → `python3 scripts/toplist.py --run <a|b> --date <datum>`.
   Zie §5a. Neem beide lijsten op in het runrapport; op de HTML-pagina zet `report.py` ze er zelf
   in. Draai dit **na** `shadow.py collect`, zodat de regels die alleen op de herijking sneuvelden
   al in het logboek staan.
5b. **Marktdekking aantonen** → noteer bij elke geanalyseerde wedstrijd in `data/run-state/` een
   `markets_checked` met de markten die je werkelijk hebt doorgerekend, en draai daarna:

   ```bash
   python3 scripts/progress.py verify --run <a|b> --date YYYY-MM-DD
   ```

   Dit moet groen zijn vóór de commit. Namen: `1X2`, `DC`, `DNB`, `AH`, `OU`, `BTTS`. Een markt
   waarvoor geen odds te vinden waren telt óók als bekeken — noteer hem dan met de reden erbij
   (`"AH": "geen spreads bij The Odds API voor deze competitie"`), niet als gat. Wedstrijden met
   `tier = NONE` worden overgeslagen; daar valt geen markt door te rekenen.

   Waarom dit een aparte stap is: §1 schreef "ga alle markten langs" al vanaf het begin voor, en
   een week lang gebeurde het niet — 11 van de eerste 15 picks waren een 1X2, nul een handicap.
   Dat bleef onopgemerkt omdat er nergens werd vastgelegd wát er per wedstrijd was bekeken, alleen
   wát eruit kwam. Een regel die niemand kan nalopen is een voornemen, geen regel. Dit is met opzet
   een controle op de administratie en niet op de uitkomst: nul bets is een geldige uitkomst, een
   wedstrijd waarbij vier markten niet eens zijn opgezocht niet.
6. **Commit en push** naar `main` (zie 6a: `git push origin HEAD:main`). Zonder push is de run
   verdwenen zodra de container wordt opgeruimd.
7. **Voortgangsbestand afsluiten** — `scripts/progress.py`: `mark_completed(state)` + `save(state)`,
   en nog een keer committen/pushen (zie Stage -1). Zonder deze stap denkt een latere aanroep
   diezelfde dag dat de run nog loopt.

### 6d. Het schaduwlogboek — wat de poorten hebben tegengehouden

`picks.jsonl` bevat alleen wat er wél doorheen kwam. Daaruit is per definitie niet af te lezen of
een poort je geld bespaart of alleen bets: de afgewezen kandidaten verdwenen tot 11 aug 2026
spoorloos. `data/shadow.jsonl` sluit dat gat — elke `near_miss` uit `data/run-state/` wordt daar
een schaduwpick en wordt daarna net zo afgerekend als een echte.

Twee handelingen per run, allebei verplicht:

```bash
# 1. de kandidaten van vandaag erin (leest data/run-state/, doet niets bij nul kandidaten)
python3 scripts/shadow.py collect --date YYYY-MM-DD --run <a|b>

# 2. de schaduwpicks van eerdere runs afwikkelen, net als Stage 0 voor echte picks
python3 scripts/shadow.py open
python3 scripts/shadow.py settle <id> won|lost|void --score 2-1
```

**Reken 1X2, Double Chance, Draw No Bet, O/U en BTTS af op de stand na 90 minuten** (reguliere tijd
**plus blessuretijd**), nooit op de eindstand na verlenging of strafschoppen. Om elk misverstand weg
te nemen: een doelpunt in de 90+4' telt gewoon mee — blessuretijd is onderdeel van de reguliere
speeltijd. Alleen verlenging (91–120') en strafschoppen tellen niet mee. Bij bekerduels en
Europese voorrondes zijn dat verschillende getallen, en `status.scoreStr` van Fotmob geeft de
**eind**stand — dus inclusief verlenging. Zoek bij een knock-outduel de doelpuntminuten op en tel
zelf tot 90'. Dit is geen theoretisch punt: op 12 aug 2026 wikkelde Run B Bodø/Glimt – Union
St.Gilloise af op 3–2 en zette de gelijkspelpick op `lost`, terwijl het na 90 minuten 2–2 stond en
die pick dus **gewonnen** was. Die ene regel verschoof de ROI van poort `tweede_methode` met 81
procentpunt (−33.8% → +47.0% over zes gevallen) en keerde de conclusie eronder om. Bij de kleine
aantallen waar 6d over gaat, weegt één verkeerd afgerekende regel zwaarder dan alles wat de poort
werkelijk doet.

Neem `python3 scripts/shadow.py stats` op in het runrapport, náást `ledger.py stats`. De
uitsplitsing per `failed_gate` is het punt: staat één poort structureel op een positieve ROI, dan
houdt die poort winnende bets tegen en hoort hij ruimer; is de ROI structureel negatief, dan doet
hij zijn werk en blijft hij zoals hij is.

**Lees dit niet te vroeg.** Bij minder dan ~30 afgewikkelde schaduwpicks per poort is elk verschil
ruis — de eerste meting op 11 aug 2026 stond op 5 afgewikkelde kandidaten en zei dus niets. Kijk
naar de richting over weken, niet naar het getal van vandaag, en pas geen enkele drempel aan op
basis van één dag. Dat laatste zou dezelfde fout zijn als waarmee de oude poort 5 werd ingevoerd:
één anekdote tot regel verheffen.

Draai daarna `python3 scripts/ledger.py stats` **en `python3 scripts/recalibrate.py show`** en
neem hit rate, ROI, Brier score en de stand van de herijking (§1g) op in het runrapport. Die laatste
is elke run een ander getal — hij loopt mee met het logboek — en zonder hem is niet na te gaan met
welke correctie een pick van die dag is gepubliceerd. Dit is de enige manier waarop "gaat het goed of niet" een antwoord met een getal krijgt.

### 6e. Het kalibratielogboek — zit het model systematisch scheef?

`ledger.py` meet of de bets winnen en `shadow.py` of de poorten iets tegenhouden. Geen van beide
beantwoordt de vraag daaronder: **staat `my_prob` als schatter systematisch scheef, en waar?**

Op 22 aug 2026 bleek dat te kunnen. Run A publiceerde die dag dertien bets, en nameten liet zien dat
het niet dertien vondsten waren maar grotendeels één afwijking: over de dertig doorgerekende duels lag
het model **+4.19 pp boven** de de-vigde marktkans op uitkomsten die de markt onder de 25% zet, en
**−6.67 pp eronder** bij favorieten. Tien van de dertien bets lagen daardoor in dezelfde hoek.

De uitsplitsing wees bovendien een andere oorzaak aan dan verwacht. Niet `shrink`:

| | longshots (<25%) | favorieten (>50%) |
|---|---|---|
| `analyze_match` bij `shrink = 1.0` | **+0.47 pp** | **+0.55 pp** |
| `analyze_match_from_splits` | **+5.75 pp** | **−9.87 pp** |

De xG-methode is vlak; de afwijking komt vrijwel volledig uit de splitsmethode. En dat is
rekenkundig: `analyze_match` **vermenigvuldigt** sterkteverhoudingen, terwijl
`analyze_match_from_splits` twee doelpuntgemiddelden **optelt en door twee deelt**. Middelen trekt
naar het midden — gemeten gebruikte de splitsmethode 62% van de spreiding in verwacht doelsaldo van
de xG-methode. Dat slijt dus niet naarmate het seizoen vordert; het is geen vroeg-seizoenseffect.

Omdat `my_prob` het **ongewogen gemiddelde** van die twee is, komt de helft van elke gepubliceerde
kans uit een structureel samengedrukte schatter. Dat is een reden om te meten, nog niet om te
verbouwen — één dag is geen bevinding (§6d). Daarom, **elke run**:

```bash
python3 scripts/calibration.py collect --run <a|b> --date YYYY-MM-DD
python3 scripts/calibration.py stats
```

Leg daarvoor per doorgerekende wedstrijd een `calibration`-blok in `data/run-state/` vast, met de
**de-vigde** marktkans en de modelkansen voor de drie 1X2-uitkomsten:

```json
"calibration": {
  "market":        [0.45, 0.27, 0.28],
  "p_xg":          [0.41, 0.28, 0.31],
  "p_xg_noshrink": [0.43, 0.28, 0.29],
  "p_xg_shrink08": [0.41, 0.28, 0.31],
  "p_split":       [0.38, 0.29, 0.33],
  "p_xg_understat":[0.42, 0.28, 0.30]
}
```

`scripts/calibration.devig(odds)` doet het wegdelen. 1X2 is met opzet de meetmarkt: die is via
BetExplorer elke run gratis en voor vrijwel elke wedstrijd beschikbaar, en de drie uitkomsten
sommeren tot 1. `p_xg_noshrink` is één extra `analyze_match(..., shrink=1.0)` per wedstrijd en kost
dus vrijwel niets — zonder dat veld is het aandeel van `shrink` niet te scheiden van dat van de
splitsmethode.

**Sinds 19 sep 2026 staat `DEFAULT_SHRINK` op 1.00, dus `p_xg` en `p_xg_noshrink` zijn voortaan
hetzelfde getal.** Leg daarom vanaf die datum óók **`p_xg_shrink08`** vast: één extra aanroep met
`shrink=model.LEGACY_SHRINK`. Zonder dat veld vergelijkt `calibration.py stats` de shrink-arm met
zichzelf en drukt hij stilzwijgend +0.00 pp af — precies het soort stille administratiefout dat
§6b-5b moest wegnemen. De reeks van vóór die datum blijft ongewijzigd leesbaar: daar wás `p_xg`
de 0.8-arm, en `calibration.py` kiest de juiste arm op de datum. Neem de uitvoer van `stats` op in het runrapport, naast `ledger.py stats` en
`shadow.py stats`.

**Lees dit net zo voorzichtig als 6d, en lees het als diagnose.** Onder ~150 waarnemingen in de
longshotbak (ruwweg vijf volle rundagen) is een paar procentpunt ruis.

**Dit blok is géén correctiefactor.** Zie de ingetrokken instructie in §1d: de afwijking die hier
gemeten wordt is er een ten opzichte van de **markt**, en die van `my_prob` aftrekken maakt je
kansschatting een afgeleide van de odds (§2). Waar dit blok wél voor is: uitzoeken wélke rekenstap
de scheefstand veroorzaakt. Dat heeft het ook opgeleverd — de xG-methode is vlak, de splitsmethode
niet (§1d) — en dat is een bevinding waar je iets aan kunt repareren zonder de markt binnen te
halen. Wil je weten of je geclaimde edge te ruim is, meet dan tegen **uitkomsten**: dat is wat de
drempelverhoging van 31 aug in §0 doet.

Wat hier nog openstaat: de splitsmethode is sinds 23 aug multiplicatief en op het
competitiegemiddelde genormaliseerd (§1d) maar nog steeds de scheefste van de twee.

### De `shrink`-vraag: op 19 september 2026 omgedraaid, en nu op uitkomsten

**`shrink` staat sinds 19 sep 2026 op 1.00 — géén regressie naar het competitiegemiddelde.**

De aanleiding was een waarneming van de gebruiker, niet van de routine: *"het zijn weer allemaal
underdog bets in de schaduwlijst, kun je niet op een andere manier naar de wedstrijden kijken?"*
Vier andere verklaringen zijn eerst getoetst op de 453 afgewikkelde schaduwkandidaten, en alle
vier gaven **niets** — geen enkele daarvan scheidt winnaars van verliezers:

| Alternatieve manier van kijken | Uitkomst |
|---|---|
| straf de oneenigheid tussen de twee methodes af (`\|edge_xg − edge_split\|`) | vlak: −9,1% / −5,2% / −16,0% / −5,9% / −7,8% over vijf bakken |
| rangschik op `min(edge_xg, edge_split)` in plaats van op het gemiddelde | niet-monotoon; de bak onder nul doet het het bést |
| rangschik op `edge_robust_min` (de zwakste stand van het grid) | idem, niet-monotoon |
| verlaag `MAX_ODDS` / zet een vloer onder de marktkans van de selectie | verdwijnt op de juiste populatie: n=23 boven 3.50, z=−1,07, teken draait om uit-steekproef |
| kies een ander soort markt (1X2 / push-beschermd / doelpunten) | vlak: −11,1% / −12,1% / −9,0% |

Die laatste twee zijn het vermelden waard omdat ze er eerst wél uitzagen. Over **álle** afgewikkelde
kandidaten leek een koersgrens van 3.50 twintig procentpunt rendement te schelen — maar die groep
bestaat grotendeels uit kandidaten die al door een ándere poort waren tegengehouden. Meet je alleen
de groep die alle kwaliteitspoorten haalde (de gepubliceerde picks plus wat alleen op de herijking
of de underdog-regel sneuvelde, n=286), dan blijft er niets van over. **Dat is de fout waar §6d voor
waarschuwt, in zijn zuiverste vorm: een sterk ogend verband dat alleen bestaat doordat je de
verkeerde populatie neemt.** Noteer hem, want hij is makkelijk opnieuw te maken.

Wat er wél uitkwam, is de rekenstap die deze paragraaf al sinds 22 augustus aanwees. Het
kalibratielogboek bewaart per doorgerekende wedstrijd zowel `p_xg` (standaard-shrink) als
`p_xg_noshrink` (1.00); door daar de **werkelijke uitslag** naast te leggen — 782 wedstrijden over
29 rundagen — is de vraag voor het eerst op uitkomsten te beantwoorden in plaats van tegen de markt:

| marktbak | n | werkelijk | `shrink` 0.8 | `shrink` 1.0 |
|---|---|---|---|---|
| < 15% | 145 | 5,5% | 15,7% | **12,9%** |
| 15–25% | 552 | 20,8% | 23,3% | **21,8%** |
| 25–35% | 823 | 28,7% | 28,7% | 28,3% |
| 35–50% | 478 | 40,0% | **41,5%** | 42,2% |
| 50–65% | 248 | 58,9% | 52,9% | **55,9%** |
| ≥ 65% | 100 | 86,0% | 64,9% | **69,8%** |

Gewogen gemiddelde kalibratiefout **3,08 pp → 2,28 pp**. De scheefstand op longshots zakt van
+4,11 naar +2,34 pp en die op favorieten van −10,32 naar −6,81 pp. Dat is precies de compressie
die de mindere ploeg te sterk maakt, en ze wordt ongeveer gehalveerd. De marktkans bepaalt hier
alleen de **bak** — er wordt niets op de markt afgeregeld (§2).

**Twee cijfers die er eerlijk bij horen.** De tekentoets is hard: `shrink=1.0` is beter in 436 van
de 782 duels, **z = +3,22**, en het teken houdt stand in beide helften van de periode (z = +3,17 en
+1,49) en op beide datatiers. De gepaarde Brier-toets is dat níet: +0,00234 met **t = +1,44**.
`shrink=1.0` wint dus váker, maar als 0.8 wint, wint hij grōter. Lees dit daarom als een
**kalibratieverbetering** en niet als een sprong in nauwkeurigheid.

**Waarom dit de backtest van 3 sep niet tegenspreekt.** Die mat `shrink=0.8` als beter over álle
duels in vijf grote competities in één seizoen, op gemiddelde Brier (zie `blend_seasons`, §4). Deze
routine rekent iets anders door: 21 competities, veel omgerekende promovendi en degradanten, vroeg
seizoen, en ze kiest juist de staart waar ze het verst van de markt af zit. Een parameter kan
gemiddeld beter zijn en in de staart slechter. Die backtest is dus **niet ingetrokken** — hij meet
een andere populatie en een andere grootheid. En omdat `shrink` nooit op deze 782 wedstrijden is
gefit, is dit voor die keuze een echte uit-steekproefmeting.

Narekenen: `PYTHONPATH=. python3 tmp-run/shrink_outcome_test.py`.

**Wat dit niet is.** Geen aanleiding om de drempel te verlagen (§1g heeft dat op 552 gevallen
nagerekend en er is geen drempel die geld oplevert), en geen belofte van winst. Op de wedstrijden
van 19 sep zelf leverde `shrink=1.0` **eveneens nul bets** op — de kop van de ranglijst kantelt
wel: de vijf hoogste ruwe edges gingen van vijf keer de underdog naar drie keer de favoriet of een
markt zonder kant. Wat je moet volgen: of de herijking van §1g met deze invoer mee beweegt. Haar
fit komt uit een logboek dat onder `shrink=0.8` is opgebouwd, dus de eerste weken corrigeert ze
een scheefstand die er deels al uit is. Dat is de **veilige** kant op — het levert minder bets op,
niet meer — maar het is wel een reden om `recalibrate.py show` de komende runs te volgen.

**De oude alinea, voor de volledigheid.** Hier stond tot 3 sep dat `shrink` "hard op 0.8 staat
zonder afloopmechanisme terwijl de docstring hem met vroeg seizoen verantwoordt". Dat vermoeden —
hij zou met het seizoen moeten aflopen — is in de backtest bij `blend_seasons` nagemeten en klopt
niet. Er hoeft dus geen afloopmechanisme te komen; wat er moest gebeuren was iets anders en is op
3 sep gedaan (de cijfers waarop hij werd toegepast kwamen tot die datum uitsluitend uit het vorige
seizoen), en nu op 19 sep het niveau zelf.

Let ten slotte op wat poort 6 hier **niet** doet: het `(shrink, rho)`-grid van `robustness_check`
varieert alleen `analyze_match` — precies de methode die vlak blijkt. "Deze bet overleeft het hele
grid" zegt dus niets over de methode die de afwijking veroorzaakt.

### 6f. Het margelogboek — klopt de vórm van de uitslag, en niet alleen wie er wint?

```bash
python3 scripts/margins.py stats
python3 scripts/margins.py stats --since 2026-09-20     # alleen lambdas van ná de shrink-overstap
```

`calibration.py` meet of `my_prob` scheef staat op de 1X2-uitkomsten, `ledger.py` en `shadow.py`
meten of de bets winnen. Geen van drieën ziet wat er op 19 sep 2026 boven water kwam toen de
gebruiker vroeg waarom de routine handicapbets op de underdog bleef voorstellen — `Sevilla +2.5`
tegen Barcelona, `Union +3.5` tegen Bayern (dat 7–0 werd):

> *"Ik heb het idee dat je rekenmodel nog te simpel is: niet wat valt er te halen uit alle markten
> rondom zo'n wedstrijd, maar gewoon 'de historische kans op een monsterscore is laag'."*

Dat is nagerekend over **671 wedstrijden** met een opgeslagen lambdapaar en een uitslag, en het
klopt:

| duels met een duidelijke favoriet (λ-ratio ≥ 1.8, n=155) | voorspeld | werkelijk | |
|---|---|---|---|
| favoriet wint | 65,5% | 73,5% | **+8,0 pp** |
| favoriet wint met 2 of meer | 43,3% | 52,3% | **+9,0 pp** |
| favoriet wint met 4 of meer | 11,6% | 17,4% | **+5,8 pp** |
| underdog wint of speelt gelijk | 34,5% | 26,5% | **−8,0 pp** |

**Het totaal aantal doelpunten klopt wél** (0–1 doelpunt 19,8% tegen 19,5%; 6 of meer 9,7% tegen
8,2%). Het model weet dus prima hóéveel er gescoord wordt; het weet niet hoe scheef die doelpunten
verdeeld raken zodra één ploeg veel sterker is. De oorzaak is de aanname in `score_grid`: twee
**onafhankelijke** Poisson-verdelingen, met een Dixon-Coles-correctie die alleen de lage standen
bijstelt. Onafhankelijkheid kent geen wedstrijdverloop waarin de mindere ploeg wordt vastgezet.

Daar komt de handicap op de underdog vandaan, en het is geen oordeel over Sevilla of Union maar een
eigenschap van het grid: bij Sevilla – Barcelona stond de modelkans op `+2.5` op 77,6% tegen 58,5%
bij de markt, en dát hele verschil zit in de staart van de margeverdeling.

**Er is op 19 sep géén tweede correctie bovenop gezet, en dat is een bewuste keuze.** De
shrink-wijziging van diezelfde dag (§6e) verbreedt het lambdaverschil met mediaan factor 1,15 en
sluit daarmee op zichzelf al ongeveer tweederde van het gat bij "wint met 3 of meer" en veertig
procent van het gat bij "4 of meer". Een margecorrectie er meteen naast zetten zou dezelfde
dubbeltelling zijn die `early_season_uplift` op 24 sep 2026 is gebleken te doen bij een halverwege
lopend seizoen (Stage 5, `league_level`) — twee correcties op hetzelfde gat — en er is
nog geen enkele afgewikkelde wedstrijd met lambdas van ná de overstap. Neem `margins.py stats` dus
elke run op in het runrapport, en beantwoord de vraag opnieuw zodra `--since 2026-09-20` op ~150
duels met een favoriet staat. Blijft het gat dan bestaan, dan is het grid zelf aan de beurt en niet
een parameter erop.

### 6g. Het doelpuntenlogboek — de Under-kant staat scheef en 6f ziet dat niet

```bash
python3 scripts/margins.py goalbias
```

**Aanleiding (11 okt 2026, op verzoek van de gebruiker).** Run B publiceerde op 10 oktober
AIK – Brommapojkarna, Under 3,5 @1,55, en het werd **5–6**. De gebruiker noemde dat extreem en
wees erop dat er diezelfde dag opnieuw vier Unders op de lijst stonden. Dat is nagerekend, en
het is geen uitschieter: er staan **twee fouten op elkaar**, en ze moeten uit elkaar worden
gehouden omdat er twee verschillende antwoorden bij horen.

**Laag 1 — een vormfout in het scoregrid, aanwezig in de hele populatie.** Over 1076
doorgerekende duels klopt het **gemiddelde** aantal doelpunten (voorspeld 3,061 / werkelijk
3,040, z = −0,40) maar de **verdeling** niet:

| totaal | voorspeld | werkelijk | |
|---|---|---|---|
| 2 doelpunten | 22,2% | 20,2% | −2,0 pp |
| 3 doelpunten | 21,6% | 22,3% | +0,7 pp |
| **4 doelpunten** | **16,5%** | **19,4%** | **+2,9 pp** (boven twee standaardfouten) |
| 5 doelpunten | 10,3% | 11,4% | +1,1 pp |
| 7 doelpunten | 2,6% | 1,6% | −1,0 pp |

Er is massa verschoven van 2 naar 4 en 5, en uit de extreme staart weg. Gevolg: **P(Under 2.5)
staat structureel 2,4 pp te hoog en P(Under 3/3.5) 1,6 pp** — bij élk duel, vóór er iets is
gekozen. Dit is een eigenschap van de aanname in `score_grid` (twee onafhankelijke
Poisson-verdelingen met een Dixon-Coles-correctie die alleen de lage standen bijstelt), en het is
dezelfde familie als de margefout van 6f.

**6f ziet dit niet, en dat is geen slordigheid maar een blinde vlek in de bakken.** `stats`
toetst "0 of 1 doelpunt", "4 of meer" en "6 of meer"; de verschuiving zit tussen die bakken in en
middelt er precies uit. Dat is de les van 6e in een nieuwe vorm: *een controle kan groen staan
omdat hij de verkeerde grootheid meet.*

**Laag 2 — het selectie-effect eroverheen.** In de duels waarin de routine werkelijk een Under
speelde vallen er **+0,68 doelpunt per duel méér** dan haar eigen lambda zei: n = 49, z = **+2,91**,
en z = +1,96 zonder de twee grootste uitschieters — dus niet door AIK gedragen. Op de Over-kant
gebeurt dat niet: n = 38, z = −0,54. De routine speelt Under juist dáár waar haar lambda te laag
staat, en dat is dezelfde winner's curse die 1g voor kansen beschrijft, nu zichtbaar op de
doelpuntenas.

**Wat de twee lagen samen kosten**, over het hele logboek:

| | picks | trefkans | geclaimd | rendement |
|---|---|---|---|---|
| Over/Under — **Under** | 76 | 44,7% | 63,0% | **−16,5%** |
| Over/Under — **Over** | 62 | 58,1% | 62,8% | **+10,6%** |

**Lees die twee regels samen, want ze verklaren elkaar.** Dezelfde vormfout die de Under-kant
geld kost, betaalt de Over-kant: te weinig massa op 4–5 doelpunten maakt elke Over goedkoper dan
hij is. Dit is dus **geen** algemene winner's curse — die zou beide kanten raken — maar een
gerichte fout plus een selectie die er precies op gaat staan. Over is na 1X2 (−17,4%) en Asian
Handicap (−18,4%) de enige markt met een positief rendement waar ook aantallen onder zitten.

**Wat hier NIET uit volgt.** Geen drempel verzetten, geen poort erbij en geen correctie op
eigen initiatief — ook niet nu de aantallen boven de ~30 van 6d liggen. Er zijn twee denkbare
ingrepen en ze horen bij de gebruiker omdat ze over risicobereidheid gaan, net als bij
`selection_score` (1a) en bij poort 8 (1e):

1. **De vormfout corrigeren.** Dat mag: hij is gemeten tegen **uitkomsten** en niet tegen de
   markt, dus 2 staat het toe. Het is wel een ingreep in `score_grid` zelf en raakt élke markt,
   niet alleen Unders — reken dus eerst door wat het met de andere vijf doet.
2. **De Under-kant een eigen lat geven**, zoals poort 8 dat voor de underdog-kant doet. Dat is
   een rem op een symptoom en geen reparatie, met hetzelfde bezwaar dat 1e bij poort 8 noemt.

**BESLOTEN OP 11 OKTOBER 2026: de gebruiker koos (c) — eerst (2), daarna (1).** Poort 9 staat
sinds die dag in §1h en `scripts/unders.py` en **bindt vanaf 12 oktober 2026**: een Under op
`FULL`-data moet 10,0 pp halen in plaats van 8,0. `LIGHT` blijft op 16,0, BTTS en de Over-kant
blijven ongemoeid — zie §1h voor waarom dat drie afzonderlijke besluiten zijn.

#### Keuze (1) is op 28 oktober 2026 uitgevoerd, gemeten en AFGEWEZEN — niet uit terughoudendheid

> **Lees deze paragraaf vóór de alinea's hieronder; die beschrijven de stand van 11 oktober en
> niet meer de huidige.** De gebruiker gaf op 28 oktober opdracht keuze (1) — de vormfout
> repareren — en de doorrekening die §6g er zelf bij eist, wijst elke kandidaat af. De volledige
> meting staat in `scripts/gridfit.py` en is daar met één commando te herhalen:
>
> ```bash
> python3 scripts/gridfit.py measure      # geen credits; de meting beweegt mee met de steekproef
> python3 scripts/gridfit.py selftest     # 12 rekencontroles, geen netwerk
> ```
>
> **1. De tabel hierboven is gemeten op twee `shrink`-instellingen door elkaar**, en dat is de
> fout waar `margins.py` in zijn eigen kop voor waarschuwt: 803 van de 1717 duels komen van vóór
> 19 sep 2026 en dragen `shrink = 0.80`. Op alleen de 914 homogene duels verschuift de diagnose:
>
> | | gemengd (1717) | homogeen (914) |
> |---|---|---|
> | gemiddeld totaal, werkelijk − voorspeld | +0,044 (z = +1,05) | **+0,098 (z = +1,67)** |
> | `P(Under 2.5)` | −2,24 pp (z = −1,89) | −2,48 pp (z = −1,53) |
> | `P(Under 3.5)` | −1,70 pp (z = −1,46) | −0,99 pp (z = −0,62) |
>
> **Daarmee valt de kern anders uit dan hierboven staat.** "Het gemiddelde klopt wél en de
> verdeling niet" houdt geen stand: op de homogene populatie is het **gemiddelde juist het
> grootste signaal** (het model verwacht ~0,1 doelpunt per duel te weinig) en haalt van de hele
> histogram maar één cel de twee standaardfouten — `totaal = 0` staat te dik (z = −2,67). Dat is
> geen **vorm**fout maar een **niveau**fout, en die hoort niet in `score_grid` maar in de
> lambdaketen (`league_level`, `blend_seasons`, de vroeg-seizoenscorrectie).
>
> **2. De voorgeschreven reparatie verergert het symptoom waarvoor ze is voorgeschreven.** Massa
> uit de staarten naar het midden halen is wat §6g beschrijft, en het beweegt `P(Under 2.5)` 0,03
> tot 0,35 pp van een fout van 2,48 — en duwt `P(Under 3.5)` de **verkeerde** kant op
> (−0,99 → −2,87 pp). Dat is rekenkunde en geen pech: de totaalverdeling is **rechtsscheef**, dus
> knijpen rond het gemiddelde haalt meer van de lange rechterstaart dan van de korte linkerkant
> en **verlaagt het verwachte totaal** met 0,02 tot 0,08 doelpunt. Een lager verwacht totaal geeft
> een **hogere** `P(Under)` — precies de verkeerde kant voor een model dat die al te hoog zet.
>
> **3. Op een eerlijke scoringsregel is ze meetbaar slechter, en erger naarmate ze groter wordt.**
> Gepaarde toets per wedstrijd op de log loss van het werkelijke totaal: b = −0,005 geeft
> −0,00083 (t = −1,05), b = −0,010 geeft −0,00214 (t = −1,37), b = −0,015 geeft −0,00391
> (t = −1,66). **En let op het leerzaamste cijfer van deze hele meting:** de correctie is beter in
> **65% van de wedstrijden** en verliest tóch gemiddeld. Ze wint vaak en klein en verliest zelden
> en groot — het spiegelbeeld van wat §6e bij `shrink` beschrijft. Wie op "beter in tweederde van
> de gevallen" had gekozen, had een verslechtering ingevoerd.
>
> **4. En de beslissende waarneming: élke kandidaat draait van teken tussen de twee populaties.**
> De 803 duels van vóór de overstap zijn de enige gegevens die bij het kijken naar de 914 geen rol
> speelden:
>
> | variant | op de 914 (ná de overstap) | op de 803 (vóór de overstap) |
> |---|---|---|
> | `narrow b = −0,005` | −0,00083 (t = −1,05) | **+0,00113 (t = +1,71)** |
> | `rho = −0,025` | +0,00111 (t = +1,89) | **−0,00042 (t = −0,62)** |
> | `scale = 1,032` | +0,00146 (t = +0,79) | **−0,00201 (t = −1,09)** |
>
> De vormcorrectie **hélpt** op de oude lambdas en **schaadt** op de nieuwe. Dat is geen ruis maar
> precies wat te verwachten was: `shrink = 0.80` drukte de teamsterktes naar elkaar toe en maakte
> de totaalverdeling te breed, en `shrink = 1.00` heeft dat per 19 september rechtgetrokken — deze
> paragraaf schreef zelf al op dat die wijziging *"op zichzelf al ongeveer tweederde van het gat
> sluit"*. **De vormfout is dus grotendeels een nalatenschap van de oude instelling en is op 19
> september al gerepareerd, door een andere ingreep dan deze.** Dezelfde conclusie die
> `margins.py stats --since 2026-09-20` op 28 oktober voor de MARGE-kant trok (§6f: het gat is
> dicht en op één bak omgeslagen), nu voor de TOTAAL-kant.
>
> **5. `rho` is de enige kandidaat met een hypothese vóóraf, en haalt de lat net niet.** De enige
> significante cel (`totaal = 0` te dik) is precies de cel die Dixon-Coles regelt, dus "rho minder
> negatief" staat vóór het kijken vast. Hij komt op t = +1,89 (totaal) en +1,86 (exacte uitslag)
> en staat op alle vier de helften van de twee partities positief. Drie redenen om hem tóch niet
> in te voeren: die vier helften zijn **twee knipbeurten van dezelfde duels** en dus één
> waarneming, op de onafhankelijke 803 draait zijn teken om, en hij **repareert zijn eigen cel
> niet** — zelfs met `rho = 0` blijft 0-0 te dik (5,53% tegen 3,94% werkelijk), want die
> scheefstand komt uit de Poisson-aanname en niet uit rho. De lat van deze repo ligt hoger:
> `CREDIBILITY_K` is ingevoerd op t = +2,11 / +1,71 en rollende xG is afgewezen op t = +0,05 /
> +1,06 (§4).
>
> **Wat er dus NIET is gewijzigd: `score_grid`, `DEFAULT_RHO`, de lambdas en poort 9.** Geen enkele
> regel code in het model. Dit is een meetuitkomst en geen uitstel — en het is precies waarom §6g
> eiste dat het eerst werd doorgerekend.
>
> **Wat er nog wél open is, en het is een andere vraag dan die van 11 oktober.** Het signaal dat
> standhoudt is een **niveau**fout van ongeveer +0,1 doelpunt per duel (z = +1,67), en de knop
> daarvoor zit in de lambdaketen en niet in het grid: `scale = 1.032` brengt de fout op
> `P(Under 2.5)` van −2,48 naar −0,44 pp. Hij haalt zijn lat nu niet (t = +0,79, teken wisselt),
> maar hij is de kandidaat die bij de meting past. Leg die vraag opnieuw voor zodra de homogene
> reeks ruim boven de 914 staat — niet eerder, en met `gridfit.py measure` in plaats van met een
> nieuwe redenering.
>
> *(Die vraag is op 2 november 2026 voorgelegd en beantwoord — zie "Het besluit van 2 november
> 2026" hieronder. De knop staat sindsdien aan. Lees deze alinea dus als de weg erheen en niet
> als de huidige stand.)*
>
> **En wat dit voor poort 9 betekent:** §1h schrijft *"zodra de vormfout is gerepareerd hoort deze
> poort opnieuw gemeten en vermoedelijk verlaagd of geschrapt"*. Die voorwaarde is **niet**
> ingetreden — er is niets gerepareerd, omdat er niets te repareren viel. **Poort 9 blijft staan,
> onveranderd.** Dat is geen apart besluit maar het uitblijven van de trigger.

#### Het besluit van 2 november 2026 — de niveaucorrectie is INGEVOERD, en wel onder de lat

**`model.LEVEL_SCALE` = 1.032 staat sinds die dag in de lambdaketen en bindt vanaf 3 november
2026.** Dit is de huidige stand; de twee blokken hierboven beschrijven hoe het zover kwam.

De paragraaf van 28 oktober schreef voor de vraag opnieuw voor te leggen *"zodra de homogene reeks
ruim boven de 914 staat — niet eerder, en met `gridfit.py measure` in plaats van met een nieuwe
redenering"*. Run B heeft dat op 2 november gedaan. De reeks stond op **1147** duels (+25%) en de
meting was meegegroeid in plaats van weggezakt:

| | duels | gemiddeld totaal (werkelijk − voorspeld) | z |
|---|---|---|---|
| 28 okt 2026 | 914 | +0,098 | +1,67 |
| **2 nov 2026** | **1147** | **+0,100** | **+1,93** |

De vraag is aan de gebruiker voorgelegd met de bezwaren erbij, en zijn antwoord was **"ja
bijstellen"**.

**Wat de knop doet**, op diezelfde 1147 duels:

| | fout op `P(Under 2.5)` | fout op `P(Under 3.5)` |
|---|---|---|
| huidig grid | −2,35 pp | −1,01 pp |
| `scale = 1.032` | **−0,31 pp** | +1,06 pp |

**Schrijf de bezwaren niet weg, want ze zijn de reden dat dit een besluit was en geen meting.**
Alle drie staan ze in `gridfit.py measure` en ze zijn er na het besluit niet anders op geworden:

1. **t = +0,94 op de gepaarde toets.** `CREDIBILITY_K` is ingevoerd op t = +2,11 / +1,71 en
   rollende xG is **afgewezen** op t = +0,05 / +1,06 (§4). Deze knop zit daartussen, en dus onder
   de lat die elders in dit bestand is aangehouden.
2. **Beter in 47,0% van de wedstrijden**, dus in minder dan de helft. Dat is de spiegel van de val
   die §6e bij `shrink` beschrijft en die de vormcorrectie van 28 oktober onderuit haalde (daar:
   beter in 65% en gemiddeld tóch slechter). Hier wint hij zelden en groot; dat is de gunstige
   kant van dezelfde asymmetrie, maar het maakt het effect niet groter.
3. **Zijn teken draait om op de enige onafhankelijke steekproef** — de 803 duels met lambdas van
   vóór de shrink-overstap geven −0,00201 (t = −1,09).

Wat ertegenover staat, en waarom het besluit verdedigbaar is: er ligt een **hypothese vooraf** (na
28 oktober is een niveaufout de enige diagnose die standhoudt, en dit is de enige knop die een
niveaufout kán raken — de `narrow`-varianten bewegen `P(Under 2.5)` nauwelijks en duwen
`P(Under 3.5)` de verkeerde kant op), het signaal groeide mee in plaats van weg, en de correctie
wijst de **voorzichtige** kant op: meer verwachte doelpunten betekent een lagere `P(Under)` en dus
mínder Under-bets, precies op de kant waar deze paragraaf −14,6% over 146 afgewikkelde picks meet.

**Vier dingen die hierbij vastliggen.**

1. **Alleen op de xG-methode.** `model.match_lambdas` is het enige aangrijpingspunt, en dat is
   precies waar de meting op staat: `margins.py` en `gridfit.py` lezen `lambdas.xg` uit
   `data/run-state/`. **`analyze_match_from_splits` blijft ongemoeid** — een gemeten correctie
   uitbreiden naar een populatie waar de meting hem niet steunt is wat §1h en §4 verbieden, en hier
   komt een tweede reden bij: de splitsmethode gebruikt `home_goals_per_match` tegelijk als noemer
   én als niveau, dus een niveauwijziging daar wordt niet weggedeeld maar **omgekeerd** (zie
   `LeagueContext.level_factor`). Gevolg: in `my_prob` werkt de correctie voor 80% door (§1f).
2. **Niet met terugwerkende kracht, en geef `today` mee.** Hij bindt vanaf **3 november**
   (`model.LEVEL_SCALE_BINDS_FROM`), want op 2 november waren het runrapport, het dagrapport en de
   notificatie van Run A én Run B al verstuurd. Dezelfde redenering als bij het terugzetten van
   poort 8 (§1e), bij de Roemeense factor (§4) en bij `unders.BINDS_FROM` (§1h). Roep
   `analyze_match(..., today=DAY)` en `robustness_check(..., today=DAY)` dus mét de rundag aan;
   zonder dat argument kijkt `level_scale` naar de systeemklok en krijgt een **herberekening** van
   een oudere dag stil de correctie van vandaag.
3. **Run C rekent met `scale=1.0`.** De gemeten populatie bestaat uitsluitend uit clubduels — 39
   competities, geen enkel interlandduel. `scripts/national.py` en `scripts/squadform.py` geven
   daarom `scale=1.0` mee, en het Run C-runscript hoort dat ook te doen. Dit is dezelfde regel als
   punt 1, nu over een andere populatie.
4. **Er is een tweede breuklijn in de meetreeks bij gekomen.** `gridfit.LEVEL_SWITCH` =
   2026-11-03, naast `gridfit.SHRINK_SWITCH` = 2026-09-20. Lambdas van ná die datum dragen de
   correctie al in zich, dus de regel `scale = 1.032` toetst daar een **dubbele** correctie, en de
   vraag "werkt de correctie" hoort op alleen die duels. `gridfit.py measure` zegt dat vanaf nu
   zelf, luidruchtig, zodra er zulke duels in de reeks zitten. Reken op enkele maanden voordat die
   nieuwe reeks groot genoeg is om te lezen (§6d).

**Hoe je weet of het heeft geholpen.** Op de duels van ná 3 november hoort de regel "gemiddeld
totaal" van `gridfit.py measure` naar nul te zakken en de fout op `P(Under 2.5)` klein te blijven.
Blijft die op +0,1 staan, dan heeft de correctie niet gedaan wat ze moest doen en hoort ze eruit —
met dezelfde knop en zonder nieuwe redenering.

**En wat dit voor poort 9 betekent.** §1h schrijft dat die rem opnieuw gemeten en vermoedelijk
verlaagd of geschrapt hoort *"zodra de vormfout is gerepareerd"*. Letterlijk gelezen is die
voorwaarde nog steeds niet ingetreden: er is geen **vorm**fout gerepareerd, want die bleek er niet
te zijn (28 oktober). Wat er wél is gebeurd, is dat er voor het eerst aan de **oorzaak**kant van de
Under-scheefstand is ingegrepen, en dat raakt de bedoeling van die zin. **Poort 9 blijft
voorlopig onveranderd staan** — een run verzet hem niet op eigen initiatief (§1h, §6g). Leg de
vraag voor zodra de reeks van ná 3 november groot genoeg is om te zien wat de correctie met
`P(Under)` heeft gedaan; eerder is er niets te beslissen en hoort de vraag niet gesteld.

> **ACHTERHAALD — dit is de stand van 11 oktober 2026 en niet de huidige.** Ze blijft staan omdat
> ze de redenering van die dag vastlegt, maar twee dingen erin kloppen niet meer: de "reparatie
> van de vormfout" is op 28 oktober uitgevoerd, gemeten en **afgewezen** (er viel niets te
> repareren), en op 2 november is in plaats daarvan de **niveaufout** aangepakt. Lees de twee
> blokken hierboven voor de huidige stand. Dit is precies het soort samenvattende zin dat §4 bij
> de gepoolde promotiefactor al eens drie runrapporten lang onwaar is overgenomen.

**De reparatie van de vormfout (1) staat dus nog open, en dat is de kern.** Poort 9 is een rem op
een symptoom; `score_grid` zet nog steeds te weinig massa op 4 en 5 doelpunten, en die fout werkt
ook door in de markten die poort 9 niet raakt (BTTS, en in de andere richting de Over-kant, die er
juist aan verdíent). Zodra ze gerepareerd is hoort poort 9 opnieuw gemeten en vermoedelijk
verlaagd of geschrapt — net als bij poort 8, waar de herijking van §1g de rem deels overbodig
maakte. Een rem op een symptoom die blijft staan nadat de oorzaak weg is, kost alleen nog bets.

Deze meting blijft daarnaast elke run afgedrukt (6b-5g) en in het runrapport staan, want ze is nu
óók de controle op poort 9 zelf: blijft de regel "Under gespeeld" positief afwijken, dan doet de
rem zijn werk niet en is de oorzaak aan de beurt. Noem bij een gepubliceerde Under in het
dagrapport dat deze kant meetbaar scheef staat; dat is geen slag om de arm maar de stand van zaken.

### 6h. Het vereenvoudigde dagrapport — bindt vanaf 1 januari 2027 (besluit van de gebruiker, 30 dec 2026)

**Deze paragraaf gaat vóór alles wat §5 en §6c over het LEESBARE dagrapport zeggen**: opbouw,
lengtes, kopjes, woordkeus en de veldnamen in `prose.json`. Wat blijft gelden: het technische
runrapport (§5, §6b), de Artifact plus `--markdown` (§6c punt 3 en 4), een `owner` en `action` bij
elk actiepunt, en de notificatie (§7). Oude dagrapporten render je niet opnieuw.

De gebruiker, na `runs/2026-12-30-overzicht-a-tm-c.html`: *"ik vind de manier hoe je dit rapport
hebt geschreven súper helder. Ik wil dat je dat doortrekt naar de runs (alleen koers wel odd
blijven noemen voor mij)."* Hij vroeg om een vereenvoudigd rapport met een vaste volgorde, en
voorbeschouwingen *"meer als een soort journalist"*.

**Het voorbeeld:** `runs/voorbeelden/2026-12-30-nieuw-dagrapport.html` met het prosebestand ernaast.
Lees dat prosebestand vóór je schrijft; toon en lengte zijn de maat.

**Volgorde, vast in `scripts/dagrapport.py`.** `report.py` schakelt er op datum vanzelf naartoe,
dus het commando blijft `python3 scripts/report.py --run <x> --date <datum> --markdown`.

| Sectie | Wat de run schrijft (`prose.json`) | Maximaal |
|---|---|---|
| Inleiding met kerncijfers | `inleiding`: samenvatting van het hele rapport | 110 woorden |
| Bets op basis van analyse | `analyse[id]`: voorbeschouwing met 2 tot 4 `##`-kopjes | 100–220 per bet |
| Bets op basis van prijs (0 tot 3) | `prijs[id]`: één of twee zinnen | 30 per bet |
| Topselecties uit beide | niets, komt uit de data | |
| Net niet, alleen analyse | `netniet`: één of twee zinnen | 45 |
| Actielijst | `todo`: `title`, `owner`, `action`, `detail` | 50 per punt |
| Belangrijkste bevindingen | `bevindingen`: hooguit 3 × `titel` en `tekst` | 60 per stuk |
| Wat is bekeken | `dekking`: wat er niet kon en waarom | 70 |
| De eerlijke stand | `stand`: hoe de vorige dag afliep | 60 |

"De belangrijkste bevinding" en "Ook uit deze run" zijn dus samengevoegd. De `id` bij `analyse` is
de pick-id of de id van de gemarkeerde rij in `data/shadow.jsonl`; bij `prijs` de pick-id.

**Hoe je schrijft.**

1. **Als een sportjournalist.** Korte, feitelijke zinnen over de ploegen: uitslagen, thuis en uit,
   reeksen, rust, blessures bij naam als die er zijn. Leg daarna uit wanneer de bet wint en wat er
   tegen pleit. Een cijfer dat de bet tegenspreekt gaat nooit weg om ruimte te winnen.
2. **Kondig niets aan.** Verboden zijn onder meer *"dat moet hier eerst"*, *"moet ik geven"*,
   *"dat moet als eerste benoemd worden"*, *"dat hoort hier te staan"* en *"en dat is precies
   waarom"*. Schrijf het feit op en ga door.
3. **"Odd", nooit "koers"**, ook in de notificatie. Slotkoers wordt "slotodd".
4. **Geen jargon en geen gedachtestrepen.** Geen edge, procentpunt, CLV, drempel, meetstand of poort.
5. **Elk feit is nagekeken** in een bron van deze run. Ligt Fotmob eruit, dan geeft
   `scripts/footballdata.py` uitslagen en schoten. Wat ontbreekt noem je één keer, in `dekking`.
6. **Kopjes gaan over déze wedstrijd**, niet *"Teamnieuws"* of *"Statistiek"*.
7. **Noem bij beide ploegen waar ze in de stand staan** (besluit van de gebruiker, 2 jan 2027).
   Zie hieronder; dit geldt voor elke voorbeschouwing van een analysebet.

#### Waar de ploegen in de stand staan (besluit van de gebruiker, 2 januari 2027)

De gebruiker, na het rapport van 2 januari: *"Ook graag in de analyse beschrijving noteren waar de
ploegen staan in de stand voortaan."*

**Elke voorbeschouwing onder "Bets op basis van analyse" noemt van beide ploegen de positie**, met
het aantal punten en het aantal gespeelde duels erbij. Niet als losse regel maar in de lopende
tekst, waar de ploeg voor het eerst ter sprake komt — het is een feit over de ploeg, net als een
reeks of een uitslag.

```python
from scripts import footballdata as fd, meetstand
rijen = fd.standings(meetstand.season_matches(comp, DAY))
r     = fd.standing_of(rijen, fd_naam)          # None als de ploeg nog niet speelde
r.zin(van=len(rijen))                           # "4e van 20 met 33 punten uit 18 duels (9-6-3, 29:19)"
fd.gelijk_op_punten(rijen, fd_naam)             # de ploegen met exact evenveel punten
```

**Waarom dit een eigen paragraaf krijgt en niet één woord in regel 1.** Fotmob levert de officiële
stand gewoon mee en staat sinds 2 december op 403, dus de stand wordt **uitgerekend** uit de
uitslagen die `meetstand.season_matches` toch al ophaalt. Dat kost geen verzoek en geen credit,
maar het is niet hetzelfde getal als de stand op de site van de competitie. Drie dingen die de
berekening niet weet, en wat je ermee doet:

1. **Puntenaftrek.** Een tuchtzaak of licentiekwestie staat in geen enkel uitslagenbestand. Dit is
   de enige van de drie die een ploeg meer dan één plek kan verschuiven. Komt Fotmob terug, neem
   dan de officiële stand en laat deze berekening vallen.
2. **De tiebreak van de competitie zelf.** `standings` zet saldo vóór doelpunten voor, en dat is de
   regel in Engeland en Duitsland. **Spanje en Italië rangschikken bij gelijk aantal punten eerst
   op het onderlinge resultaat.** Geeft `gelijk_op_punten` daar een naam terug, schrijf dan "rond
   de tiende plek" in plaats van "tiende" — dat is één woord en het voorkomt een getal dat de
   gebruiker naast de officiële stand kan leggen en fout bevindt.
3. **Een uitgestelde wedstrijd.** Die telt hier niet mee, net als in de officiële stand, maar
   `gespeeld` verschilt dan per ploeg. **Noem daarom altijd het aantal gespeelde duels bij de
   positie**, anders leest "tiende met 21 punten" als een ploeg die een duel minder speelde
   gelijkwaardig aan een ploeg die er evenveel heeft.

**Leg het blok vast in `data/run-state/` onder `stand`, per doorgerekende wedstrijd en voor beide
ploegen** — positie, aantal ploegen, punten, gespeeld, W/G/V, voor/tegen, saldo, de kant-en-klare
zin en `gelijk_op_punten`, plus de bron en het voorbehoud hierboven. Dus ook bij een wedstrijd die
géén bet werd: dat kost niets, want de stand is per competitie één berekening, en het is de enige
manier om achteraf na te gaan welke positie in een voorbeschouwing stond.

**Eén ding dat dit NADRUKKELIJK niet is: invoer voor de kansschatting.** De positie gaat niet in
`my_prob`, niet in een poort en niet in `selection_score`. Punten zijn een andere grootheid dan
verwachte doelpunten, en er bestaat geen meting in deze repo die zegt hoeveel een plek waard is;
zo'n getal verzinnen is precies wat §2 en §4 verbieden — dezelfde reden dat de telling van §4
("Hoe vaak ging deze markt eerder op?") ernaast staat en niet erin. Ze voedt de **lezing**.

`python3 scripts/footballdata.py` dekt de berekening af: posities aaneengesloten, punten en saldo
consistent per regel, doelpunten voor en tegen die over de hele stand gelijk optellen, gespeelde
duels die op tweemaal het aantal wedstrijden uitkomen, en `gelijk_op_punten` die de ploeg zelf niet
teruggeeft.

**Controle:** `python3 scripts/prosecheck.py --date <datum> --run <x>` meet vanaf 1 januari deze
normen. Herschrijf tot hij schoon is en kijk daarna zelf of het lekker leest. De positie-eis meet
hij **niet** — een stand herkennen in lopende tekst kan hij niet, dus dat blijft werk van de run
zelf, net als bij de `why`-tekst van §6c.

**Wat is een analysebet?** Een pick met `strategie = "analyse"` uit `meetstand.to_picks` (§3), hooguit
3 per run, met €1 inzet sinds 1 januari 2027. In "De eerlijke stand" staan analysebets, prijsbets, de
papieren reeks van december en het oude model elk op een eigen regel. Een meetrij die toch als
schaduw is weggeschreven krijgt vanzelf het label "op papier". Podcasttips speelt hij zelf; vraag
er niet naar en log ze niet.

### 6c. Het leesbare dagrapport — verplicht, elke run

> **Vanaf 1 januari 2027 bepaalt §6h hoe het dagrapport eruitziet en hoe je schrijft.** Hieronder
> blijft gelden wat over publiceren, Markdown, `owner`/`action` en storingen gaat; de rest is historie.

Het markdown-runrapport hierboven is voor de repo: methode, metingen, bronstatus. De gebruiker
leest dat niet, en had daar gelijk in — het opent met bronstatus, gebruikt `edge_pp`, "de-viggen"
en Brier zonder uitleg, en de bets staan als twee regels tussen alle andere wedstrijden. Daarom
levert elke run **ook** een HTML-pagina op:

1. Schrijf `runs/YYYY-MM-DD-run-<a|b>.prose.json` — alleen de tekst die een mens moet schrijven:
   `verdict`, `bets` (per pick-id een `why` in gewone taal + een risicozin), `coverage_notes`,
   `todo`, `finding` en `settled`. Zie `runs/2026-08-09-run-a.prose.json` als voorbeeld.
   Gebruik voor `risk_level` **`low` / `med` / `high`**; `report.py` normaliseert sinds 22 aug 2026
   ook `medium`, `laag`, `gemiddeld` en `hoog`, maar tot die datum leverde het verschil tussen
   Run A's `med` en Run B's `medium` stilzwijgend een chip zonder kleur op.
   **Elk punt in `todo` draagt een `owner` en een `action`** — zie "Elk actiepunt zegt wat de
   gebruiker moet doen" hieronder. Dat geldt voor Run A, B en C; deze paragraaf staat met opzet
   maar op één plek.
2. Draai `python3 scripts/report.py --run <a|b> --date YYYY-MM-DD`. Bets, dekkingstabel en de
   stand van het logboek komen automatisch uit `picks.jsonl` en `data/run-state/` — niet
   overtypen, want dan gaan de twee rapporten uiteenlopen.
3. Publiceer het bestand als Artifact en **zet die link in de notificatie** (§7).
4. **Draai `report.py` met `--markdown` en commit het `.dagrapport.md` dat eruit komt.** Dat is een
   tweede route naar dezelfde pagina, en sinds 14 okt 2026 verplicht — zie
   "De Artifact is één route en dat bleek er één te weinig" hieronder. Zet die link **naast** de
   Artifact-link in de notificatie.

#### De Artifact is één route en dat bleek er één te weinig (toegevoegd 14 okt 2026)

**Het dagrapport van Run A van 14 oktober was voor de gebruiker niet te openen, en opnieuw
publiceren hielp niet.** De pagina wordt niet op claude.ai zelf gerenderd maar in een sandbox op
een eigen subdomein per pagina onder `claudeusercontent.com`, en dat subdomein was in zijn browser
niet te resolven: `DNS_PROBE_FINISHED_NXDOMAIN`. Wat de diagnose lastig maakte en uiteindelijk
beslist heeft:

- Het was **niet** de DNS van de gebruiker. Het dagrapport van **Run B van diezelfde dag** opende
  wel, op hetzelfde netwerk, hetzelfde account en hetzelfde bovendomein.
- Het was **niet** de pagina. De HTML is teruggelezen en was compleet en structureel gesloten
  (63.996 bytes, 89/89 `div`'s, 11/11 `section`'s, 6/6 tabellen), en van dezelfde vorm en omvang
  als het rapport van 13 oktober, dat wél opende.
- Het was **niet** op te lossen met opnieuw publiceren. De sandbox-host volgt uit het interne
  artifact-id en is dus vast per pagina. Een tweede, verse Artifact met een nieuw id
  (`754f4252-…` naast de eerste `c5a89513-…`) gaf exact dezelfde fout.
- De werkende pagina van Run B had intern id `368cdaeb-…` — **dezelfde vorm** van hostnaam. Er is
  dus geen verschil in de naam te vinden dat verklaart waarom de een resolved en de ander niet.

**De oorzaak is van binnen de repo niet vast te stellen en dat is precies waarom dit een tweede
route moet hebben.** Het dagrapport is het enige dat de gebruiker werkelijk leest (§6c) en de
notificatie is de enige manier waarop een run hem bereikt (§7). Een route die alleen werkt zolang
een host buiten onze invloed resolved, is één route te weinig — en het faalt stil: `report.py`
slaagt, de Artifact wordt netjes gepubliceerd, een `read` van die Artifact slaagt óók, en tóch
komt er geen pagina. Dezelfde stille faalstand als `calibration.py settle` (§6b-5c) en het
Serie B-id: een stap die kan wegvallen zonder dat iets klaagt.

**Wat `--markdown` wel en niet is.** Het is géén tweede renderer: `report.to_markdown()` zet de
**al gerenderde HTML** om, dus er is één bron van inhoud en het verschil tussen de twee bestanden
kan nooit meer zijn dan opmaak. Dat is met opzet, want §6c verbiedt het dagrapport over te typen
en een tweede renderer die zijn eigen Markdown uit `picks.jsonl` en `data/run-state/` bouwt is
precies dat: twee paden die los van elkaar bijgewerkt moeten worden en dus uiteen gaan lopen.
GitHub rendert het resultaat op `github.com` zelf, dus die route raakt `claudeusercontent.com`
niet aan.

**Blijf de Artifact publiceren.** De HTML-pagina is het origineel en leest beter; de Markdown is de
terugval. Werkt de Artifact, dan is er niets aan de hand en kost dit één extra commando.

##### Tweede voorval op 15 oktober 2026 — en nu met een bewijs dat de pagina niet de oorzaak is

**Het dagrapport van Run A van 15 oktober was opnieuw onbereikbaar, nu als een WIT SCHERM in
plaats van `DNS_PROBE_FINISHED_NXDOMAIN`.** Twee voorvallen op twee opeenvolgende dagen, op twee
verschillende artifact-id's, met twee verschillende symptomen.

Wat deze keer wél kon worden vastgesteld en op 14 oktober niet: **de pagina is in een echte
browser gerenderd en is aantoonbaar in orde.** Chromium staat in de container voorgeïnstalleerd
(`/opt/pw-browsers`, `PLAYWRIGHT_BROWSERS_PATH`), dus `report.py`-uitvoer is lokaal te openen:

| meting | uitkomst |
|---|---|
| `scrollHeight` van `body` | 17.028 px (geen lege pagina) |
| zichtbare tekst | 34.083 tekens |
| zichtbare blokken (`h1,h2,p,table,div.bet`) | 53 |
| console- en pagefouten | **0** |
| licht én donker (`prefers-color-scheme`) | beide correct, juiste achtergrond en tekstkleur |

Daarnaast: de HTML is geldige UTF-8 zonder stuurtekens, zonder onbekende tagnamen, zonder losse
`<` in de tekst, met alle tags in balans en met precies één `<style>` en één `<title>`; het
CSS-blok is **byte-identiek** aan dat van 13 oktober, een pagina die wél opende; en een `read` van
de Artifact gaf de volledige 60.893 bytes terug, dus de server hééft de pagina.

**Daarmee is de oorzaak voor het eerst met cijfers buiten de repo gelegd.** Op 14 oktober stond
hier "van binnen de repo niet vast te stellen"; dat is nu scherper: het ligt niet aan de HTML, niet
aan `report.py` en niet aan de inhoud, maar aan het serveren van de sandbox-host. Een volgende run
hoeft die diagnose niet over te doen — **draai bij een melding over een onbereikbaar dagrapport
eerst de rendercontrole hierboven** (een kort Playwright-script tegen `file:///…`), en meld de
uitkomst. Bevestigt die dat de pagina rendert, dan is opnieuw publiceren zinloos en is de
Markdown-route het antwoord.

**Wat dit betekent voor de rangorde van de twee routes.** De Markdown-terugval heeft nu twee keer
op twee dagen gewerkt waar de Artifact faalde; de Artifact heeft twee keer gefaald op een manier
die de routine niet kan voorzien of herstellen. Dat is een aanleiding om de vraag te stellen of de
Markdown de **eerste** route moet worden en de Artifact de tweede — maar dat is een keuze over hoe
de gebruiker zijn rapport wil lezen, en die hoort bij hem (dezelfde redenering als bij
`selection_score` in §1a en bij poort 8 in §1e). **Een run verandert die volgorde niet op eigen
initiatief.** Leg de vraag één keer voor, in het dagrapport onder "Wat er nog moet gebeuren" met
`owner = "besluit"`, en herhaal hem daarna niet.

> **BEANTWOORD OP 19 NOVEMBER 2026: DE ARTIFACT BLIJFT DE EERSTE ROUTE. STEL DEZE VRAAG NIET
> OPNIEUW.** De gebruiker, op de vraag zoals Run A van 19 november hem voorlegde: *"artifact
> eerst"*. De volgorde blijft dus zoals ze hierboven staat — de HTML-pagina is het origineel, de
> Markdown is de terugval, en die rangorde is nu een besluit in plaats van een aanname.
>
> **Wat er NIET verandert, en dat is de helft van het besluit.** `--markdown` draaien en het
> `.dagrapport.md` committen blijft **verplicht** (§6c punt 4), en de GitHub-link blijft **naast**
> de Artifact-link in de notificatie staan (§7). Het besluit gaat over welke link vóóraan staat,
> niet over het bestaan van de tweede route — die is er juist omdat de eerste twee keer stil is
> omgevallen, en dat risico is met dit antwoord niet weg.
>
> **En de diagnoseregel van hieronder blijft onverkort gelden:** komt er een melding dat het
> dagrapport niet te openen is, draai dan eerst de rendercontrole in Chromium. Bevestigt die dat
> de pagina rendert, dan is opnieuw publiceren zinloos en is de Markdown-route het antwoord — dat
> is geen wijziging van de rangorde maar de afhandeling van een storing.

> **Dit punt hoort vanaf 19 nov 2026 NIET MEER in `todo` van het dagrapport.** Het stond daar van
> 15 oktober tot 19 november als onbeantwoord besluitpunt. Het is beantwoord; zet het er niet
> opnieuw in. Dat is dezelfde regel als bij `API_FOOTBALL_KEY` (§3) en bij poort 8 (§1e): een
> besluit dat genomen is, is geen openstaande vraag meer, en het elke dag opnieuw voorleggen leert
> de gebruiker de sectie over te slaan.

**Zet bij een onbereikbare Artifact altijd de directe GitHub-link in de notificatie**, niet alleen
het bestandspad: `https://github.com/aistref/football/blob/main/runs/<datum>-run-<a|b|c>.dagrapport.md`.
GitHub rendert Markdown op `github.com` zelf, dus die route raakt `claudeusercontent.com` niet aan.
Een pad zonder link dwingt de gebruiker zelf te gaan zoeken op het moment dat hij juist niets kan
openen.


#### Elke gepubliceerde bet krijgt een VOORBESCHOUWING, geen rekenverslag (17 okt 2026, op verzoek van de gebruiker)

**Dit is de belangrijkste regel over de `why`-tekst en hij vervangt hoe die tot 17 oktober werd
geschreven.** De gebruiker:

> *"Ik vind de verslagen echt niet te lezen. Kun je vanaf morgen mooie, goed leesbare
> voorspellingen schrijven van de bets die je eruit haalt in de top 3 en top 5 in het weekend? Nu
> is het allemaal over 'sterkste regel', 'drempels', 'procentpunten', extra uitleg over drempels en
> andere rekeningen en toetsen, scheefstand en dan een klein beetje context. Ik wil in de ochtend
> gewoon een leuke voorbeschouwing lezen op basis van wat je hebt gevonden. En de berekeningen en
> dergelijke kun je echt heel minimaal melden. (...) Maak er een mooie voorbeschouwing van; beloon
> de valuebets (die immers beter zijn dan alle andere berekende bets) met een fijn leesbaar
> verslag."*

Het verwijt is na te rekenen en het klopte. In de `why`-teksten van 17 oktober ging het grootste
deel over de drempel, de twee rekenmethodes, de robuustheidstoets, `bet_beide`, de scheefstand van
§6g en de niet-monotonie van poort 9 — en kwam de wedstrijd zelf aan het eind als één alinea
"Context." Dat is de verhouding omgekeerd: de verantwoording hoort in het **markdown-runrapport**
(dat is voor de repo) en de wedstrijd hoort in het **dagrapport** (dat is voor de gebruiker).

**De norm.** Schrijf per gepubliceerde bet een voorbeschouwing van **300 tot 600 woorden** die een
voetballiefhebber met plezier leest bij het ontbijt, en die hij ook had willen lezen als er geen
weddenschap aan hing. Niet een samenvatting van de rekensom met wat voetbal eromheen, maar een
stuk over de wedstrijd waarin de weddenschap de conclusie is. Zie
`runs/voorbeschouwingen/2026-10-17-strasbourg-psg.md` als maatstaf; die is op verzoek van de
gebruiker als proef geschreven en goedgekeurd.

**Wat erin hoort, ongeveer in deze volgorde — maar schrijf een verhaal en geen lijstje:**

1. **De wedstrijd en de week eromheen.** Wat voor duel is dit, en wat staat er in de agenda vóór
   en ná? Een ploeg die woensdag in Manchester stond en dinsdag Barcelona ontvangt, speelt
   zaterdag om kwart over vijf een andere wedstrijd dan het schema suggereert. `preview.week`
   levert dit, met de Europese duels apart gemarkeerd.
2. **Teamnieuws.** Vorm in woorden en niet als `WWDLL`, blessures en schorsingen **bij naam** met
   hoe lang ze eruit liggen, rust en of de ploeg uit een midweekse wedstrijd komt, en het stadion
   als er iets bijzonders is. Een uitvallerslijst van 43 procent van de selectiewaarde is een
   verhaal, geen percentage.
3. **De onderlinge historie, met de uitslagen.** `preview.h2h` geeft de laatste duels met score,
   doelpuntentotaal en of beide ploegen scoorden. Bij een doelpuntenmarkt is dat vaak de kern:
   *"1–2, 3–3, 2–1, 4–2, 1–2 — drie van de vijf op exact drie doelpunten, en in alle vijf scoorden
   beide ploegen."*
4. **De frequenties die bij DEZE markt horen** (§4, "Hoe vaak ging deze markt eerder op?"). Niet
   alle vier de reeksen opsommen maar de twee of drie die iets zeggen, in gewone taal, met de
   richting erbij. Spreken ze de bet tegen, dan hoort dat **vooraan** en niet in een voetnoot.
5. **Wat de weddenschap kan slopen.** Eén alinea, eerlijk en concreet. Dit is het verschil tussen
   een voorbeschouwing en een verkooppraatje.
6. **Pas aan het eind, in cursief en in maximaal twee of drie regels: waarom hij op de lijst
   staat.** Daar — en alleen daar — mag een getal over de drempel of de scheefstand staan.

**Wat eruit moet, en dit is de harde kant van de regel.** Deze woorden horen niet in een
voorbeschouwing: *procentpunt, drempel, lat, edge, scheefstand, rangorde, `selection_score`,
robuustheidstoets, poort 7/8/9, `bet_beide`, herijking, kalibratie, Brier, shrink, rho.* Staat er
toch een getal, dan is het een voetbalgetal (uitslagen, doelpunten per duel, aantal duels boven een
lijn, dagen rust, marktwaarde) en geen rekengetal. De kans en de koers staan al in de kop van het
blok dat `report.py` rendert; die hoeven niet nog eens in de tekst.

**Hoeveel voorbeschouwingen.** Precies zoveel als er bets zijn, dus `MAX_SHORTLIST`: **drie op
ma–do en vijf op vr–zo** (`ranking.max_shortlist`). Bij nul bets is er niets voor te beschouwen en
blijft het dagrapport zoals §6c het al beschrijft. Voor de wedstrijden die géén bet werden
verandert niets: die blijven één regel in de dekkingstabel en in "Net niet".

**Waar het materiaal vandaan komt.** `scripts/preview.py` legt per gepubliceerde bet een
`voorbeschouwing`-blok in `data/run-state/` met de onderlinge historie, Fotmob's eigen
waarnemingen (per ploeg gesplitst op `teamId`, niet op volgorde), de topspelers, het weer en het
weekoverzicht vóór en ná de rundag. Dat kost geen credits. Draai het **na** `toplist.py`, want pas
dan is bekend wélke wedstrijden een bet zijn geworden:

```bash
python3 scripts/preview.py selftest      # 27 controles, geen netwerk nodig
```

**En de harde grens van §2 geldt onverkort.** Niets uit dit blok gaat in `my_prob` of in
`prob_sources`. `insights` is per ontwerp een selectie van feiten die Fotmob interessant vindt —
andermans redactie — en de h2h is historie. Een voorbeschouwing beschrijft; ze rekent niet.

##### Minder tekst — de hele pagina, niet alleen de voorbeschouwingen (12 dec 2026, op verzoek van de gebruiker; BINDT VANAF 13 DEC 2026)

**De gebruiker, na het dagrapport van Run A van 12 december:**

> *"Kun je vanaf morgen in alle runs minder tekst gebruiken. Ik vind het veel om te lezen, maar
> lees ook veel AI-tells. Lukt het je om de rapporten in te korten en beter leesbaar te maken?"*

**Het verwijt is nagerekend op het dagrapport van die dag en het klopt.** Nulmeting over de zeven
verhalende secties van `2026-12-12-run-a.prose.json`:

| | eerste versie | norm vanaf 13 dec |
|---|---|---|
| woorden prose | **3843** | 1400 |
| woorden op de gerenderde pagina | **7244** | — (de tabellen domineren) |
| em-dashes | **38** | 6 |
| vetgedrukte stukken | **19** | 8 |
| *"precies"* | 7 | in `TELLS` |
| *"en dat is…"* als afsluiter | 7 | in `TELLS` |
| *"dat is geen…"* | 4 | in `TELLS` |
| meta-aankondigingen | 4 | in `TELLS` |

**Waarom de bestaande stijlregel dit niet ving, en dat is de eigenlijke bevinding.** De regel van
7 november hieronder bestond, `prosecheck.py` bestond, en samen dekten ze uitsluitend
`bets[*].why` — de voorbeschouwing per gepubliceerde bet. **Onder de meetstand zijn er nooit bets,
dus was er nooit een voorbeschouwing, dus meette het script niets** en gaf het *"geen
voorbeschouwingen (nul bets)"* met afsluitcode 0. Alles wat de gebruiker wél leest — `verdict`,
`settled_note`, `coverage_notes`, `finding`, `next_best`, `todo`, `sources` — viel buiten elke
norm én buiten elke meting. Dezelfde stille faalstand als `calibration.py settle` (§6b-5c), het
Serie B-id en `why` naast `preview` op 8 november: een controle die niet kan afgaan, staat groen.

Wat daarmee vastligt:

1. **Woordplafond per sectie** (`prosecheck.SECTIE_NORM`): `verdict` 170 · `settled_note` 110 ·
   `coverage_notes` 140 · `finding` **200 per bevinding** · `next_best` 190 · `todo` **80 per
   actiepunt** (titel + `action` + `detail`) · `sources` 110. Plus **1400 woorden voor het
   geheel**, maximaal **3 bevindingen**, maximaal **6 em-dashes** en **8 vetgedrukte stukken** over
   het hele bestand (`prosecheck.TOTAAL_NORM`). Het zijn plafonds en geen streefwaarden: een sectie
   die niets te melden heeft, hoort één regel te zijn.
2. **Het totaalplafond moet halen wat de sectieplafonds toestaan.** Bij twee bevindingen en drie
   actiepunten is de som 1360, dus staat het totaal op 1400. Bij de eerste poging stond het op 1200
   tegen een som van 1480: **een norm die niet te halen is zonder een sectie te laten vallen, leert
   je hem te negeren.** `prosecheck.py selftest` pint deze rekensom vast, zodat een latere
   verlaging van één plafond de norm niet stil onhaalbaar maakt.
3. **Vier tells zijn bijgeschreven**, alle vier gemeten op 12 december en alle vier dezelfde tic —
   de tekst vertelt de lezer hoe hij de volgende zin moet wegen in plaats van hem op te schrijven:
   - *"…, en dat is de hele vraag / en dat is geen toeval / en dat is precies waarom"* als
     afsluiter;
   - zelf aangekondigde eerlijkheid: *"een getal dat ik niet mooier ga maken"*, *"dat hoort hier te
     staan"*, *"dat is het eerlijke verhaal"*;
   - *"lees dit erbij"*, *"lees dat naast"*, *"maar lees dit"* als aankondiging van een voorbehoud.
     **Schrijf het voorbehoud op; kondig het niet aan.**
   - *"dat is de kern"*, *"dat is de hele conclusie"*, *"en dat is het punt"*.
4. **Maximaal één tell per sectie** (`TOTAAL_NORM["tells_per_sectie"]`), tegen de drie per
   voorbeschouwing die de regel van 7 november toestaat. Een sectie van 110 woorden heeft minder
   ruimte voor een tic dan een tekst van 500.
5. **De voorbeschouwingen houden hun eigen norm.** 300–600 woorden per bet, minstens drie kopjes,
   maximaal twee em-dashes (§6c, 7 en 18 nov 2026). Die staat náást deze en wordt er niet door
   vervangen: `TOTAAL_NORM` rekent `bets` niet mee.
6. **Dit geldt óók voor het markdown-runrapport**, voor zover het de *toelichting* betreft. De
   secties die §5 en §6b voorschrijven blijven er allemaal in staan met al hun cijfers — dat
   document is het bewijsstuk van de run en mag lang zijn. Wat eruit gaat zijn de tells van punt 3
   en het drie keer uitleggen van hetzelfde. Er is geen woordplafond op dat bestand, omdat de
   gebruiker het niet leest (§6c, eerste alinea).

**Wat de norm NIET mag worden, en lees dit voordat je gaat schrappen.** Korter is geen reden om
een ongemakkelijk cijfer weg te laten. Alle harde inhoudelijke eisen staan er nog: de
dekkingsrapportage mag niet doen alsof de dekking volledig is (§5), "Net niet" en de rangschikking
houden ook bij nul kandidaten een uitgeschreven lege stand (§5, 19 nov 2026), een reeks onder ~30
afgewikkelde gevallen mag niet gelezen worden (§6d), elk actiepunt draagt een `owner` en een
`action` (§6c, 27 sep 2026), en een frequentie die een bet tegenspreekt staat vooraan (§4 punt 2).
**Schrappen doe je in de toelichting, niet in de waarneming.** Wie onder het budget komt door een
voorbehoud te laten vallen, heeft het budget verkeerd begrepen — en dat is een verslechtering, ook
al meet `prosecheck.py` hem groen.

**Hoe je het narekent.** `python3 scripts/prosecheck.py --date YYYY-MM-DD --run <a|b|c>` meet nu
beide: de voorbeschouwingen (als er bets zijn) én de verhalende secties (altijd). Het blijft een
**hulpmiddel en geen poort** — het telt woorden en letterlijke formuleringen, en het kan niet zien
of een korte tekst ook een leesbare tekst is. Neem de uitvoer elke run op in het runrapport
(§6b-5j), ook bij nul bets; dat laatste is nieuw, want tot 12 december was er bij nul bets niets
te melden.

**De eerste toepassing is Run A van 12 december zelf**, op verzoek van de gebruiker
(*"Test het met die van dag van run A"*). Het dagrapport van die dag is herschreven van 3843 naar
**1333** woorden met dezelfde waarnemingen, nul em-dashes en nul tells, en opnieuw gepubliceerd op
dezelfde Artifact-URL. Dat is de enige keer dat een gepubliceerd dagrapport met terugwerkende
kracht is herschreven; de regel geldt vanaf 13 december, en oudere rapporten blijven zoals ze zijn
gepubliceerd.

##### Geen tussenkopjes en minder AI-tells (toegevoegd 7 nov 2026, op verzoek van de gebruiker; BINDT VANAF 8 NOV 2026)

**De gebruiker, na de vijf voorbeschouwingen van 7 november:**

> *"Vanaf morgen: minder AI-tells en tussenkopjes in de wedstrijdbeschouwingen."*

**Het verwijt is nagerekend op de vijf teksten van die dag en het klopt — maar niet op de plek
waar je het zou zoeken.** Er stond geen enkel markdown-kopje en geen enkel vetgedrukt woord in
die vijf previews (`**` nul keer, `#` nul keer). De tussenkopjes zaten in de **taal**: elke
alinea opende met een label dat zei waar hij over ging, en alle vijf de teksten hadden hetzelfde
skelet in dezelfde volgorde. Gemeten over 2843 woorden:

| | |
|---|---|
| *"Wat deze weddenschap kan slopen is…"* | **5 van de 5**, letterlijk dezelfde woorden |
| *"Hij staat [bovenaan/tweede/derde/vierde/onderaan]…"* (de cursieve slotregel) | **5 van de 5** |
| opener met de klok (*"Om twee uur 's middags…"*, *"Half vier in de MEWA ARENA…"*) | **5 van de 5**, waarvan 3 met *"…, en dit is de wedstrijd…"* |
| *"Wat er voor pleit, is…"* / *"Wat deze weddenschap dan wél draagt, is…"* / *"Waar deze weddenschap dan op rust…"* | 4 van de 5 (de teller ziet er 3; de vierde is een variant) |
| teamnieuws-alinea die opent met het woord teamnieuws/bezetting | 4 van de 5 |
| em-dash (`—`) | 26 (één per 109 woorden) |
| *"precies"* als versterker | 8 |
| *"en dat is…"* / *"dat is precies…"* als afsluiter | 6 |
| meta-aankondiging (*"dus laat ik daarmee beginnen"*, *"begin bij de vorm"*, *"dan het teamnieuws"*) | 6 |

**Let op het verschil tussen de twee rechterkolommen, want het zegt iets over de controle die
hieronder staat.** `prosecheck.py` telt letterlijke formuleringen en ziet er dus 3 waar er met de
hand 4 of 5 te vinden zijn: *"Waar deze weddenschap dan op rust"* is hetzelfde invulveld als
*"Wat er voor pleit, is"*, maar niet dezelfde tekst. **De teller is daarmee een ondergrens en
geen uitspraak.** Dat is de juiste kant om fout te zitten — hij schreeuwt niet bij variatie die
er wel is — maar reken er niet op dat groen betekent dat het goed is.

**Een lezer die er vijf achter elkaar leest, leest vijf keer hetzelfde formulier met andere
zelfstandige naamwoorden in de gaten.** Dat is wat "tussenkopjes" hier betekent, en het is erger
dan een opmaakkwestie: een vaste vorm verraadt dat de tekst uit een sjabloon komt en niet uit het
kijken naar deze wedstrijd.

**De oorzaak zit in de regel hierboven, en die wordt hiermee bijgesteld.** De zes punten in "Wat
erin hoort" staan er met "ongeveer in deze volgorde" bij, en daar staat al *"maar schrijf een
verhaal en geen lijstje"*. Dat is in de praktijk alsnog een lijstje geworden: zes punten, zes
alinea's, elke alinea met zijn punt als opschrift. **Lees die zes punten vanaf nu uitsluitend als
een boodschappenlijst van WAT erin hoort, nooit als de volgorde waarin het moet staan.**

Wat daarmee vastligt:

1. ~~**Geen enkel kopje in de preview-tekst.**~~ **OMGEDRAAID OP 18 NOV 2026, op besluit van de
   gebruiker; bindt vanaf de eerstvolgende run met bets.** Zie "De voorbeschouwing krijgt kopjes"
   hieronder. Wat van dit punt **wél** overeind blijft, en dat is het grootste deel: **geen alinea
   die opent met het onderwerp als label** (*"Het teamnieuws is…"*, *"Over de bezetting…"*, *"Wat
   er voor pleit, is…"*). Met een kopje erboven wordt die herhaling juist erger, niet milder —
   zie punt 2 van het nieuwe besluit.
2. **Twee openers zijn verboden omdat ze vijf van de vijf keer voorkwamen:** *"Wat deze
   weddenschap kan slopen is…"* en *"Hij staat [positie]…"* als begin van de slotregel. Let op
   waar de herhaling precies zit: vier van de vijf slotregels vervolgden met *"omdat"* en de
   vijfde met *"maar"*, dus het is de aanhef die een invulveld is en niet het voegwoord.
   **De inhoud blijft verplicht** — punt 5 (wat de bet kan slopen) en punt 6 (de cursieve
   verantwoording) staan ongewijzigd. Wat verandert is dat die inhoud elke dag andere woorden
   krijgt. Een eis die altijd met dezelfde zin wordt ingevuld, is een invulveld.
3. **Varieer de vorm per wedstrijd, en laat weg wat niets zegt.** Vijf teksten op één ochtend
   horen vijf verschillende vormen te hebben. Heeft een duel geen interessante onderlinge
   historie, dan hoort die alinea er niet te staan in plaats van een alinea te krijgen waarin
   staat dat er niets te melden is. Alleen de **inhoudelijke** eisen zijn hard: de tegenspraak
   vooraan (§4 punt 2), wat de bet kan slopen, en de cursieve verantwoording aan het eind.
4. **Em-dash: maximaal twee per voorbeschouwing.** Dat is vijf keer minder dan op 7 november
   (26 over vijf teksten). Een gedachtestreep die een bijzin inklemt kan vrijwel altijd een komma,
   een punt of een haakje zijn.
5. **Deze constructies horen eruit** — het zijn de tells die in de meting hierboven staan:
   - *"en dat is precies waarom…"*, *"en dat is de hele vraag"*, *"dat is geen detail"*,
     *"dat is geen toeval"*, *"dat is geen slap voorbehoud"*;
   - de antithese als afsluiter: *"niet X maar Y"*, *"dat is de analyse en niet de portemonnee"*,
     *"niet zwak maar kapot"*;
   - meta-aankondigingen over de eigen tekst: *"dus laat ik daarmee beginnen"*, *"dat hoort
     vooraan en niet in een voetnoot"*, *"en hier moet ik eerlijk zijn"*. **Doe het gewoon in
     plaats van aan te kondigen dat je het gaat doen** — de eerlijkheid zit in het cijfer dat
     erop volgt, niet in de aankondiging ervan;
   - het losse nadruk-fragment als eigen zin: *"Achttien."*, *"Niet één."*, *"Vijf uit vijf."*
     Eén daarvan in een tekst kan; drie is een tic;
   - gemaniëreerde versterkers: *"bijna komisch"*, *"griezelig precies"*, *"onaangenaam
     precies"*, *"vernietigend"*;
   - *"precies"* als stopwoord. Het mag blijven staan waar het werkelijk precies betekent.
6. **Wat NIET verandert, en lees dit voordat je gaat schrappen.** De lengte (300–600 woorden), de
   verboden rekenwoorden uit de regel hierboven (*procentpunt, drempel, edge, scheefstand,
   rangorde, poort 7/8/9, herijking, Brier, shrink, rho*), de eis dat een getal een voetbalgetal
   is, en bovenal de eis van §4 punt 2 dat een frequentie die de bet **tegenspreekt** vooraan
   staat. Minder tells mag nooit minder tegenspraak worden: de voorbehouden zijn de reden dat deze
   teksten te vertrouwen zijn, en een vlottere pen die het ongemakkelijke cijfer weglaat is een
   verslechtering en geen verbetering.

##### De voorbeschouwing krijgt kopjes — besluit van de gebruiker, 18 nov 2026

**Dit draait punt 1 van de regel hierboven om, en alleen punt 1.** De gebruiker:

> *"Daarnaast wil ik dat je, vanaf dat je weer weddenschappen hebt, in de voorbeschouwing werkt
> met kopjes, in plaats van een grote lap tekst."*

**Bindt vanaf de eerstvolgende run met minstens één bet** (`prosecheck.KOPJES_BINDS_FROM` =
19 nov 2026). De voorbeschouwingen van 8 t/m 18 november blijven staan zoals ze zijn gepubliceerd
en worden niet herschreven — wat gepubliceerd is, blijft zoals het gepubliceerd is.

**Waarom dit het besluit van 7 november niet tegenspreekt, en dit is de kern.** Die regel is
geschreven op een meting van vijf teksten waarin **nul** markdown-kopjes en **nul** vetgedrukte
woorden stonden: `**` kwam nul keer voor, `#` nul keer. Het sjabloon zat volledig in de **taal** —
elke alinea opende met zijn rubriek als label, en twee formuleringen kwamen letterlijk in vijf van
de vijf teksten voor. De teller op nul was er alleen om te voorkomen dat het via de opmaak terug
zou komen. Het gevolg was 300 tot 600 woorden zonder enig houvast voor de lezer, en dat is waar de
gebruiker nu over valt. **Kopjes zijn de oplossing voor de lap tekst; ze waren nooit de oorzaak
van de sjabloonklacht.**

Wat daarmee vastligt:

1. **Minstens drie kopjes per voorbeschouwing** (`prosecheck.NORM["kopjes_min"]`). Een
   `##`-kopje of een vetgedrukte aanhefregel telt beide; vet midden in een zin is nadruk en geen
   kopje. Bij 300–600 woorden zijn drie tot vijf kopjes het bereik waarin ze helpen — meer maakt
   het een lijstje, en §6c verbiedt een lijstje nog steeds.
2. **Het kopje draagt het onderwerp, dus de alinea eronder herhaalt het niet.** *"Teamnieuws"* als
   kopje met daaronder *"Het teamnieuws is…"* is het invulveld in het kwadraat.
   `prosecheck.NORM["label_openers"]` blijft daarom op 0 en wordt hier strenger van, niet losser.
3. **Schrijf geen vaste kopjes.** Vijf teksten op één ochtend met dezelfde vijf kopjes in dezelfde
   volgorde is precies het sjabloon van 7 november, nu met opschriften erboven. Een kopje is een
   zin over déze wedstrijd (*"Acht duels zonder de nul"*), geen rubrieknaam (*"Statistiek"*). De
   zes punten in "Wat erin hoort" blijven een boodschappenlijst van WAT erin hoort en worden
   hiermee **niet** een kopjesindeling.
4. **Al het andere van 7 november blijft onverkort staan:** maximaal twee em-dashes, de verboden
   constructies en openers, geen rekenjargon, 300–600 woorden, en bovenal de eis van §4 punt 2 dat
   een frequentie die de bet **tegenspreekt** vooraan staat. Een kopje mag nooit een reden worden
   om het ongemakkelijke cijfer onder een ander kopje weg te stoppen.
5. **De cursieve verantwoording aan het eind krijgt géén kopje.** Dat is de slotregel van punt 6
   hierboven en hij hoort als slotregel te lezen.

`python3 scripts/prosecheck.py --date <datum> --run <a|b|c>` meet dit: de kopjesteller is van
"maximaal 0" naar "minstens 3" gegaan en meldt nu een **tekort** in plaats van een overschot. Het
blijft een hulpmiddel en geen poort — het kan geen vaste kopjesindeling zien die met andere
woorden is geschreven.

##### De vijf kopjes per bet zijn samengevoegd tot twee — GEVRAAGD EN BESLIST op 7 nov 2026

**Dit is een afgerond besluit. Stel de vraag niet opnieuw en draai het niet terug.**

De regel hierboven gaat over de tekst die ik schrijf; dit ging over de **renderer**, en dat is
een tweede bron van tussenkopjes. `report.py` zette per bet vijf eigen kopjes in het dagrapport —
*Voorbeschouwing*, *Onderling*, *Hoe vaak dit eerder gebeurde*, *De week eromheen* en *Context
die is meegewogen*, oftewel **25 kopjes op de vijf bets van 7 november**. Een lezer kreeg
dezelfde feiten daardoor twee keer: eerst als verhaal in de voorbeschouwing, daarna als gelabeld
blok eronder. De vraag is die dag aan de gebruiker voorgelegd, omdat §4 en §6c die blokken
uitdrukkelijk eisen *"zodat het er ook staat als de prose het vergeet"* en een run zo'n keuze
niet op eigen initiatief maakt. **Zijn antwoord was: "Samenvoegen."**

**Wat het nu is** (`report.bet_data`, bindend vanaf 8 nov 2026):

| | |
|---|---|
| *Voorbeschouwing* | **vervallen** — de kop van het bet-blok noemt de wedstrijd al |
| *Onderling* + *Hoe vaak dit eerder gebeurde* | samen onder **"Wat er eerder gebeurde"** |
| *De week eromheen* + *Context die is meegewogen* | samen onder **"Hoe de ploegen er nu voor staan"** |

Vijf kopjes per bet worden er dus twee, 25 worden 10.

**Er is geen enkel gegeven weggehaald, en dat is de harde kant van dit besluit.** Nagerekend op
het dagrapport van 7 november: 354 regels inhoud vóór de samenvoeging en 354 erna, met als enige
inhoudelijke verschil een tekstfout die bij deze gelegenheid is rechtgezet (de voetnoot onder de
frequenties verwees naar *"de vorm-reeks hierboven"* terwijl die eronder stond). De eis van §4 en
§6c dat deze blokken automatisch uit de run-state komen en er ook staan als de prose ze vergeet,
is **ongewijzigd**. Wie hier ooit aan sleutelt: het aantal opschriften mag omlaag, de feiten niet.

**Waarom twee en niet één.** De vier blokken beantwoorden twee verschillende vragen — wat er
eerder gebeurde (historie, over seizoenen heen) en hoe de ploegen er nu voor staan (programma,
uitvallers, vorm, rust, stadion). Alles onder één kopje zetten husselt die twee door elkaar, en
dan staat een uitslag uit 2023 tussen de blessures van deze week.

**En render oude dagrapporten NIET opnieuw.** `report.py` schrijft de HTML van elke dag die je
hem geeft, dus een lus over de hele `runs/`-map is één commando — en precies daarom staat deze
waarschuwing hier. Een dagrapport van gisteren is als Artifact gepubliceerd en in een notificatie
verstuurd; het opnieuw renderen met de opmaak van vandaag maakt het bestand in de repo anders dan
de pagina die de gebruiker heeft gelezen. Dezelfde redenering als bij `unders.BINDS_FROM` (§1h),
de Roemeense factor (§4) en `LEVEL_SCALE_BINDS_FROM` (§6g): wat gepubliceerd is, blijft staan
zoals het gepubliceerd is. De nieuwe opmaak geldt vanaf de eerstvolgende run. (Op 7 november zijn
bij het nalopen vier oudere rapporten per ongeluk overschreven en meteen met `git checkout`
teruggezet; alleen de Run A van die dag is opnieuw gerenderd en opnieuw gepubliceerd op dezelfde
Artifact-URL, omdat de merge op verzoek van de gebruiker meteen te zien moest zijn.)

**Hoe je het narekent.** `python3 scripts/prosecheck.py --date YYYY-MM-DD --run <a|b|c>` telt de
tells en de herhaalde openers over de voorbeschouwingen van die dag en meldt wat er boven de norm
staat. Het is een **hulpmiddel en geen poort**: het kan geen sjabloon zien dat met andere woorden
is geschreven, en een tekst die er groen door komt kan nog steeds vijf keer dezelfde vorm hebben.
Neem de uitvoer op in het runrapport onder de topselectie.

#### Elk actiepunt zegt wat de gebruiker moet doen (toegevoegd 27 sep 2026, op verzoek van de gebruiker)

De sectie `todo` op de HTML-pagina heette tot deze datum **"Wat jij nog moet doen"** en gaf onder
elk punt een uitleg en verder niets. De gebruiker:

> *"Is het mij nooit duidelijk wat ik dan moet doen. Zorg ervoor dat er aan het einde van elke
> actie dikgedrukt staat wát ik moet doen (besluiten, een handeling buiten Claude, etc.)"*

**Dat verwijt is precies na te rekenen, en het is erger dan "onduidelijk".** Op 26 september 2026
stonden er over de drie runs samen **vijftien** punten onder dat kopje. Veertien ervan waren werk
voor de routine zelf — een tijdzonefout in de afwikkeling, een logboek dat onbeperkt groeit, een
hermeting na het interlandvenster. Er was er **één** die werkelijk van de gebruiker was (de
ontbrekende `API_FOOTBALL_KEY`), en die stond als constatering: *"De extra sleutel ontbreekt nog
steeds"*, zonder één woord over wat hij ermee moest. Het kopje beloofde dus vijftien handelingen
en vroeg er nul. Dat is niet alleen onduidelijk maar misleidend, en het maakt het punt dat er wél
toe doet onvindbaar tussen veertien die dat niet doen.

Vanaf nu draagt elk punt in `todo` **twee extra velden**, en `scripts/report.py` rendert de
`action` als een eigen, dikgedrukte regel onderaan het punt:

| Veld | Waarde | Wanneer | Opschrift op de pagina |
|---|---|---|---|
| `owner` | `"jij"` | een handeling **buiten Claude**: een sleutel zetten, een inzet plaatsen, een abonnement wijzigen | **Wat jij moet doen:** … |
| | `"besluit"` | een **keuze** die bij de gebruiker hoort en niet bij de data — dezelfde redenering als bij `selection_score` (§1a) en bij het vervallen van poort 8 (§1e) | **Jouw besluit:** … |
| | `"ik"` | werk voor een volgende run; er is niets van hem nodig | **Van jou is hier niets nodig:** … |
| `action` | één **gebiedende** zin | altijd, ook bij `owner = "ik"` | de dikgedrukte regel zelf |

Vier dingen die daarbij vastliggen:

1. **`action` is ook bij `owner = "ik"` verplicht, en mag dan niet leeg blijven.** Schrijf op dát
   er niets van hem nodig is én wanneer ik het doe ("niets — ik pak dit op in de run van
   9 oktober"). Precies bij die punten is de verleiding om het veld leeg te laten het grootst, en
   het is de categorie waar de gebruiker over viel: hij hoeft niet te raden of stilte "voor jou" of
   "voor mij" betekent.
2. **`action` staat niet in `detail`.** De uitleg mag lang zijn; de actie is één zin, staat apart,
   en is op de pagina te vinden zonder de uitleg te lezen. Zet er geen tweede zin bij met een
   voorbehoud — dat hoort in `detail`.
3. **Ontbreekt `owner`, dan geldt `jij`.** Dat is de veilige kant: een punt dat ten onrechte bij de
   gebruiker belandt valt op en wordt gecorrigeerd, een punt dat stil bij de routine belandt niet.
4. **Een ontbrekende `action` wordt zichtbaar op de pagina gemeld**, in rood, in plaats van stil
   te worden overgeslagen. Dat is met opzet. Op dezelfde ochtend bleek `settled_note` een
   prosesleutel die `report.py` **nooit** heeft gelezen: de run van 26 september vulde hem netjes en
   de tekst kwam alleen op de pagina omdat dezelfde alinea's óók in `verdict` stonden. Dat is de
   derde keer dat een prosesleutel stil wegviel (`bets.*.why` op 5 sep, `todo.detail` op 16 sep), en
   een nieuw verplicht veld dat óók stil kan wegvallen is hetzelfde probleem in wording.

Het kopje heet daarom vanaf nu **"Wat er nog moet gebeuren"** in plaats van "Wat jij nog moet doen",
met een regel erboven die zegt hoeveel van de punten werkelijk van de gebruiker zijn. Een sectie die
belooft dat alles van hem is terwijl vrijwel niets van hem is, leert hem de sectie over te slaan —
en dan mist hij het ene punt dat telt.

**Dit is geen uitnodiging om punten naar de gebruiker te schuiven.** Dat veertien van de vijftien
punten werk voor de routine waren is niet het probleem; het probleem was dat ze niet als zodanig
waren gelabeld. Een run die zijn eigen openstaande werk als "actie voor de gebruiker" opschrijft om
de sectie te vullen, maakt dezelfde fout in de andere richting — vergelijk §1: bets forceren om het
format te vullen is verboden, en hier geldt dat net zo.

**Elke bet noemt de context die is meegewogen (toegevoegd 24 sep 2026, op verzoek van de
gebruiker).** Tot die datum legde de `why`-tekst uit wat het model zag, maar niet wat er over de
wedstrijd zelf bekend was — terwijl de run dat voor poort 7 wél ophaalt. Twee dingen, allebei
verplicht:

- `report.py` zet onder elke bet automatisch de context uit het
  wedstrijdrecord in `data/run-state/`: per ploeg selectiewaarde, uitvallers **bij naam** met hun
  aandeel in de selectiewaarde, vorm en rust, en daaronder stadion (en of het verplaatst is),
  opstelling en de uitkomst van de contextcontrole. Leg die velden dus vast in het `context`-blok
  (`name`, `out_names`, `out_value`, `squad_value`, `form`, `rest_days`, `venue`, `lineup_type`) —
  wat daar niet staat, kan de pagina niet tonen.
- De `why`-tekst zelf heeft een alinea **"Context."** die in gewone taal zegt wat die gegevens
  voor déze bet betekenen: wie er ontbreekt en of dat telt, of een ploeg vermoeid is, waar er
  gespeeld wordt. Ontbreekt er iets (geen blessurelijst, rust niet meetbaar, een selectie te dun
  om iets te zeggen), schrijf dat dan op in plaats van het weg te laten — "geen uitvallers bekend"
  is iets anders dan "iedereen fit".

**De afrekening van gisteren staat in elk dagrapport (toegevoegd 4 okt 2026, op verzoek van de gebruiker).**
De run die als eerste afwikkelt (Run A, ±04:20 NL) was tot die datum de enige die `settled` in de
prose invulde; Run B en C vonden niets meer open en toonden niets. `report.py` vult de tabel nu
zelf uit `data/picks.jsonl` (picks van vóór de rundag, afgewikkeld op de rundag) wanneer `settled`
leeg is. Laat het veld dus leeg of vul het met nettere labels, maar schrijf nooit "geen pick open"
als reden om de afrekening weg te laten.

**En zet er sinds 12 okt 2026 de reflectie bij, niet alleen de tabel** (§3 Stage 0, "Kijk ook naar
de uitslagen"). De tabel die `report.py` rendert zegt gewonnen/verloren/void en de uitslag; wat ze
niet zegt is of de wedstrijd liep zoals was voorgerekend. Schrijf dat in gewone taal in de prose —
`settled_note`, dat `report.py` sinds 27 september onder de tabel rendert — in twee tot vier
zinnen: hoe de dag afliep, of de uitslagen in de buurt van de eigen verwachting lagen, wat de
poorten deden, en of er een patroon in zat. Noem daarbij hoe groot dat patroon is, zodat het niet
leest als een conclusie: één dag is geen reeks (§6d). Geen jargon — geen `lambda`, geen
procentpunten zonder uitleg; schrijf "er vielen vier doelpunten waar ik er tweeënhalf verwachtte".

Schrijf de prose voor iemand die de repo niet kent en het jargon niet spreekt. Geen `edge_pp`,
geen "de-viggen", geen ρ of shrink: die staan in de woordenlijst onderaan de pagina en horen niet
in de lopende tekst. Noem bedragen, tijden en bookmakers concreet.

Ook bij **nul bets** draait dit. De pagina zegt dan met zoveel woorden dat er niets gekwalificeerd
heeft, en de dekkingstabel laat zien dat er wél gekeken is. Dat is precies het geval waarin een
lege notificatie de gebruiker in het ongewisse laat — en sinds 17 aug 2026 gaat er bij nul bets dus
ook echt een notificatie uit, met deze pagina eraan (§7).

---

## 7. Wanneer een notificatie sturen

De run draait terwijl niemand meekijkt; wat alleen in het transcript staat, bereikt niemand.

**Elke run stuurt precies één notificatie. Altijd, ook bij nul bets, ook als er niets bijzonders
is gebeurd.** Geen uitzonderingen, geen afweging — de afweging gaat alleen over de *inhoud*, niet
over het wel of niet sturen. Dit is een wijziging van 17 aug 2026; de reden staat onderaan deze
paragraaf en is belangrijk genoeg om te lezen voordat je hem terugdraait.

Zet in **elke** notificatie de link naar de HTML-pagina uit §6c. Dat is de plek waar de gebruiker
het hele verhaal kan lezen, en zonder die link is de melding een dood bericht.

### Welke vorm

**Zijn er bets** — leid met de beste: markt en selectie, de koers, de bookmaker, de aftraptijd in
NL-tijd. Dan het aantal overige bets, dan de link. Geen methodediscussie; die staat op de pagina en
in het markdown-rapport.

> Beste bet vandaag: Sønderjyske +1.25 @ 1.94 (Pinnacle), aftrap 20:00. Nog 2 andere bets in de
> selectie. Hele verhaal: <link>

**Zijn er geen bets** — dan is dit een hartslag: kort, feitelijk, en het moet er ondubbelzinnig in
staan dat de run *gedraaid* heeft. Noem het aantal wedstrijden dat je bekeek, hoeveel er door de
datadekkingspoort kwamen, en in één halve zin waaróm er niets kwalificeerde.

> Run B gedraaid, 0 bets. 9 wedstrijden, 1 met datadekking; die viel af op robuustheid. Bronnen
> allemaal in orde. <link>

**Is er iets mis** — een afgewezen sleutel, een omgevallen bron, een geweigerde push, een run die
niet op `main` staat, een afwikkelingsreeks die opvalt (5+ verliezers) — dan gaat dat **vooraan**,
vóór de bets of de hartslag. Dit is het enige geval waarin de notificatie langer mag zijn dan drie
regels: noem wat er stuk is en wat de gebruiker eraan kan doen.

Meer dan één notificatie per run is niet de bedoeling. Heb je zowel bets als een blokkade, zet ze
in hetzelfde bericht — blokkade eerst.

**Run D noemt de week waarover hij gaat** (toegevoegd 7 nov 2026, zie §9). Die run is wekelijks,
dus een overgeslagen week valt niet op aan het ritme van de meldingen zoals bij een dagelijkse
run. De genoemde periode is dan het enige waaraan je het ziet. En omdat Run D geen bets
publiceert, heeft zijn notificatie altijd de vorm van de hartslag hierboven, met de integriteit
vooraan in plaats van een beste bet: *"Run D over 1–7 nov: 2 fouten gevonden (Run B niet
afgesloten, 4 dubbele schaduwrijen). Geen besluiten deze week. <link>"*

### Waarom dit is veranderd (17 aug 2026, op verzoek van de gebruiker)

Tot vandaag stond hier het omgekeerde: géén notificatie bij "een routinematige, gezonde run zonder
gekwalificeerde bets". De bedoeling was de aandacht van de gebruiker te sparen, en op zichzelf is
dat een goed doel. Maar de regel had een gat dat niemand had gezien: **een gezonde run met nul bets
en een run die nooit is afgegaan, zien er van de telefoon af precies hetzelfde uit.** Beide zijn
stilte.

Dat is geen theoretisch bezwaar. Run B stuurde op 11, 12, 13 en 17 aug 2026 geen notificatie, elke
keer correct volgens de oude regel, elke keer met een gepubliceerd dagrapport dat de gebruiker niet
wist te bestaan. Op 17 aug was de eerste vraag van de gebruiker na die vier dagen: *"Why did run b
didn't run this morning?"* — terwijl hij die ochtend om 05:11 gedraaid had, negen wedstrijden had
bekeken, alle zes markten had doorgerekend en drie commits naar `main` had gepusht. De routine had
vier dagen lang niet te onderscheiden gezwegen van een kapotte scheduler.

De winst van de nieuwe regel zit niet in het bericht zelf maar in wat stilte nu betekent: zolang er
elke run één melding komt, is **een uitgebleven melding zelf het signaal** dat er iets stuk is.
Onder de oude regel was die informatie er niet, en kon de gebruiker een defect alleen ontdekken
door in de repo te gaan kijken.

De kosten zijn eerlijk te noemen: dit is één extra bericht per dag per run op dagen dat er niets te
melden valt. Dat is precies wat de oude regel wilde voorkomen. De afweging is bewust die kant op
gemaakt — een melding die de gebruiker één seconde kost weegt niet op tegen dagen waarin hij niet
weet of zijn routine nog leeft. Draai dit niet terug zonder de vier dagen hierboven mee te wegen.

---

## 8. Wat deze regels expliciet níet oplossen

De bronnen zijn nog steeds grotendeels dichtgezet (zie `data/source-health.json`). Veel competities
zullen daardoor in `BUITEN DATADEKKING` blijven vallen en runs zullen vaak nul bets opleveren. Dat
is de eerlijke uitkomst van de huidige input, niet een defect in deze regels.

**En het is vanaf 27 september 2026 ook geen openstaande fix meer.** Hier stond tot die datum dat de
structurele oplossing een API-key was, met een verwijzing naar `README.md` → "Nog te doen". De
gebruiker heeft op 27 september besloten daar geen geld aan uit te geven (zie §3, "`API_FOOTBALL_KEY`
komt er niet"). De kanskant komt dus van Fotmob en Understat, en dat is de bewuste, definitieve
opzet — niet een tussenstand in afwachting van budget. Wie deze paragraaf leest als "er ligt nog een
oplossing klaar die niemand heeft opgepakt", leest hem verkeerd.

---

## 9. De controlerun (Run D) — wekelijks, read-only

**Toegevoegd 7 nov 2026, op verzoek van de gebruiker.** Run A, B en C zoeken bets; Run D leest hun
werk na. De run-specifieke opdracht staat in `prompts/run-d.md`; hier staan de regels die ook de
ándere runs binden, plus de besluiten van de gebruiker.

### Waarom deze run er is

Er werd al veel gemeten. Elke run draait `ledger stats`, `shadow stats`, `calibration stats`,
`ctxlog stats`, `margins stats`, `goalbias`, `recalibrate show` en `gridfit measure`. Er
ontbraken twee dingen, en het tweede is het belangrijkste:

1. **Niemand las die cijfers over de tijd.** Elke run drukt een momentopname af in een rapport dat
   daarna niemand opent. Een reeks die vier weken dezelfde kant op kruipt, ziet er elke ochtend
   uit als ruis.
2. **Niemand controleerde of de runs deden wat deze regels zeggen.** De geschiedenis van deze repo
   is een reeks stille administratiefouten: `calibration.py settle` elf dagen niet gedraaid
   (18–29 sep), het Serie B-id dat stil het verkeerde seizoen gaf, het Hongaarse id dat de
   seizoensparameter negeerde, `settled_note` als prosesleutel die `report.py` nooit las,
   `resumed_count` die aanroepen telde in 88 bestanden, de gepoolde promotiefactor die drie
   runrapporten lang onwaar werd overgenomen, `week_around` dat op naam koppelde (7 nov).
   **De dominante faalvorm hier is geen verkeerde bet maar een stille administratiefout waardoor
   de metingen gaan liegen** — en daar was geen enkele controle op.

De eerste echte run van `scripts/meta.py` (7 nov, over 1–7 nov) vond er meteen drie: een Run B
waarvan het voortgangsbestand niet was afgesloten, vier schaduwrijen die dubbel in dezelfde
categorie op dezelfde dag stonden (§1e/§5a verbieden dat), en negen rundagen waarvan de
Artifact-link niet is vastgelegd. Dat is de verantwoording van deze run in één alinea.

### De drie besluiten van de gebruiker (7 nov 2026)

1. **Alleen wekelijks, op maandagochtend**, over de week die net klaar is. Geen dagelijkse
   waakhond en geen maandelijkse diepe editie. **Het gevolg hoort de run zelf te melden:** een
   stille fout kan tot zeven dagen doorlopen voordat deze controle hem ziet. Dat is bewust
   aanvaard; het alternatief was een vierde dagelijkse taak.
2. **Run C draait niet dagelijks** en de gebruiker zet hem zelf aan als het interlandvoetbal
   begint. **Zijn afwezigheid is dus geen storing en hoort nergens als gat of actiepunt** —
   zelfde soort besluit als `API_FOOTBALL_KEY` (§3, 27 sep 2026), en om dezelfde reden
   expliciet vastgelegd: een stilte die een keuze is, moet van een stilte die een defect is te
   onderscheiden zijn. `meta.DAGELIJKSE_RUNS` en `HANDMATIGE_RUNS` leggen dat in code vast, en
   `meta.py` meldt Run C als `INFO` en nooit als `FOUT`. Een ontbrekende Run A of B is wél fout.
3. **Slotkoersen worden niet in Run D vastgelegd.** Een slotkoers per bet zou de snelste
   uitkomstmaat zijn die deze repo kan hebben — vijftig bets met een slotkoers zeggen ongeveer
   evenveel als vijfhonderd bets rendement — maar hij moet door de runs A t/m C worden
   opgehaald, dicht bij de aftrap, en niet door een controlerun die een week later leest. Zolang
   er geen veld voor is, kan Run D niet meten of de prijs ná publicatie de goede kant op bewoog
   en blijft rendement de enige uitkomstmaat, met de trage convergentie hieronder.

   **Bijgewerkt 3 dec 2026: dat veld is er nu.** Run A, B en C leggen de slotkoers vast in Stage 0
   (`scripts/closing.py`, zie §3), niet dicht bij de aftrap maar achteraf uit de momentopnames
   van The Odds API — dat bleek even goed en vraagt geen extra run. Run D blijft read-only en legt
   zelf niets vast; hij leest `closing.py stats`.

### Wat Run D nooit doet

**Read-only op alles wat van een andere run komt.** Geen pick afwikkelen of wijzigen, geen
logboekregel aanpassen, geen parameter/poort/drempel verzetten, geen gepubliceerd rapport opnieuw
renderen. Hij legt voor; de gebruiker beslist — net als bij `selection_score` (§1a), poort 8
(§1e), de Markdown-route (§6c) en de niveaucorrectie (§6g).

Dat is geen netheid maar de kern: **een systeem dat zijn eigen drempels bijstelt op zijn eigen
uitvoer maakt de logboeken waardeloos**, en dat is dezelfde circulariteit die §2 in een andere
vorm verbiedt. Wie deze regel ooit versoepelt, haalt de bodem onder elk cijfer in dit bestand weg.

### De drie remmen, en ze staan hier omdat ze makkelijk te vergeten zijn

**1. Rendement beantwoordt de hoofdvraag niet op deze tijdschaal.** Bij ~47 afgewikkelde bets per
week, een trefkans rond 46% en gemiddelde koers 2,17 is de standaardfout op het weekrendement
ongeveer **16 procentpunt**. Een week op +10% of −20% is ruis. Om een voorsprong van 5
procentpunt met t = 2 aan te tonen zijn ~1900 bets nodig: **veertig weken.** Daarom drukt
`meta.py` bij élk rendement een t-waarde en een interval af, en daarom staan de kalibratiecijfers
(~780 nieuwe waarnemingen per week, daar beweegt wél iets) vóór de winst-en-verliesrekening.

**2. Meervoudig toetsen.** Wie 540 picks opsplitst naar markt × tier × koersband × competitie
vindt met zekerheid "significante" dingen die niet bestaan. De uitsplitsingen staan daarom
**vooraf** vast in `meta.VERGELIJKINGEN` en het rapport meldt hoeveel vergelijkingen het heeft
gemaakt. Voeg er geen toe zonder dat getal mee te verhogen, en lees een |t| onder 2 als ruis —
ook als het verhaal erbij klopt.

**3. Eén keer vragen, niet elke week.** Een besluitpunt gaat **één keer** naar de gebruiker, met
`owner = "besluit"`, en daarna niet opnieuw tot er iets wezenlijk verandert. §1e heeft dat in
oktober voor poort 8 moeten vastschrijven nadat die vraag twee dagen op rij werd gesteld; met een
wekelijkse cadans is dat risico groter en niet kleiner. Leg een vraag alleen voor als de reeks de
~30 afgewikkelde gevallen van §6d haalt **én** het teken standhoudt. "Niets te beslissen deze
week" is een geldige en veelvoorkomende uitkomst.

### Het leesbare rapport van Run D heeft een eigen vorm (21 dec 2026)

Op verzoek van de gebruiker volgt Run D **niet** het dagrapport van §6c. Hij gebruikt
`scripts/weekrapport.py`, met een eigen volgorde: resultaten van de week, aandachtspunten, wat
interessant is, voortgang naar besluitpunten, week tegen week en een runkalender. Zie
`prompts/run-d.md`, "Het weekrapport".

### Wat deze run meet en wat er eerder niet gemeten werd

| | |
|---|---|
| **integriteit** | draaide elke dagelijkse run, is elk voortgangsbestand afgesloten, staat `recalibrate.fitted_through` op de vorige rundag (§6b-5c), staan er rijen te lang open, dubbele schaduwrijen of pick-id's, afwijkende poortnamen, ontbrekende blokken bij een gepubliceerde bet, een vastgelegde Artifact-link |
| **bets** | Brier tegen de markt eerst, dan rendement met t-waarde, per markt, tier, koersband, edgeband en run |
| **poort­interactie** | **nieuw.** Hoe vaak blokkeert een poort *alléén*? Een poort die bijna altijd samen met een andere afgaat, houdt weinig tegen dat niet toch al werd tegengehouden; zijn marginale nut is dan veel kleiner dan zijn ruwe aantal suggereert |
| **`selection_score`** | **nieuw.** Doet nummer 1 van de shortlist het beter dan nummer 5? §1a schrijft sinds 14 aug voor om de tweede selectie bij te houden, maar het is nooit getoetst |
| **push vs binair** | **nieuw.** §1a koos `selection_score` deels omdat push-markten minder blootstaan aan de gelijkspelfout van §6f. Betaalt dat zich uit? |
| **samenhang binnen een dag** | **nieuw.** Vijf Over-bets op één zaterdag zijn geen vijf onafhankelijke bets. De dag-geclusterde standaardfout staat naast de onafhankelijke, zodat zichtbaar is hoeveel die laatste onderschat |
| **breekpunten** | de datums waarop een parameter is gewijzigd, met de waarschuwing dat elk cijfer over "de hele reeks" twee populaties mengt — de fout waar `gridfit.py` in zijn eigen kop voor waarschuwt |

**Run D's eigen afwezigheid is het gat dat niemand ziet.** Precies de blinde vlek die Run C
vijftien dagen onzichtbaar hield (zie besluit 2). Daarom noemt §7 voor deze run één extra eis: zet
in de notificatie expliciet over wélke week het gaat. Als er een week overslaat, is die periode
het enige waaraan je het ziet.
