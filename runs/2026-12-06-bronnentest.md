# Bronnentest op vijf proefwedstrijden van 7 december 2026

Gedraaid zaterdagavond 6 december 2026, op verzoek van de gebruiker: *"Doe vanavond eens wat tests op
5 proefwedstrijden morgen om te kijken welke bron werkt. Loop alle gratis bronnen langs."*
Script: `tmp-run/bronnentest_2026-12-07.py`, ruwe uitkomst: `tmp-run/bronnentest_2026-12-07.json`.
Werkwijze zoals de diagnose van 2 dec: één gewone GET per pagina, geen browser, geen challenge-solver,
geen token. Een muur is een uitkomst.

> **Eerst, los van de test: er is sinds 2 december geen enkele commit van Run A of Run B, op geen
> enkele tak.** 3, 4, 5 en 6 december ontbreken. Als je ze zelf hebt stilgezet om de
> Fotmob-storing, is dat in orde. Zo niet, dan draaien ze al vier dagen niet of komen ze niet tot
> een commit.

## De uitkomst in vier regels

1. **Er is een gratis route terug naar team-xG, ook voor de Eerste Divisie.**
   `playerstats.football` geeft team-xG (voor) voor **alle vijf** de duels. Dat geldt ook voor
   Dordrecht – Vitesse: het is de eerste xG voor de KKD die deze repo ooit heeft gezien. Twee
   voorbehouden: **xG-tegen staat er niet server-side in**, en de bron noemt niet waar zijn data
   vandaan komt.
2. **ESPN levert schoten per afgelopen wedstrijd, ook voor de KKD en Denemarken.** Dat zijn
   precies de twee gaten van football-data.co.uk. Daarmee kan de splitsmethode weer op alle vijf
   draaien.
3. **De prijskant blijft compleet.** BetExplorer heeft het 1X2-gemiddelde voor 5 van de 5,
   The Odds API heeft 4 van de 5 (geen KKD, zoals bekend).
4. **De muren staan nog.** fbref, FootyStats, Forebet, PredictZ, WhoScored, Oddschecker en
   Premier Injuries zitten achter Cloudflare. SofaScore geeft 403. Fotmob geeft 401. Understat
   is offline. footballxg.com zit sinds deze week óók achter een Cloudflare-challenge.

## De matrix

Duels: **1** Sevilla – Málaga (La Liga) · **2** Hibernian – Rangers (Scottish Premiership) ·
**3** Burgos – Cádiz (Segunda) · **4** Viborg – SønderjyskE (Superliga DEN) ·
**5** Dordrecht – Vitesse (Eerste Divisie).

| Bron | Rol | 1 | 2 | 3 | 4 | 5 | Wat het levert / opmerking |
|---|---|:-:|:-:|:-:|:-:|:-:|---|
| **playerstats.football** | team-xG | ✓ | ✓ | ✓ | ✓ | ✓ | xG voor, seizoen tot nu. Bijvoorbeeld Dordrecht 19,86 in 17 duels, Vitesse 25,43. xG-tegen alleen via een client-side schakelaar; de teampagina's tonen xG en xGoT per wedstrijd. Bron niet genoemd; robots.txt staat alles toe |
| **xglab.io** | team-xG/xGA/xPts | ✓ | – | – | – | – | Alleen top 5, UCL en MLS. Sevilla: xG 17,1 / xGA 18,3 / xPts 19,2. "Licensed match data", leverancier niet genoemd |
| **ESPN** (`site.api.espn.com`) | fixtures, schoten, opstellingen, vorm | ✓ | ✓ | ✓ | ✓ | ✓ | Per afgelopen duel: schoten, op doel, balbezit, corners, en de basiself (11 + 11). Voor morgen: vorm (5 duels), stand, onderlinge duels. KKD volledig (9 duels op 20 nov), terug tot minstens 2025. Ongedocumenteerd. Het bevat óók odds: die nooit als kansbron (§2) |
| **football-data.co.uk** | uitslagen + schoten | ✓ | ✓ | ✓ | ◐ | – | 1–3: met schoten, t/m 2 dec / 30 nov. 4: alleen uitslagen (96 duels, 0 met schoten). 5: niet gedekt |
| **xGscore** | modelkans per duel | ✓ | – | – | ✓ | – | Sevilla 65% thuis, Viborg 65% thuis. Geen team-xG, één kans per duel |
| **BetExplorer** | 1X2-gemiddelde, fixtures | ✓ | ✓ | ✓ | ✓ | ✓ | 15 / 7 / 11 / 3 / 5 boeken |
| **The Odds API `/events`** | fixtures (0 credits) | ✓ | ✓ | ✓ | ✓ | – | KKD heeft geen sportkey |
| **Flashscore** | fixtures | ✓ | ✓ | ✓ | ✓ | ✓ | Competitiepagina's server-side |
| **OddsPortal** | odds | ✓ | ✓ | ✓ | ✓ | ✓ | Al gedekt door de twee hierboven |
| **BBC Sport** | fixtures, opstellingen | ✓ | ✓ | – | ✓ | – | Geen Segunda, geen KKD |
| **Sporting Life** | fixtures | ✓ | ✓ | – | ✓ | – | Idem |
| **Sportsgambler** | blessures/schorsingen | ✓ | ✓ | ✓ | ✓ | – | Geen KKD-pagina gevonden |
| **Transfermarkt** | blessures, marktwaarde | ✓ | ✓ | ✗ | ✗ | ✓ | Na een paar verzoeken HTTP 405 (botblokkade); voorwaarden verbieden scrapen. Niet bruikbaar voor een routine |
| **met.no** | weer | ✓ | ✓ | ✓ | ✓ | ✓ | Open-Meteo geeft 429 vanaf het gedeelde IP van de container |
| **StatMuse FC** | xG per vraag | ✓ | | | | | Alleen op Sevilla getest (16,82); vraag-en-antwoord, onhandig |
| **TheSportsDB** (sleutel 123) | fixtures | – | – | – | ✓ | – | De gratis sleutel geeft maar 3 duels per dag. Onbruikbaar |
| **football-data.org** | fixtures, standen | – | – | – | – | – | Zonder sleutel 0 resultaten; gratis sleutel nodig, en dekt dan alleen 1 |
| **ClubElo** | Elo | – | – | – | – | – | API geeft 503 vanavond; de site zelf werkt |
| Fotmob · Understat | xG | ✗ | ✗ | ✗ | ✗ | ✗ | 401 (`x-mas-rejected: missing`) · onderhoudspagina |
| fbref · FootyStats · Forebet · PredictZ · WhoScored · Oddschecker · Premier Injuries · footballxg.com | | ✗ | ✗ | ✗ | ✗ | ✗ | Cloudflare-challenge, niet omzeild |
| SofaScore | | ✗ | ✗ | ✗ | ✗ | ✗ | 403 op het IP-adres, geen Cloudflare |

