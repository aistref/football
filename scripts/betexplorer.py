#!/usr/bin/env python3
"""BetExplorer-ophaalcode: gratis 1X2-odds, server-side in de HTML.

Stond tot 8 aug 2026 als `js_only` in data/source-health.json — dat was gemeten op de
wedstrijdpagina, die inderdaad leeg is. De "Next matches"-tabel op een competitiepagina levert
1X2 wél server-side, in `data-odd` (gemiddelde). Alleen 1X2 — de ou/bts/ah-ajax-endpoints gaven
404 bij het natrekken.

LET OP (gemeten 10 aug 2026): `data-odd-max` (beste prijs) en `data-bookmaker` stonden op 8 aug nog
in de rijen maar zijn daar nu uit verdwenen — alleen het gemiddelde is er nog. Heb je de béste prijs
nodig, gebruik dan The Odds API; deze bron levert een marktgemiddelde, geen prijs waar je op kunt
inleggen.

    from scripts.betexplorer import fetch_league_odds

Alleen de standaardbibliotheek.
"""

from __future__ import annotations

import datetime as dt
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from zoneinfo import ZoneInfo

TIMEOUT = 45
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/126.0 Safari/537.36",
    "Referer": "https://www.betexplorer.com/",
}

_ROW_RE = re.compile(r"<tr>(?:(?!</tr>).)*?</tr>", re.S)
_TEAMS_RE = re.compile(r'class="in-match"><span>([^<]*)</span>\s*-\s*<span>([^<]*)</span>')
_ODDS_RE = re.compile(r'data-odd="([\d.]+)"')
_TODAY_RE = re.compile(r"Today's match")


class BetExplorerError(RuntimeError):
    pass


@dataclass
class MatchOdds:
    home: str
    away: str
    odds: tuple[float, float, float]  # (1, X, 2), gemiddelde over de getoonde boeken
    is_today: bool
    when: str = ""       # het label zoals BetExplorer het toont, bv. "Today 12:30" of "16.08. 14:30"
    bookmakers: int = 0  # aantal boeken achter het gemiddelde; 0 = niet gevonden


_WHEN_REL_RE = re.compile(r"^(Today|Tomorrow)\s+(\d{1,2}):(\d{2})$")
_WHEN_DMY_RE = re.compile(r"^(\d{1,2})\.(\d{1,2})\.(\d{4})\s+(\d{1,2}):(\d{2})$")
_WHEN_DM_RE = re.compile(r"^(\d{1,2})\.(\d{1,2})\.\s+(\d{1,2}):(\d{2})$")


def kickoff_nl(when: str, day: "dt.date") -> "dt.datetime | None":
    """Het `when`-label als aftrap met tijdzone, of None als het label onbruikbaar is.

    `when` kent **drie** vormen, en een run die er zelf een regex op zet mist er doorgaans één:

    | vorm | voorbeeld | wanneer |
    |---|---|---|
    | relatief | `"Today 12:30"`, `"Tomorrow 20:00"` | de eerstvolgende twee dagen |
    | dag-maand | `"12.12. 15:00"` | verder vooruit, binnen hetzelfde jaar |
    | dag-maand-JAAR | `"23.01.2027 17:00"` | over de jaargrens |

    Die derde vorm is op 8 dec 2026 gevonden op de Austrian Bundesliga, waar de winterstop tot
    23 januari duurt. Een parser die alleen de eerste twee kent, laat zo'n rij stil wegvallen —
    hier onschuldig (het duel ligt ver buiten elk inzetvenster), maar het is dezelfde stille
    faalvorm als het Serie B-id: geen foutmelding, alleen een kortere lijst.

    De tijd staat in CET/CEST; zie punt 2 in de docstring van `fetch_league_fixtures` voor de
    meting waarop dat rust. `day` is de rundag, nodig om "Today" en een `DD.MM.`-label zonder
    jaar te kunnen plaatsen.
    """
    label = (when or "").strip()
    if not label:
        return None
    tz = ZoneInfo("Europe/Amsterdam")      # zelfde offset als CET/CEST, mét zomertijdregel
    m = _WHEN_REL_RE.match(label)
    if m:
        base = day if m.group(1) == "Today" else day + dt.timedelta(days=1)
        return dt.datetime(base.year, base.month, base.day,
                           int(m.group(2)), int(m.group(3)), tzinfo=tz)
    m = _WHEN_DMY_RE.match(label)
    if m:
        d, mo, y, hh, mi = (int(g) for g in m.groups())
        return dt.datetime(y, mo, d, hh, mi, tzinfo=tz)
    m = _WHEN_DM_RE.match(label)
    if m:
        d, mo, hh, mi = (int(g) for g in m.groups())
        # Geen jaar in het label: een maand vóór de rundag hoort bij het volgende jaar.
        year = day.year if mo >= day.month else day.year + 1
        return dt.datetime(year, mo, d, hh, mi, tzinfo=tz)
    return None


