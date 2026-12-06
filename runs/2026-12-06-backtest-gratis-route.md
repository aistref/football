# Backtest van de gratis route — (b) splitsmethode en (c) schoten-xG

6 december 2026, op verzoek van de gebruiker (*"B en C parallel ... doe maar 1 en 2"*). Script:
`tmp-run/bt_dec06_gratis_route.py`, uitkomst `tmp-run/bt_dec06_gratis_route.json`. **Nul credits:**
alles komt uit football-data.co.uk, inclusief vroege koersen (Avg/Max, vrijdag/dinsdag verzameld) en
slotkoersen (AvgC, BFEC). Koersen zijn hier uitsluitend meetlat (§2).

## Eerst: waarom (c) schoten-xG is en niet playerstats-xG

playerstats.football geeft gratis alleen xG-vóór per seizoen. xG-tegen en de cijfers per wedstrijd
zitten achter een betaalmuur ("Unlock full access … Start Trial"), en die wordt niet omzeild. De
gratis (c) is daarom een xG-benadering uit schoten: per competitie gefit op de doelpunten van het
vorige seizoen, dus zonder lek. In de praktijk komt dat neer op ≈ 0,31 × schoten op doel, want
schoten naast voegen niets toe.

**IJking tegen playerstats-xG** (seizoen 2026/27, xG-vóór per duel per ploeg):

```
La Liga (ESP)                teams 12  correlatie per duel r = 0.97  gem. schoten-xG 1.32 tegen playerstats 1.47  (a=-0.004, b=0.301)
Championship (ENG)           teams 18  correlatie per duel r = 0.80  gem. schoten-xG 1.27 tegen playerstats 1.47  (a=-0.011, b=0.325)
Scottish Premiership (SCO)   teams 12  correlatie per duel r = 0.93  gem. schoten-xG 1.56 tegen playerstats 1.73  (a=0.002, b=0.310)
Eredivisie (NED)             teams 17  correlatie per duel r = 0.88  gem. schoten-xG 1.50 tegen playerstats 1.62  (a=-0.015, b=0.319)
```

De rangorde klopt goed (r 0,80–0,97). Het niveau ligt ~10% lager, en dat valt weg in de
verhoudingen van de lambdaketen.

## Uitkomst (letterlijk)

Per duel alleen met wat er vóór dat duel bekend was. Selectie zoals de routine: hoogstens één per
duel, op de beste vroege prijs, koersband 1,30–6,00. CLV = prijs × margevrije slotkans (AvgC) − 1.

```
11284 duels met beide methodes en vroege + slotkoersen

VOORSPELKRACHT 1X2 (log loss, lager = beter)
  (b) splits           1.0863
  (c) schoten-xG       1.0170
  (bc) 0,8c + 0,2b     1.0159
  markt vroeg          0.9971
  markt slot           0.9934

SELECTIE ZOALS DE ROUTINE (≤1 per duel, beste vroege prijs, odds 1,30–6,00)
  (b) splits ≥ 12 pp                 n= 6800  CLV -2.75% (t=-32.46)  CLV-Betfair -3.32% (n=2883)  rendement -5.49% (t=-3.97)
      seizoen 2024/25: n=3104  CLV -2.15%
      seizoen 2025/26: n=2928  CLV -3.19%
      seizoen 2026/27: n= 768  CLV -3.49%
      H: n=1383  CLV -3.22%
      D: n=   6  CLV -2.51%
      A: n=1561  CLV -2.48%
      O: n=1136  CLV -2.98%
      U: n=2714  CLV -2.58%
  (c) schoten-xG ≥ 8 pp              n= 3109  CLV -1.38% (t=-8.34)  CLV-Betfair -3.30% (n=1923)  rendement -5.55% (t=-2.18)
      seizoen 2024/25: n=1466  CLV -0.70%
      seizoen 2025/26: n=1334  CLV -1.92%
      seizoen 2026/27: n= 309  CLV -2.24%
      H: n=1000  CLV -1.80%
      D: n=   6  CLV -1.12%
      A: n= 995  CLV -0.61%
      O: n= 486  CLV -2.12%
      U: n= 622  CLV -1.35%
  (bc) gecombineerd ≥ 8 pp + poort 5 n= 2818  CLV -1.68% (t=-10.15)  CLV-Betfair -3.18% (n=1498)  rendement -6.38% (t=-2.59)
      seizoen 2024/25: n=1261  CLV -1.09%
      seizoen 2025/26: n=1234  CLV -2.02%
      seizoen 2026/27: n= 323  CLV -2.73%
      H: n= 725  CLV -2.30%
      D: n=   6  CLV +0.91%
      A: n= 823  CLV -0.86%
      O: n= 439  CLV -1.93%
      U: n= 825  CLV -1.86%

  IJKPUNT: elke uitkomst blind op de beste vroege prijs  n=33852  CLV -1.93%
```

**Edge tegen CLV** (alle kandidaten, niet alleen de geselecteerde):

```
(c) schoten-xG                               (b) splits
   edge  0-4  pp  n= 11757  CLV -2.33%          edge  0-4  pp  n=  6595  CLV -2.45%
   edge  4-8  pp  n=  5863  CLV -2.35%          edge  4-8  pp  n=  4971  CLV -2.67%
   edge  8-12 pp  n=  2362  CLV -1.61%          edge  8-12 pp  n=  3673  CLV -2.69%
   edge 12-16 pp  n=   762  CLV -1.14%          edge 12-16 pp  n=  2751  CLV -2.76%
   edge 16-25 pp  n=   297  CLV +0.06%          edge 16-25 pp  n=  3748  CLV -2.81%
   edge 25-99 pp  n=     7  CLV -1.34%          edge 25-99 pp  n=  2181  CLV -2.50%
```

## Lezing

1. **Het ijkpunt is −1,93%.** Wie élke uitkomst blind op de beste vroege prijs speelt, zit gemiddeld
   1,9% onder de margevrije slotkoers. Een methode met informatie hoort daarboven te liggen.
2. **(b) splits draagt geen informatie.** De CLV is −2,75%, slechter dan blind, en vlak in elke
   edgeband. Een grotere edge van deze methode betekent dus niets. De log loss (1,086) ligt ver
   boven die van de markt (0,997).
3. **(c) schoten-xG draagt wél informatie, maar geen voorsprong.** De CLV is −1,38%, dus 0,55 pp
   beter dan blind, en loopt netjes op met de edge: van −2,3% tot ±0% bij 16–25 pp (n = 297). De
   richting klopt, maar de edges zijn opgeblazen; pas bij de allergrootste wordt het quitte.
4. **Combineren helpt niet.** (bc) zit op −1,68%: de splitsmethode trekt (c) omlaag. Dat
   verklaart deels waarom de echte picks (Fotmob-xG met splits, poort 5) op −1,9% zitten.
5. **Het wordt elk seizoen iets slechter** (2024/25 → 2026/27), in alle drie de varianten. De
   markt wordt scherper, of de vroege koersen komen later. Niet verder onderzocht.

**Gevolg voor de meetstand:** die selecteert op (c) en logt (b) ernaast; zie §3 "Meetstand". Een
live meting van (b) alleen zou ~4.000 credits kosten om te bevestigen wat hier al gratis is
gemeten.

**Wat dit niet zegt:** dat geen enkel model de markt kan verslaan. Het zegt dat een Poisson-model op
publieke teamstatistiek (xG of schoten, voor/tegen, thuis/uit), dat bet waar het van de markt
afwijkt, in deze 18 competities vooral zijn eigen fout vindt.
