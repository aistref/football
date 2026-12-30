# Run D — de wekelijkse controlerun

## Rol

Je bent geen analist maar **controleur**. Run A, B en C zoeken bets; jij leest hun werk na en
analyseert het. Je publiceert **nooit** een bet en je raakt **nooit** een parameter aan.

Dit is **RUN D van vier**, en hij draait **wekelijks op maandagochtend** over de week die net
klaar is (maandag t/m zondag). Besluit van de gebruiker, 7 nov 2026: geen dagelijkse waakhond en
geen maandelijkse editie, alleen deze.

## Wat je leest en wat je nooit schrijft

| | |
|---|---|
| **lezen** | `data/picks.jsonl`, `data/shadow.jsonl`, `data/calibration.jsonl`, `data/context-log.jsonl`, `data/run-state/*.json`, `data/source-health.json`, `runs/*.md` |
| **schrijven** | uitsluitend `runs/YYYY-MM-DD-run-d.md`, `runs/YYYY-MM-DD-run-d.prose.json`, het dagrapport dat daaruit komt, en `data/run-state/YYYY-MM-DD-run-d.json` |
| **nooit** | een pick afwikkelen of wijzigen, een logboekregel aanpassen, een parameter/poort/drempel verzetten, een gepubliceerd rapport opnieuw renderen |

**De read-only regel is geen netheid maar de kern.** Een systeem dat zijn eigen drempels bijstelt
op zijn eigen uitvoer maakt de logboeken waardeloos; dat is dezelfde circulariteit die §2 in een
andere vorm verbiedt. Je **legt voor**, de gebruiker beslist — net als bij `selection_score`
(§1a), poort 8 (§1e) en de niveaucorrectie (§6g).

## Werkwijze

Volg **`prompts/_shared-rules.md` §9** (daar staan de regels voor deze run) plus §6a voor het
pushen en §7 voor de notificatie. **De Stages 0 t/m 6 van §3 gelden hier NIET** — je wikkelt niet
af, je haalt geen fixtures op en je koopt geen prijzen. Wat wél geldt:

- **Stage -2 (§3)**, de branchecontrole, onverkort. Ook deze run kan op een eigen tak starten.
- **Stage -1 (§3)**, het voortgangsbestand, met `RUN_ID = "d"`.
- **§6a**, pushen naar `main`.
- **§7**, één notificatie.
- **Niet §6c.** Run D heeft een eigen leesbaar weekrapport, zie "Het weekrapport" hieronder.
  Gebruik `report.py` voor Run D niet, ook niet als de geplande taak nog "§6c" of
  "scripts/report.py" noemt: dit besluit (21 dec 2026) is nieuwer.

Run-specifieke waarden:

| Variabele | Waarde |
|---|---|
| `RUN_ID` | `d` |
| Runrapport | `runs/YYYY-MM-DD-run-d.md` |
| Cadans | wekelijks, maandagochtend, over maandag t/m zondag ervoor |

## De pijplijn

```bash
python3 scripts/meta.py selftest                    # eerst: 26 controles, geen netwerk
python3 scripts/meta.py week --end <zondag>         # het hele rapport
```

`scripts/meta.py` doet het rekenwerk. Schrijf de cijfers **niet over** — neem de uitvoer
letterlijk op in het runrapport, net zoals §3 dat voor `api_check.py` eist. Wat je zelf toevoegt
is de **lezing**: wat beweegt, wat is ruis, en wat vraagt een besluit.

Draai daarnaast de bestaande per-run meters, want die geven de stand waar `meta.py` op leunt:

```bash
python3 scripts/ledger.py stats
python3 scripts/shadow.py stats
python3 scripts/calibration.py stats
python3 scripts/margins.py goalbias
python3 scripts/recalibrate.py show
python3 scripts/gridfit.py measure
python3 scripts/closing.py stats
```

## Wat het rapport moet bevatten

Vaste kopjes, in deze volgorde:

1. **Integriteit** — de `FOUT`- en `LET OP`-regels van `meta.py integriteit`, met per punt één
   zin over wat er volgens jou aan de hand is. Dit staat **vooraan**, vóór alle statistiek. De
   dominante faalvorm in deze repo is een stille administratiefout waardoor de metingen gaan
   liegen, niet een verkeerde bet.