_FIX_ROW_RE = re.compile(r"<tr[^>]*>(?:(?!</tr>).)*?</tr>", re.S)
_WHEN_RE = re.compile(r'class="table-main__datetime"[^>]*>([^<]*)<')
_BOOKS_RE = re.compile(r'class="table-main__bs"[^>]*>(\d+)<')


def fetch_league_fixtures(url: str, *, retries: int = 3, retry_pause: float = 1.5) -> list[MatchOdds]:
    """1X2-odds voor **alle** aankomende wedstrijden, via de /fixtures/-pagina.

    Waarom dit naast `fetch_league_odds` bestaat (15 aug 2026). De "Next matches"-tabel op de
    competitiepagina toont maximaal vijf à zes duels. Op een volle zaterdag is dat te weinig:
    de Championship had er die dag acht, dus drie wedstrijden zouden zonder 1X2 blijven. De
    /fixtures/-pagina van dezelfde competitie geeft ze wél allemaal — gemeten op 15 aug 2026:
    551 teamparen en odds voor de eerstvolgende negentien duels, met alle acht van die dag erbij.

    `url` mag de competitiepagina zijn of de fixtures-pagina zelf; "fixtures/" wordt zo nodig
    aangeplakt.

    LET OP, twee dingen die de prijzen betekenis geven:

    1. Dit is het **gemiddelde** over de getoonde boeken, niet de beste prijs, en de bookmaker is
       niet herleidbaar (zie de kop van dit bestand). Een edge die je hiertegen meet is dus
       systematisch lager dan een edge tegen de beste prijs. Vergelijk daarom nooit een 1X2 uit
       deze bron met een handicap uit The Odds API alsof ze op dezelfde schaal staan —
       `_shared-rules.md` §1a legt uit hoe dat wél moet.
    2. De tijd in `when` staat in **CET/CEST** — Nederlandse tijd — en NIET in UK-tijd.

       Hier stond tot 8 dec 2026 het omgekeerde ("UK-tijd: 'Today 12:30' hoort bij een aftrap van
       13:30 NL"), zonder meting eronder, en die regel is fout. Gemeten op 7 dec 2026 (Run B, 2
       duels) en nagemeten op 8 dec 2026 (Run B, **70 duels over tien competities**) door elk
       label naast de `commence_time` van The Odds API `/events` te leggen: **70 van 70 komen
       uit op CET, nul op UK.** Dat geldt over alle drie de labelvormen en ook in de competities
       waar UK-tijd het meest voor de hand zou liggen — English League One (7) en League Two (8)
       — plus MLS (2), Serie B (15), Segunda División (11), 2. Bundesliga (7), Eliteserien (7),
       Swiss Super League (5), Greek Super League (4) en Austrian Bundesliga (4).

       Waarom dit meer is dan een slordigheid in een docstring. Voor vijf competities van de Run
       B-runlijst (Tsjechië, Kroatië, Hongarije, Roemenië, Keuken Kampioen Divisie) heeft The Odds
       API géén sportkey, dus daar is dit label de **enige** aftraptijd die een run heeft — en
       Fotmob, waar deze regel naar doorverwees, geeft sinds 2 dec 2026 HTTP 401. Een run die er
       een uur bij optelt, schuift elk duel in de band 00:00–08:00 NL naar de verkeerde rundag.
       Dat is precies de fout die op 24 sep 2026 een hele MLS-speelronde kostte (§3 Stage 1).

       Gebruik `kickoff_nl(when, day)` hieronder in plaats van het label zelf te parseren.

    DERDE FAALMODUS, gemeten 23 sep 2026 (Run B): dezelfde URL geeft **wisselend** twee versies
    van dezelfde pagina terug — één mét `data-odd` en één zonder, met verder identieke inhoud.
    Op de Tsjechische fixturepagina gaven zes opvolgende verzoeken 24/0/24/0/0/24 koersen bij
    195.941 respectievelijk 201.868 bytes; de Roemeense deed hetzelfde. Eén verzoek geeft dus
    een niet-reproduceerbaar rijenaantal, en 0 rijen leest dan als "geen wedstrijden" terwijl de
    ronde er gewoon staat. Dat is precies de stille faalmodus waar dit bestand elders voor
    waarschuwt, nu niet door een verkeerde slug maar door de bron zelf.

    Daarom: geeft de pagina teamparen maar nul rijen mét koers, dan wordt het verzoek herhaald
    (`retries`). Blijft het nul, dan is dat de echte uitkomst — een ronde waarvoor nog geen boek
    prijzen heeft genoteerd, zoals Croatian HNL en Hungarian NB I op 23 sep (nul koersen in zes
    verzoeken, bij 140 en 151 teamparen). Onderscheid die drie gevallen bij het rapporteren:
    nul teamparen = verkeerde slug, teamparen zonder koers na herhaling = geen prijzen,
    teamparen mét koers na herhaling = deze wisselende variant.
    """
    if not url.rstrip("/").endswith("fixtures"):
        url = url.rstrip("/") + "/fixtures/"

    text = ""
    for poging in range(retries + 1):
        if poging:
            time.sleep(retry_pause)
        try:
            raw = urllib.request.urlopen(
                urllib.request.Request(url, headers=HEADERS), timeout=TIMEOUT
            ).read()
        except urllib.error.HTTPError as exc:
            raise BetExplorerError(f"HTTP {exc.code} op {url}") from exc
        text = raw.decode(errors="replace")
        # Alleen opnieuw proberen als de pagina wél wedstrijden toont maar geen enkele koers:
        # dat is de wisselende variant. Nul teamparen is een verkeerde slug en daar helpt
        # herhalen niet; koersen gevonden is klaar.
        if _ODDS_RE.search(text) or not _TEAMS_RE.search(text):
            break

    matches: list[MatchOdds] = []
    carried = ""
    for row in _FIX_ROW_RE.finditer(text):
        row_html = row.group(0)
        teams = _TEAMS_RE.search(row_html)
        odds = _ODDS_RE.findall(row_html)
        if not teams:
            continue
        when = _WHEN_RE.search(row_html)
        books = _BOOKS_RE.search(row_html)
        # BetExplorer laat de tijd weg zodra een wedstrijd op hetzelfde moment begint als de rij
        # erboven; die cel bevat dan alleen &nbsp;. Zonder doorschuiven raak je precies de dagen
        # kwijt waarop het druk is: op 15 aug 2026 hadden zes van de acht Championship-duels om
        # 15:00 UK een lege cel, en een filter op "Today" hield er dan drie over in plaats van acht.
        #
        # DE DOORSCHUIVING MOET OVER *ELKE* RIJ MET TEAMS LOPEN, OOK ZONDER KOERS — gemeten
        # 21 nov 2026 (Run B). Tot die datum sloeg de lus een rij zonder drie koersen over
        # vóórdat `carried` werd bijgewerkt, dus droeg een rij met een lege tijdcel de datum van
        # de laatste rij mét koers in plaats van die van de rij direct erboven. Op de
        # fixturepagina van de Keuken Kampioen Divisie stond NAC Breda – Den Bosch (werkelijk
        # 27 nov 20:00, nagerekend op de JSON-LD van die pagina) daardoor op "Today 16:30": de
        # vijf rijen van het 27-novemberblok erboven hadden nog geen koers en de laatste rij mét
        # koers was FC Eindhoven – RKC van vandaag. Gevolg: de bevestigingspoort van §1 meldde
        # Fotmob 1 tegen BetExplorer 2 en wees naar een wedstrijd die vandaag niet bestaat.
        # Dit is een STILLE faalstand in twee richtingen: zo'n spookduel valt op, maar een echte
        # wedstrijd die naar een andere dag verschuift valt uit het venster zonder foutmelding.
        label = (when.group(1).strip() if when else "")
        if label.replace("&nbsp;", "").strip():
            carried = label
        else:
            label = carried
        if len(odds) < 3:
            continue
        matches.append(MatchOdds(
            home=teams.group(1).strip(),
            away=teams.group(2).strip(),
            odds=(float(odds[0]), float(odds[1]), float(odds[2])),
            is_today=label.lower().startswith("today"),
            when=label,
            bookmakers=int(books.group(1)) if books else 0,
        ))
    return matches


