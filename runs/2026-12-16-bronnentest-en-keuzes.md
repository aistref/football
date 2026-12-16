# Bronnentest 16 dec 2026 (drie duels van 17 dec) en de keuzes voor het model

Op verzoek van de gebruiker: *"Doe weer wat tests op 3 proefwedstrijden morgen … En geef daarna
weer een nieuwe analyse van hoe we mijn model weer nieuw leven in kunnen blazen en welke keuzes
voorhanden liggen. Wees heel duidelijk en simpel."* Script: `tmp-run/bronnentest_2026-12-17.py`,
ruwe uitkomst in `tmp-run/bronnentest_2026-12-17.json`. Niets omzeild, niets aan de regels veranderd.

## Bronnentest

Duels: **1** Ajax – Getafe (Conference League) · **2** Crewe – Salford (League Two) ·
**3** Wisła Płock – Lech Poznań (Ekstraklasa).

| Bron | 1 | 2 | 3 | Wat |
|---|:-:|:-:|:-:|---|
| BetExplorer · Flashscore · OddsPortal | ✓ | ✓ | ✓ | wedstrijden en 1X2-gemiddelde |
| The Odds API (`/events`, gratis) | ✓ | ✓ | ✓ | wedstrijden |
| playerstats.football | ✓ | ✓ | ✓ | xG-vóór per ploeg; Ajax en Getafe via hun eigen competitie |
| football-data.co.uk | – | ✓ | ◐ | 2: met schoten t/m 12 dec · 3: alleen uitslagen t/m 14 dec |
| eigen meetstand (schoten-xG) | – | ✓ | – | alleen waar football-data schoten heeft |
| ESPN | ✓ | ✓ | – | geen Poolse competitie bij ESPN |
| BBC · Sporting Life | ✓ | ✓ | ✓ | wedstrijden |
| Transfermarkt | ✓ | ✓ | ✓ | blessures (voorwaarden verbieden scrapen) |
| Sportsgambler | ✓ | – | ✓ | blessures |
| met.no | ✓ | ✓ | ✓ | weer |
| xGscore | – | – | – | geen van de drie in zijn lijst |
| Fotmob | ✗ | ✗ | ✗ | **nu 403 `TURNSTILE_SILENT`** (Cloudflare-botcontrole), was 401 |
| Understat · ClubElo-API | ✗ | ✗ | ✗ | onderhoudspagina · 503 |
| fbref · FootyStats · Forebet · PredictZ · WhoScored · Oddschecker · footballxg · SofaScore | ✗ | ✗ | ✗ | muur |

## Twee extra metingen op de backtestdata (gratis)

```
1) (c) schoten-xG per competitie
   E0   n=  202  CLV -0.93%  t=-1.5
   E1   n=  297  CLV -2.15%  t=-5.1
   E2   n=  251  CLV -1.23%  t=-2.5
   E3   n=  253  CLV -2.92%  t=-6.7
   SC0  n=   88  CLV -0.76%  t=-0.7
   D1   n=  143  CLV -1.43%  t=-2.3
   D2   n=  139  CLV -3.04%  t=-4.5
   I1   n=  171  CLV +0.39%  t=+0.4
   I2   n=  230  CLV -1.05%  t=-1.8
   SP1  n=  177  CLV -1.03%  t=-1.5
   SP2  n=  256  CLV -0.69%  t=-1.0
   F1   n=  147  CLV -0.83%  t=-1.2
   F2   n=  192  CLV -2.49%  t=-4.6
   N1   n=  106  CLV -0.10%  t=-0.1
   B1   n=  177  CLV -0.42%  t=-0.6
   P1   n=   96  CLV -1.89%  t=-2.3
   T1   n=  150  CLV -3.75%  t=-4.6
   G1   n=  133  CLV +0.84%  t=+0.8

2) Zonder model: speel als de beste vroege prijs X% boven de eerlijke Betfair-prijs ligt
   drempel 0%: n= 6226  CLV +0.28%  t=+3.2
   drempel 2%: n= 2534  CLV +0.90%  t=+5.4
   drempel 4%: n= 1188  CLV +0.52%  t=+1.7
   drempel 6%: n=  779  CLV -0.06%  t=-0.2
   (duels met Betfair-vroeg + slot: 15395)
```

## Analyse: hoe het model weer tot leven komt

### Waar we staan

- Het model rekende met xG van Fotmob. Fotmob is sinds 2 december dicht, en sinds deze week nóg
  dichter (botcontrole).
- Run A en B draaien sinds 7 december in de meetstand: ze rekenen, maar publiceren niets. Sinds
  13 december is er geen Run A of B meer gedraaid.
- De meetreeks is nog te klein: 10 slotkoersen, CLV −3,8%. Pas vanaf ~30 iets waard.

### De belangrijkste les

**Het probleem is niet de databron, maar de methode.** Het oude model kreeg in 528 echte bets
gemiddeld een slechtere koers dan de slotkoers (−1,9%). Dat was mét Fotmob, dus toen de data er
nog was. Ook alle gratis vervangers verslaan de slotkoers niet. Het beste is schoten-xG (−1,4%):
die bevat wel wat informatie, maar te weinig. Een nieuwe databron brengt dus het oude model terug,
en daarmee ook het oude resultaat.

### Wat wél werkt in de backtest

Bet alleen als een bookmaker méér geeft dan de eerlijke prijs op de beurs (Betfair), zonder eigen
voorspelling. Op 2.534 bets met een drempel van 2%: **CLV +0,9%, t = +5,4**. Dat is het eerste
positieve cijfer in al het onderzoek.

Voorbehouden:
1. De "beste prijs" in die data komt van internationale bookmakers. Veel daarvan zijn in Nederland
   niet legaal te gebruiken.
2. Bookmakers beperken klanten die steeds de beste prijs pakken.
3. Het is een backtest; live is het nog niet gemeten.

### De keuzes

| | Wat | Kost | Verwachting | Oordeel |
|---|---|---|---|---|
| **A** | **Prijsjacht**: bet waar een Nederlandse bookmaker meer geeft dan de eerlijke prijs van Pinnacle/Betfair | €0 extra; ~16 credits per gemeten bet | backtest +0,9% CLV | **aanrader om te meten** |
| **B** | Meetstand zoals nu (schoten-xG) | ~5.000 credits per maand max | ~−1,4% CLV | door laten lopen, kost weinig |
| **C** | Betaalde xG (Sportmonks) en het oude model terug | ~€128–190/mnd | ~−1,9% CLV, zoals vroeger | **niet doen** |
| **D** | Markt als basis, model als kleine bijsturing | bouwwerk | onbekend, waarschijnlijk klein | pas na A |
| **E** | Pauzeren | bespaart $30/mnd | — | eerlijke optie |

### Advies

1. Bouw A en laat het in de meetstand meelopen. Wat het nodig heeft, zit al in de koersen die de
   runs ophalen.
2. Laat B gewoon doorlopen.
3. Geen geld uitgeven aan betaalde xG.

Eerst nodig van de gebruiker: bij welke bookmakers heeft hij een account? A werkt alleen met
bookmakers waar hij echt kan inzetten.
