# Slotkoersen terugwerkend vastgelegd — 6 december 2026

Op verzoek van de gebruiker ("Doe maar", 6 dec 2026): `closing.py capture --since 2026-08-01` over
alle 623 picks zonder slotkoers. Kosten: 10.162 + 116 credits, plus 243 credits in een eerste poging
die pas aan het eind wegschreef en werd afgebroken (gerepareerd: tussentijds opslaan, zie
`scripts/closing.py`). Stand na afloop: 9.351 credits over voor de rest van december.

Geen parameter, poort of drempel is aangeraakt. Dit is een meting en geen besluit (§2, §9 rem 3).

## `closing.py stats` (letterlijk)

```
SLOTKOERSEN — 625 pick(s) met een `closing`-blok
  status: ok 528, geen_sportkey 42, geen_pinnacle_op_deze_lijn 31, geen_lijn 19, geen_event 5

CLV = koers × margevrije slotkans − 1. Positief: de bet had waarde tegen de slotkoers.
  tegen Pinnacle        n= 528  gem. CLV  -1.9%  t=-5.87  slotkoers verslagen 40.2%
  tegen marktmediaan    n= 559  gem. CLV  -2.1%  t=-7.33  slotkoers verslagen 36.3%

  per markt (Pinnacle)
    1X2              n=  67  gem. CLV  -5.3%  t=-4.69  slotkoers verslagen 29.9%
    Asian Handicap   n=  76  gem. CLV  -2.5%  t=-2.86  slotkoers verslagen 40.8%
    BTTS             n=  24  gem. CLV  +3.0%  t=+1.97  slotkoers verslagen 62.5%  (onder ~30: niet lezen)
    Double Chance    n=   2  gem. CLV  +3.9%  t=+0.48  slotkoers verslagen 50.0%  (onder ~30: niet lezen)
    Draw No Bet      n=  24  gem. CLV  -2.5%  t=-1.41  slotkoers verslagen 29.2%  (onder ~30: niet lezen)
    Over/Under       n= 335  gem. CLV  -1.4%  t=-3.95  slotkoers verslagen 41.2%
  per run (Pinnacle)
    Run A            n= 300  gem. CLV  -2.0%  t=-4.80  slotkoers verslagen 41.0%
    Run B            n= 205  gem. CLV  -2.3%  t=-4.68  slotkoers verslagen 36.1%
    Run C            n=  23  gem. CLV  +3.7%  t=+2.09  slotkoers verslagen 65.2%  (onder ~30: niet lezen)

Lees niets onder ~30 gevallen (§6d). Een CLV-reeks convergeert veel sneller dan rendement,
maar is geen kansbron: hij mag nooit terug in my_prob, een poort of een drempel (§2).
```

## Uitsplitsingen (los berekend, Pinnacle-CLV, zelfde selectie als hierboven)

```
  koers = BetExplorer-gemiddelde       n=  29  gem. CLV -10.1%  t=-6.22  verslagen 13.8%
  koers via The Odds API               n= 499  gem. CLV  -1.4%  t=-4.48  verslagen 41.7%
  Under                                n= 206  gem. CLV  -1.6%  t=-3.59  verslagen 40.8%
  Over                                 n= 129  gem. CLV  -1.0%  t=-1.80  verslagen 41.9%
  run_date voor 3 nov                  n= 422  gem. CLV  -1.9%  t=-5.51  verslagen 39.6%
  run_date vanaf 3 nov                 n= 106  gem. CLV  -1.6%  t=-2.12  verslagen 42.5%
  geclaimde edge 0-8 pp                n= 187  gem. CLV  -2.3%  t=-3.91  verslagen 36.4%
  geclaimde edge 8-10 pp               n=  90  gem. CLV  -2.5%  t=-3.35  verslagen 34.4%
  geclaimde edge 10-14 pp              n= 142  gem. CLV  -1.1%  t=-2.04  verslagen 43.7%
  geclaimde edge 14-99 pp              n= 109  gem. CLV  -1.7%  t=-2.33  verslagen 46.8%
  controle: gewonnen                   n= 233  gem. CLV  -0.4%  t=-0.93  verslagen 48.5%
  controle: verloren                   n= 247  gem. CLV  -2.9%  t=-6.37  verslagen 32.4%
```

## Lezing

1. **De selectie staat structureel aan de verkeerde kant van de koersbeweging.** Gemiddeld −1,9%
   CLV over 528 bets, t = −5,9. Alleen 40% van de bets kreeg een betere koers dan de margevrije
   slotkoers van Pinnacle. Dit is geen ruis.
2. **Het is geen meetartefact.** De 29 picks die op het BetExplorer-gemiddelde zijn genoteerd, trekken
   het omlaag (−10,1%), omdat dat gemiddelde geen haalbare prijs is. Zonder die picks blijft het
   −1,4% (t = −4,5). En dat terwijl de routine de béste prijs over alle boeken neemt; die ligt in
   de mediaan 1,8% boven de kale Pinnacle-slotprijs.
3. **De maat zelf klopt.** Verloren bets hebben een veel slechtere CLV (−2,9%) dan gewonnen bets
   (−0,4%). De slotkoers voorspelt dus de uitkomst, zoals een goede slotkoers hoort te doen.
4. **Het is overal zo.** Elke markt, Run A en Run B, vóór en ná de niveaucorrectie van 3 nov, en
   elke band van geclaimde edge staat negatief. Een hogere geclaimde edge geeft geen betere CLV. Dat
   past bij wat §1g op rendement vond, en bij Brier: de markt schat scherper dan het model.
5. **Wat dit niet zegt.** De koersen zijn 's ochtends rond 03:00–04:00 genomen, en tussen dan en
   de aftrap komt echte informatie binnen (opstellingen, blessures). Een deel van de beweging is dus
   nieuws dat de routine niet kon weten. Maar dat geldt voor elke wedder die 's ochtends inzet, en
   een selectie met echte waarde hoort gemiddeld tóch met de markt mee te bewegen.

**Voor Run D:** de bijbehorende vraag (wat betekent een structureel negatieve CLV voor de opzet?) is
een besluit van de gebruiker en wordt hier niet beantwoord.