def fetch_league_odds(url: str) -> list[MatchOdds]:
    """1X2-odds uit de 'Next matches'-tabel van een BetExplorer-competitiepagina.

    `url` is de competitiepagina, bv. "https://www.betexplorer.com/football/netherlands/eredivisie/".
    Geeft alleen de aankomende wedstrijden terug (de tabel onder "Next matches"), niet de
    resultatenlijst eronder.
    """
    try:
        html = urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=TIMEOUT).read()
    except urllib.error.HTTPError as exc:
        raise BetExplorerError(f"HTTP {exc.code} op {url}") from exc
    text = html.decode(errors="replace")

    segment = text.split("Next matches", 1)[-1].split("componentHeader", 1)[0]
    matches = []
    for row in _ROW_RE.finditer(segment):
        row_html = row.group(0)
        teams = _TEAMS_RE.search(row_html)
        odds = _ODDS_RE.findall(row_html)
        if teams and len(odds) >= 3:
            matches.append(MatchOdds(
                home=teams.group(1).strip(),
                away=teams.group(2).strip(),
                odds=(float(odds[0]), float(odds[1]), float(odds[2])),
                is_today=bool(_TODAY_RE.search(row_html)),
            ))
    return matches


# Bekende URL's, bevestigd werkend op 8 aug 2026. Vul aan zodra een nieuwe competitie is
# nagetrokken — verzin geen slug, want een verkeerde geeft een lege lijst zonder foutmelding.
KNOWN_LEAGUE_URLS: dict[str, str] = {
    "Eredivisie (NED)": "https://www.betexplorer.com/football/netherlands/eredivisie/",
    "Liga Portugal (POR)": "https://www.betexplorer.com/football/portugal/liga-portugal/",
    "Belgian Pro League (BEL)": "https://www.betexplorer.com/football/belgium/jupiler-pro-league/",
    "Ekstraklasa (POL)": "https://www.betexplorer.com/football/poland/ekstraklasa/",
    "Scottish Premiership (SCO)": "https://www.betexplorer.com/football/scotland/premiership/",
    "Coppa Italia (ITA)": "https://www.betexplorer.com/football/italy/coppa-italia/",
    "League Cup (ENG)": "https://www.betexplorer.com/football/england/efl-cup/",
    # Toegevoegd 16 dec 2026 (Run A), de eerste dag waarop de zes bekers op de runlijst staan
    # (`cups.EARLY_START`). Alle vier gemeten op die dag, niet overgenomen: knvb-beker 4 rijen /
    # 3 vandaag, copa-del-rey 11 / 7, dfb-pokal 4 / 0, fa-cup 32 / 0. Zonder deze slugs gaf
    # `KNOWN_LEAGUE_URLS.get(...)` stil `None` en viel de tweede fixturebron weg voor vier van de
    # zes bekers — en voor de KNVB Beker is BetExplorer de ENIGE oddsbron, want die heeft geen
    # sportkey bij The Odds API. Dezelfde stille faalvorm als de Scottish-Premiership-sleutel.
    "KNVB Beker (NED)": "https://www.betexplorer.com/football/netherlands/knvb-beker/",
    "Copa del Rey (ESP)": "https://www.betexplorer.com/football/spain/copa-del-rey/",
    "DFB Pokal (GER)": "https://www.betexplorer.com/football/germany/dfb-pokal/",
    "FA Cup (ENG)": "https://www.betexplorer.com/football/england/fa-cup/",
    # 10 aug 2026: 'denmark/superliga' werkt, 'denmark/superligaen' geeft HTTP 200 met 0 rijen.
    "Danish Superliga (DEN)": "https://www.betexplorer.com/football/denmark/superliga/",
    # Bevestigd tijdens Run B van 9 aug 2026:
    "Czech First League (CZE)": "https://www.betexplorer.com/football/czech-republic/chance-liga/",
    "Romanian SuperLiga (ROU)": "https://www.betexplorer.com/football/romania/superliga/",
    "Croatian HNL (CRO)": "https://www.betexplorer.com/football/croatia/hnl/",
    "Hungarian NB I (HUN)": "https://www.betexplorer.com/football/hungary/nb-i/",
    "Keuken Kampioen Divisie (NED)": "https://www.betexplorer.com/football/netherlands/eerste-divisie/",
    # Bevestigd tijdens Run B van 10 aug 2026:
    "Allsvenskan (SWE)": "https://www.betexplorer.com/football/sweden/allsvenskan/",
    # Bevestigd op 11 aug 2026: The Odds API heeft GEEN sportkey voor de UEFA Super Cup, dus dit
    # is voor dat duel de enige oddsbron. 'europe/super-cup' en 'world/uefa-super-cup' geven de
    # stille faalmodus (HTTP 200, 0 rijen); alleen deze slug werkt.
    "UEFA Super Cup": "https://www.betexplorer.com/football/europe/uefa-super-cup/",
    # Bevestigd op 12 aug 2026: dit is de enige oddsbron voor de Conference League-voorrondes —
    # soccer_uefa_europa_conference_league staat bij The Odds API op active=false zolang het
    # hoofdtoernooi niet loopt. De slug dekt ook de kwalificatierondes (5 rijen op 12 aug, met de
    # drie Q3-returns van die dag erin). 'europe/uefa-conference-league',
    # 'europe/europa-conference-league' en 'europe/conference-league-qualification' geven alle
    # drie de stille faalmodus (HTTP 200, 0 rijen).
    "UEFA Conference League": "https://www.betexplorer.com/football/europe/conference-league/",
    # Bevestigd op 14 aug 2026 (Run A), alle drie 5 rijen in "Next matches":
    "Championship (ENG)": "https://www.betexplorer.com/football/england/championship/",
    "Süper Lig (TUR)": "https://www.betexplorer.com/football/turkey/super-lig/",
    # Dekt ook de kwalificatierondes — nodig zolang soccer_uefa_europa_league bij The Odds API
    # op active=false staat (dat volgt het hoofdtoernooi, niet de voorronde).
    "UEFA Europa League": "https://www.betexplorer.com/football/europe/europa-league/",
    # Toegevoegd 15 aug 2026, toen 1X2 van The Odds API naar deze bron verhuisde om credits te
    # sparen (zie _shared-rules.md §1a). Alle vijf nagetrokken met fetch_league_fixtures; let op
    # dat Spanje 'laliga' is en niet 'primera-division', dat de stille faalmodus geeft.
    "La Liga (ESP)": "https://www.betexplorer.com/football/spain/laliga/",
    "Premier League (ENG)": "https://www.betexplorer.com/football/england/premier-league/",
    "Serie A (ITA)": "https://www.betexplorer.com/football/italy/serie-a/",
    "Bundesliga (GER)": "https://www.betexplorer.com/football/germany/bundesliga/",
    "Ligue 1 (FRA)": "https://www.betexplorer.com/football/france/ligue-1/",
    # Toegevoegd 16 aug 2026 (Run B), alle vier nagetrokken met fetch_league_fixtures en niet-leeg
    # bevonden. Dit waren de laatste vier competities van de Run B-runlijst met wedstrijden waarvoor
    # de slug nog elke run opnieuw geraden moest worden.
    "Eliteserien (NOR)": "https://www.betexplorer.com/football/norway/eliteserien/",
    "Segunda División (ESP)": "https://www.betexplorer.com/football/spain/laliga2/",
    "2. Bundesliga (GER)": "https://www.betexplorer.com/football/germany/2-bundesliga/",
    "Austrian Bundesliga (AUT)": "https://www.betexplorer.com/football/austria/bundesliga/",
    # Toegevoegd 1 sep 2026 (Run B), allebei nagetrokken met fetch_league_fixtures (24 rijen elk).
    # Let op: 'england/league-1' en 'england/league-2' geven de stille faalmodus (HTTP 200, 0
    # rijen); alleen de uitgeschreven vorm werkt.
    "League One (ENG)": "https://www.betexplorer.com/football/england/league-one/",
    "League Two (ENG)": "https://www.betexplorer.com/football/england/league-two/",
    # Toegevoegd 18 aug 2026 (Run A). Dekt ook de kwalificatierondes: op 18 aug stonden de drie
    # play-off heenwedstrijden van die dag en de vier van de dag erna alle zeven in de lijst, met
    # 1X2 over 10 boeken. 'europe/uefa-champions-league' en 'europe/champions-league-qualification'
    # geven allebei de stille faalmodus (HTTP 200, 0 rijen).
    "UEFA Champions League": "https://www.betexplorer.com/football/europe/champions-league/",
    # Toegevoegd 19 aug 2026 (Run B). Dit waren de laatste vijf competities van de Run B-runlijst
    # waarvoor de slug elke run opnieuw geraden moest worden; alle vijf nagetrokken met
    # fetch_league_fixtures en niet-leeg bevonden (6, 10, 4, 12 en 12 komende duels). Daarmee staat
    # elke Run B-competitie mét een werkende slug hier, en blijven alleen Kategoria Superiore (ALB)
    # en Kosovo Superleague (KOS) over — daarvoor is er geen slug die iets teruggeeft.
    # 'greece/super-league-1' geeft de stille faalmodus (HTTP 200, 0 rijen), 'greece/super-league'
    # niet.
    "Greek Super League (GRE)": "https://www.betexplorer.com/football/greece/super-league/",
    "Serie B (ITA)": "https://www.betexplorer.com/football/italy/serie-b/",
    "Swiss Super League (SUI)": "https://www.betexplorer.com/football/switzerland/super-league/",
    "English League One (ENG)": "https://www.betexplorer.com/football/england/league-one/",
    "English League Two (ENG)": "https://www.betexplorer.com/football/england/league-two/",
    # Toegevoegd 23 aug 2026 (Run B). Dit was de laatste Run B-competitie zonder werkende slug.
    # De naamgevende slugs geven alle drie de stille faalmodus (HTTP 200, 0 rijen):
    # 'albania/kategoria-superiore', 'albania/superiore' en 'albania/kategoria-superiore-2026-2027'.
    # BetExplorer noemt de competitie bij haar sponsornaam; die slug geeft wel rijen (2 op 23 aug,
    # allebei van die dag, met 1X2). Daarmee heeft ALB voor het eerst een prijsbron — The Odds API
    # heeft geen sportkey voor deze competitie.
    "Kategoria Superiore (ALB)": "https://www.betexplorer.com/football/albania/abissnet-superiore/",
    # Toegevoegd 20 sep 2026 (Run B). MLS en Série A vervangen Kategoria Superiore en Kosovo
    # Superleague op de runlijst; de twee oude slugs blijven hierboven staan, want ze werken en
    # een verwijderde meting is een verloren meting.
    #
    # Brazilië laat dezelfde val zien als Griekenland en Albanië hierboven, en het is de derde
    # keer dat deze val geld kost: 'brazil/serie-a', 'brazil/brasileirao-serie-a' en
    # 'brazil/campeonato-brasileiro' geven alle drie de STILLE faalmodus (HTTP 200, 0 rijen), niet
    # een fout. Zonder narekenen leest dat als "geen wedstrijden vandaag" in plaats van als een
    # verkeerde slug. BetExplorer noemt de competitie bij haar sponsornaam.
    "MLS (USA)": "https://www.betexplorer.com/football/usa/mls/",
    # 26 okt 2026 (Run B): de slug is TERUGVERHUISD. 'brazil/serie-a-betano' — op 16 okt nog de
    # werkende vorm — geeft sinds vandaag de stille faalmodus (HTTP 200, 0 rijen), en
    # 'brazil/serie-a' (dat op 20 sep juist leeg was) geeft er weer 22. Dat is de tweede
    # verhuizing van dezelfde competitie in tien dagen, en allebei stil: de bron wisselt tussen
    # de sponsornaam en de kale naam zonder ooit een 404 te geven. Blijf hem daarom elke run
    # narekenen op een niet-lege lijst in plaats van op de HTTP-status.
    "Série A (BRA)": "https://www.betexplorer.com/football/brazil/serie-a/",
    # Toegevoegd 23 sep 2026 (Run C, eerste run met echte interlandwedstrijden). Geen van deze
    # drie stond hier al, want Run C had tot dan alleen lege dagen gedraaid. Alle drie de eerste
    # gok fout: 'world/friendlies', 'world/friendly-internationals' en 'world/international-
    # friendly' redirecten stilzwijgend naar de homepage (HTTP 200 op de eind-URL, dus geen fout
    # om op te vangen) in plaats van een 404 te geven — dezelfde stille faalmodus als hierboven,
    # maar dan via een redirect in plaats van een lege tabel. Gevonden door de regiopagina's
    # (world/, north-central-america/, asia/) te doorzoeken op de werkelijke sub-URL's.
    "Vriendschappelijke interlands": "https://www.betexplorer.com/football/world/friendly-international/",
    "CONCACAF Nations League": "https://www.betexplorer.com/football/north-central-america/concacaf-nations-league/",
    # BetExplorer noemt dit toernooi bij zijn officiële naam, niet 'gulf-cup-of-nations' (dat stopt
    # bij de editie van 2023); de generieke, actuele pagina heet 'arabian-gulf-cup'.
    "Arabian Gulf Cup": "https://www.betexplorer.com/football/asia/arabian-gulf-cup/",
    "SAFF Championship": "https://www.betexplorer.com/football/asia/saff-championship/",  # Run C, 11 nov 2026
    # Toegevoegd 24 sep 2026 (Run C). De AFCON-kwalificatie staat op de toernooipagina zelf, niet
    # onder een eigen slug: 'africa-cup-of-nations-qualification', '-qualifying', '-qualifiers' en
    # 'afcon-qualification' redirecten alle vier stilzwijgend naar de homepage. Gebruik
    # fetch_league_fixtures (alle 8 duels van 24 sep stonden erin).
    "CAF Afrika Cup-kwalificatie": "https://www.betexplorer.com/football/africa/africa-cup-of-nations/",
}