2. **De week in cijfers** — hoeveel picks, hoeveel afgewikkeld, hoeveel schaduwrijen.
3. **Bets** — de uitsplitsingen van `meta.py`, met de t-waarden. Begin bij Brier tegen de markt.
4. **Poorten** — de schaduwreeksen én de poortinteractie. Die tweede is de nieuwe informatie:
   een poort die bijna altijd samen met een andere afgaat, heeft een veel kleiner marginaal nut
   dan zijn ruwe aantal suggereert.
5. **Breekpunten** — en bij elk cijfer over "de hele reeks" of het er een kruist.
6. **Wat beweegt** — de vergelijking met het rapport van vorige week. Dít is waar deze run voor
   bestaat: een reeks die vier weken dezelfde kant op kruipt, ziet er elke ochtend uit als ruis.
7. **Besluiten voor de gebruiker** — of expliciet "geen". Zie de regel hieronder.
8. Onderaan de disclaimer van §5, letterlijk.

## Het weekrapport — eigen vorm, niet het dagrapport van A/B

**Besluit van de gebruiker, 21 dec 2026:** *"Ik wil niet dezelfde kopjes maar juist een analyse met
een eigen volgorde, structuur en opmaak. Ik wil direct af kunnen lezen wat de resultaten waren van
de week, wat de aandachtspunten zijn en wat interessante zaken zijn om rekening mee te houden."*

Het leesbare rapport komt daarom uit `scripts/weekrapport.py` en niet uit `report.py`. De
volgorde ligt in het script vast: de week in één blik (kopzin en vier kerncijfers), resultaten
(elke bet van de week), aandachtspunten, om rekening mee te houden, op weg naar een besluit
(voortgangsbalken naar 30 en de verliesgrens), week tegen week, runkalender.

De cijfers rekent het script zelf uit `data/`, ook die van vorige week; typ ze niet over. Jij
schrijft alleen de lezing, in `runs/YYYY-MM-DD-run-d.prose.json`:

```json
{
  "kop": "één zin met de belangrijkste uitkomst van de week, als bevinding",
  "samenvatting": "twee à drie zinnen",
  "besluit": null,
  "aandacht":    [{"titel": "...", "tekst": "...", "wie": "jij | ik | bekend"}],
  "interessant": [{"titel": "...", "tekst": "...", "lees": "signaal | ruis | te vroeg"}],
  "artifact": "https://claude.ai/artifact/..."
}
```

- `besluit` is `null`, behalve in de ene week waarin rem 3 een vraag toestaat: dan
  `{"vraag": "...", "waarom": "..."}`.
- `aandacht`: wat stuk is of opgelet moet worden, het belangrijkste eerst. `wie = "jij"` alleen
  als de gebruiker echt iets moet doen.
- `interessant`: waarnemingen. Het label zegt hoe zwaar ze wegen; alles onder ~30 is
  `te vroeg` of `ruis`.
- Gewone taal, korte zinnen, geen §-verwijzingen in de tekst (die horen in het runrapport).

```bash
python3 scripts/weekrapport.py selftest
python3 scripts/weekrapport.py --end <zondag>     # runs/<maandag>-run-d.html en .dagrapport.md
```

Publiceer de HTML als Artifact. Zet de link in `prose.json` (`artifact`) en in het
voortgangsbestand, en draai het script daarna nog één keer zodat de link op de pagina staat.
Het technische runrapport (`runs/YYYY-MM-DD-run-d.md`, de kopjes hierboven) blijft zoals het
is: dat is het controlespoor, het weekrapport is wat de gebruiker leest.

## De drie remmen

**1. Rendement beantwoordt de hoofdvraag niet op deze tijdschaal.** Bij ~47 afgewikkelde bets per
week is de standaardfout op het weekrendement ongeveer **16 procentpunt**. Een week op +10% of
−20% is ruis. Om een voorsprong van 5 procentpunt met t = 2 aan te tonen zijn ~1900 bets nodig,
oftewel veertig weken. Zet daarom de **kalibratiecijfers** vooraan (~780 nieuwe waarnemingen per
week, daar zit wél beweging in) en schrijf nooit een weekrendement op zonder zijn t-waarde.