✓ levert data voor dit duel · ◐ deels · – niet gedekt · ✗ dicht

## Wat dit betekent voor de twee methodes van poort 5

| | Was (t/m 1 dec) | Nu gratis beschikbaar | Gat |
|---|---|---|---|
| **xG-methode** | Fotmob team-xG voor/tegen | playerstats xG-voor voor 5/5; xglab xG/xGA voor de top 5 | **xG-tegen** voor alles buiten de top 5 |
| **Splitsmethode** | Fotmob thuis/uit + football-data.co.uk | ESPN schoten per duel 5/5, football-data.co.uk 3/5 | geen |
| **Context (poort 7)** | Fotmob opstellingen, uitvallers, marktwaarde | ESPN basiself en vorm, Sportsgambler blessures 4/5 | marktwaarde per speler |

Het open besluitpunt van Run A (2 dec) had twee uitwegen: (a) een betaalde bron, of (b) tijdelijk
één methode. Hier ligt een derde: **(c) xG van playerstats en schoten van ESPN**, beide gratis.

Voordat dat kan, moeten er drie dingen gebeuren. Geen ervan is vanavond gedaan:

1. **xG-tegen ophalen.** Optellen uit de wedstrijdpagina's per ploeg, waar xG en xGoT per duel
   staan. Dat is één verzoek per ploeg, ~20 per competitie, en is nog niet gebouwd of getest.
2. **IJken voordat het iets beslist.** Twee gratis xG-bronnen verschillen al op het eerste duel:
   Sevilla 19,64 bij playerstats tegen 17,1 bij xglab, dus ruim 10%. Leg de getallen eerst een paar
   weken naast de uitkomsten, of naast oude Fotmob-waarden, voordat de lambdaketen erop draait. Dat
   is dezelfde eis die §4 aan elke nieuwe kansbron stelt.
3. **Bron en voorwaarden.** playerstats noemt geen leverancier en geen voorwaarden voor
   geautomatiseerd gebruik; robots.txt staat alles toe. Het pakket (spelersratings, xGoT) lijkt op
   wat SofaScore publiceert, maar dat is een vermoeden. ESPN is ongedocumenteerd. Beide vallen in
   dezelfde categorie als Fotmob tot 2 december: werkt, zonder contract, kan morgen dicht.

## Wat niet is veranderd

Geen parameter, poort, drempel of runlijst is aangeraakt. `data/source-health.json` heeft er
nieuwe regels bij voor de bronnen die er nog niet in stonden, plus een samenvatting onder
`bronnentest_6_dec_2026`. De bestaande regels zijn niet overschreven; hun metingen van 2 dec kloppen
nog. Dit rapport zegt welke deur open is; of de routine erdoor gaat, is een besluit van de gebruiker.