def _selftest_kickoff_nl() -> int:
    """De tien gevallen van `kickoff_nl`. Geen netwerk nodig.

    Toegevoegd 8 dec 2026 (Run B), samen met de functie zelf. De drie labelvormen zijn op die
    datum alle drie in het wild gezien (Serie B: "Today"/"Tomorrow", Czech First League:
    "12.12.", Austrian Bundesliga: "23.01.2027"), en de tijdzone is op 70 duels nagemeten.
    """
    day = dt.date(2026, 12, 8)
    tz = ZoneInfo("Europe/Amsterdam")
    gevallen = [
        ("Today 12:30", dt.datetime(2026, 12, 8, 12, 30, tzinfo=tz)),
        ("Today 19:30", dt.datetime(2026, 12, 8, 19, 30, tzinfo=tz)),
        ("Tomorrow 20:00", dt.datetime(2026, 12, 9, 20, 0, tzinfo=tz)),
        ("12.12. 15:00", dt.datetime(2026, 12, 12, 15, 0, tzinfo=tz)),
        ("13.12. 17:15", dt.datetime(2026, 12, 13, 17, 15, tzinfo=tz)),
        # over de jaargrens, zonder jaar in het label: 11 < 12, dus volgend jaar
        ("11.01. 20:30", dt.datetime(2027, 1, 11, 20, 30, tzinfo=tz)),
        # mét jaar: de winterstopvorm van de Austrian Bundesliga, 8 dec 2026
        ("23.01.2027 17:00", dt.datetime(2027, 1, 23, 17, 0, tzinfo=tz)),
        # zomertijd: de offset komt uit zoneinfo en niet uit een vaste +01:00
        ("15.05. 20:00", dt.datetime(2027, 5, 15, 20, 0, tzinfo=tz)),
        ("", None),             # leeg tijdlabel (gezien op 9 nov 2026, spain/laliga2)
        ("Today", None),        # label zonder tijd
    ]
    fails = 0
    for label, verwacht in gevallen:
        uit = kickoff_nl(label, day)
        ok = uit == verwacht
        fails += 0 if ok else 1
        print(f"  {'goed' if ok else 'FOUT'}  {label!r:20s} -> {uit}")
    # een zomertijdlabel hoort op +02:00 uit te komen, een winterlabel op +01:00
    zomer = kickoff_nl("15.05. 20:00", day)
    winter = kickoff_nl("Today 20:00", day)
    for naam, got, want in (("zomertijd", zomer.utcoffset(), dt.timedelta(hours=2)),
                            ("wintertijd", winter.utcoffset(), dt.timedelta(hours=1))):
        ok = got == want
        fails += 0 if ok else 1
        print(f"  {'goed' if ok else 'FOUT'}  {naam}: offset {got} (verwacht {want})")
    print("kickoff_nl: " + ("zelftest geslaagd" if not fails else f"{fails} FOUT"))
    return fails