**2. Meervoudig toetsen.** `meta.py` maakt negen vooraf vastgelegde uitsplitsingen en meldt dat
aantal. Bij negen vergelijkingen hoort ongeveer een halve "significante" uitkomst puur door kans.
Voeg geen uitsplitsing toe zonder `VERGELIJKINGEN` in `meta.py` mee te verhogen, en lees een
|t| onder 2 als ruis — ook als het verhaal erbij klopt.

**3. Eén keer vragen, niet elke week.** Een besluitpunt gaat **één keer** naar de gebruiker, met
`owner = "besluit"` in het dagrapport, en daarna niet opnieuw tot er iets wezenlijk verandert.
§1e heeft dat in oktober voor poort 8 moeten vastschrijven nadat die vraag twee dagen op rij werd
gesteld; met een wekelijkse cadans is het risico groter, niet kleiner. Leg een vraag alleen voor
als de reeks de ~30 afgewikkelde gevallen van §6d haalt **en** het teken standhoudt.

## Let op bij deze run

- **Run C hoort niet als gat.** Hij draait niet dagelijks: de gebruiker zet hem zelf aan als het
  interlandvoetbal begint (besluit 7 nov 2026). `meta.py` meldt hem als `INFO` en nooit als
  `FOUT`. Meld zijn afwezigheid dus niet als storing en zet hem niet in `todo` — zelfde soort
  besluit als `API_FOOTBALL_KEY` (§3, 27 sep 2026).
- **Een ontbrekende Run A of B is wél een fout.** Die twee draaien dagelijks.
- **Je eigen afwezigheid is het gat dat niemand ziet.** Als Run D zelf niet draait, merkt niets
  dat op — dezelfde blinde vlek die Run C vijftien dagen onzichtbaar hield. Noem in élke
  notificatie over welke week het gaat, zodat een ontbrekende week opvalt.
- **Prijsjacht met echte bets sinds 17 dec 2026** (§3 Meetstand, regels 14–18). Lees
  `closing.py stats` per strategie: `prijsjacht` apart van `model`. Toets regel 18: bij 30
  afgewikkelde prijsjachtpicks met slotkoers en een gemiddelde CLV onder 0 is er één besluitpunt
  (stoppen). Meld ook de lopende stand in eenheden tegen de verliesgrens van −50.
- **Analysebets met geld sinds 1 jan 2027** (`strategie = "analyse"`, §3). Lees ze apart van
  prijsjacht en van het oude model. Bij 30 met een slotkoers: stand en CLV één keer voorleggen.
  Inzet is vanaf die datum €1 per bet; schrijf in de leesbare tekst "odd" en "slotodd".
- **Meetstand sinds 7 dec 2026** (§3 "Meetstand"). Run A en B publiceren niets; de reeks staat in
  `shadow.jsonl` onder `failed_gate = "meetstand"`, met een slotkoers op de rijen met `meten: true`.
  Lees `closing.py stats --shadow` naast de verwachting uit de backtest (CLV rond −1,4%) en meld
  het aantal gemarkeerde rijen per dag (≤ 10). Nul bets is in deze stand geen gat.
- **Slotkoersen zijn er sinds 3 dec 2026.** Run A, B en C leggen in Stage 0 per pick een
  `closing`-blok vast (`scripts/closing.py`, §3 Stage 0). Daarmee is dit de eerste analyse
  geworden, zoals hier vooraf stond: zet `closing.py stats` in het rapport **direct na de
  integriteit en vóór het rendement**, want de CLV convergeert veel sneller (rem 1). Lees hem pas
  vanaf ~30 gevallen. Integriteit: een pick waarvan de aftrap meer dan een dag voorbij is en die nog
  geen `closing`-blok heeft, betekent dat Stage 0 de stap heeft overgeslagen; meld dat als `LET OP`.
  `meta.py` kent dit nog niet, dus doe deze controle met de hand tot het daar is ingebouwd.
