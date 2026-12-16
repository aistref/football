# Prijsjacht met Unibet NL — eerste meting, 16 december 2026

Op verzoek van de gebruiker, na zijn antwoord dat hij accounts heeft bij vrijwel alle Nederlandse
bookmakers. Van die lijst staat alleen **Unibet NL** in The Odds API (`unibet_nl`, regio eu). bet365,
Betcity, Circus, Holland Casino, Toto, Hommerson, Oranje Casino en Jacks staan er niet in. BetMGM
staat er alleen als Amerikaanse bookmaker in (regio us).

**Methode.** Historische momentopnames van The Odds API om 08:00 UTC op 9 speeldagen (okt–dec 2026,
8 resp. 6 competities). Eerlijke kans = Pinnacle zonder marge. Een signaal ontstaat als Unibet NL
minstens 2% boven die eerlijke prijs zit (koers 1,30–6,00). Daarna is de Pinnacle-slotkoers één
minuut voor de aftrap opgehaald. Kosten: 1.960 credits, binnen het plafond van 2.000. Scripts:
`tmp-run/unibet_nl_prijsjacht.py`, ruwe uitkomst in `tmp-run/unibet_nl_prijsjacht*.json`.

```
zondag + zaterdag: 243 duels, 889 prijzen, 1960 credits
CLV tegen eerlijke Pinnacle-slot, alle signalen: n= 44  gem. +2.83%  t=+3.1  positief 73%
   thuis  n= 10  gem. +3.56%  t=+1.6  positief 60%
   gelijk n= 19  gem. +2.92%  t=+2.3  positief 84%
   uit    n= 15  gem. +2.22%  t=+1.3  positief 67%
   edge 2%-3% n= 19  gem. +1.19%  t=+1.7  positief 68%
   edge 3%-5% n= 14  gem. +2.99%  t=+1.4  positief 79%
   edge 5%-100% n= 11  gem. +5.44%  t=+2.7  positief 73%
signalen per competitie: {'soccer_epl': 17, 'soccer_germany_bundesliga': 3, 'soccer_italy_serie_a': 2, 'soccer_netherlands_eredivisie': 7, 'soccer_spain_la_liga': 15}
```

## Lezing

1. **Unibet NL zit gemiddeld ~5% onder de eerlijke prijs.** Dat is zijn marge. In ~8% van de
   gevallen zit hij er 2% of meer boven.
2. **Precies die gevallen verslaan de slotkoers:** +2,8% gemiddeld, t = 3,1, en 73% positief.
3. **De CLV loopt op met de edge:** +1,2% bij 2–3%, +3,0% bij 3–5%, +5,4% bij 5% en meer. Dat is
   het omgekeerde van het oude model, waar een grotere edge géén betere CLV gaf. Het is het
   sterkste teken dat het signaal echt is.
4. **Voorbehouden.**
   - 44 signalen is net boven de leesdrempel.
   - De prijs van 08:00 moet er nog zijn als je inzet.
   - Unibet kan je inzet beperken als je dit vaak doet.
   - Alleen 1X2: bij Over/Under had Unibet NL geen lijn die gelijk was aan die van Pinnacle.

Geen regel of parameter aangeraakt.