if __name__ == "__main__":
    import sys
    if "selftest" in sys.argv[1:]:
        raise SystemExit(1 if _selftest_kickoff_nl() else 0)

    # Zelftest: haalt de Eredivisie op. Let op: "Next matches" toont alleen wedstrijden die nog
    # niet zijn afgetrapt, dus welke specifieke wedstrijden erin zitten hangt af van het moment
    # van draaien — controleer daarom de vorm van de respons, niet één vaste wedstrijd.
    matches = fetch_league_odds(KNOWN_LEAGUE_URLS["Eredivisie (NED)"])
    print(f"'Next matches': {len(matches)} wedstrijden gevonden")
    for m in matches:
        print(f"  {'*' if m.is_today else ' '} {m.home} - {m.away}  {m.odds}")
    assert matches, "geen wedstrijden gevonden — pagina-structuur kan gewijzigd zijn"
    assert all(m.home and m.away and len(m.odds) == 3 for m in matches), "onvolledige rij geparsed"
    assert all(1.0 < o < 100 for m in matches for o in m.odds), "odds buiten plausibel bereik"

    fixtures = fetch_league_fixtures(KNOWN_LEAGUE_URLS["Championship (ENG)"])
    print(f"\n/fixtures/: {len(fixtures)} wedstrijden, waarvan {sum(f.is_today for f in fixtures)} vandaag")
    assert len(fixtures) > len(matches), \
        "de fixtures-pagina hoort méér duels te geven dan 'Next matches' — anders is de reden weg " \
        "waarom fetch_league_fixtures bestaat"
    assert all(f.when for f in fixtures), \
        "lege tijdcel: het doorschuiven van het tijdstip werkt niet meer, en dan verdwijnen op een " \
        "drukke speeldag stilzwijgend de wedstrijden die gelijk beginnen (zie 15 aug 2026)"
    assert all(1.0 < o < 100 for f in fixtures for o in f.odds), "odds buiten plausibel bereik"
    print("Zelftest geslaagd.")
