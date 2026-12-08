"""Stage 3 slot — `data/source-health.json` bijwerken met wat DEZE run gemeten heeft (§3).
Eén doorlopende tekst per bron, oudste feit eerst, niets dubbel (de schrijfwijze in `_doc`).
"""
import json
from datetime import datetime, timezone

P = "data/source-health.json"
sh = json.load(open(P))
S = sh["sources"]
NOW = datetime.now(timezone.utc).isoformat()


def bij(naam, status, detail, role=None, checked="2026-12-08"):
    src = S.setdefault(naam, {})
    src["status"] = status
    src["last_checked"] = checked
    if role:
        src["role"] = role
    oud = src.get("detail") or ""
    if isinstance(oud, list):
        oud = " ".join(x for x in oud if isinstance(x, str))
    src["detail"] = (oud + (" " if oud else "") + detail).strip()


bij("fotmob", "http_401_zevende_dag_vandaag_opnieuw_gemeten",
    "8 dec (run A): opnieuw gemeten en NIET uit dit bestand overgenomen — "
    "`api/data/matches?date=20261208` HTTP 401 en `api/data/leagues?id=47&season=2026/2027` "
    "HTTP 401. Zevende dag op rij. Gevolg ongewijzigd: geen xG, geen context, geen uitslagen, "
    "geen fixtures; de meetstand van §3 is daarop het antwoord.")

bij("understat", "http_200_maar_een_foutpagina",
    "8 dec (run A): vandaag opnieuw geprobeerd, en de status is scherper dan 'onderhoudspagina'. "
    "`understat.com/league/EPL/2026` en `understat.com/` geven beide HTTP 200 met exact dezelfde "
    "26.719 bytes: een foutpagina die `/css/errors.css` laadt, met een SVG-illustratie en zonder "
    "`teamsData`. De site antwoordt dus wél en levert geen data, op élke URL. Het woord "
    "'maintenance' staat er niet in. Dit is openstaand punt 4 van 7 dec, hiermee afgehandeld: "
    "een volgende run die xG nodig heeft hoeft hem niet opnieuw te meten vóór morgen.")

bij("the_odds_api", "ok",
    "8 dec (run A): OK. 16 `/events`-aanroepen voor 0 credits (17 duels in het venster gevonden) "
    "en één bulk-aanroep (h2h+spreads+totals) voor de Championship à 3 credits. Quota 9.327 over "
    "bij de sleutelcontrole, 9.324 na de inkoop.")

bij("betexplorer", "ok",
    "8 dec (run A): OK — 16 slugs opgevraagd, alle 16 niet-leeg, en 17 van de 17 duels van de "
    "daglijst bevestigd. Eén naamverschil moest met de hand worden gekoppeld: The Odds API noemt "
    "de Portugese club 'Sporting Lisbon' en BetExplorer 'Sporting CP', en noch `teamnames.norm` "
    "noch `meetstand.resolve` koppelt die twee. Zonder die alias leest dat als een dekkingsgat in "
    "plaats van als een naamverschil — dezelfde stille faalvorm als Kasimpasa/Kasimpasa SK op "
    "7 dec, nu op een afkorting die niet op een voorvoegsel lijkt.")

bij("footballdata_couk", "ok_maar_dekt_geen_kruis_grenstoernooi",
    "8 dec (run A): OK voor de Championship (E1, met schoten) — alle acht duels doorgerekend. "
    "En vandaag werd de grens van deze bron voor het eerst duur zichtbaar: de negen "
    "Champions League-duels van de avond zijn NIET door te rekenen, want football-data.co.uk "
    "dekt uitsluitend nationale competities en heeft geen kruis-grenstoernooi. Zonder Fotmob is "
    "er dus geen `interleague`-omrekening mogelijk en geen competitiegemiddelde om op te "
    "normaliseren. Dat is een gat in de meting en geen storing (§3 Meetstand punt 2), maar het is "
    "wel de helft van de dag.")

bij("meetstand", "eerste_meetrij_op_de_tweede_dag",
    "8 dec (run A): de eerste rij van de meetreeks. 115 selecties in de koersband over 8 duels, "
    "vier boven de lat van 12,0 pp en alle vier in hetzelfde duel — Queens Park Rangers – "
    "Wolverhampton Wanderers. Regel 4 laat één rij per duel toe, dus er gaat één rij naar "
    "`data/shadow.jsonl`: Asian Handicap QPR +0.25 @1,931 (Matchbook, 1,95 bruto), kans 65,9%, "
    "edge +14,13 pp, `meten = true`. De splitsmethode geeft op diezelfde selectie +15,0 pp, dus "
    "de twee methodes zouden hier dezelfde kant op hebben gewezen. Stage 0 van de volgende run "
    "haalt de slotkoers op.",
    role="meetreeks §3")

bij("pinnacle_vergelijking", "oneens_op_precies_de_twee_duels_met_een_edge",
    "8 dec (run A): Pinnacle noteerde alle acht doorgerekende duels. Op zes van de acht zit de "
    "eigen thuiskans binnen 6 pp van zijn margevrije kans (−0,8 tot +5,7 pp). De twee "
    "uitzonderingen zijn exact de twee duels waar de methode een voordeel ziet: QPR – Wolves "
    "+16,3 pp (eigen 45,9% tegen 29,6%) en Wrexham – Charlton −12,0 pp. Dat is het patroon "
    "waarvoor §1g waarschuwt, nu op de meetstandmethode: de grootste geclaimde edge is ook de "
    "grootste afwijking van de scherpste bookmaker.")

bij("herijking_fitted_through", "een_week_achter_door_de_bronstoring",
    "8 dec (run A): `fitted_through` staat op 2026-12-01, zeven dagen vóór vandaag. Dat is niet "
    "een overgeslagen `settle` (§6b-5c): die is deze run gedraaid en vulde 0 — er staan nu 93 "
    "waarnemingen open omdat `settling.DayIndex` de eindstand bij Fotmob haalt en die 401 geeft. "
    "De herijking loopt vanzelf bij zodra Fotmob antwoordt.", checked="2026-12-08")

sh["last_run"] = NOW
sh["updated"] = NOW
sh["last_run_run_a_history"] = (sh.get("last_run_run_a_history") or []) + [sh.get("last_run_run_a")]
sh["last_run_run_a"] = {
    "datum": "2026-12-08",
    "regime": "meetstand (§3), tweede dag",
    "duels_in_het_venster": 17,
    "doorgerekend": 8,
    "niet_doorgerekend": 9,
    "niet_doorgerekend_reden": "de hele Champions League-ronde: football-data.co.uk dekt geen "
                               "kruis-grenstoernooi en Fotmob geeft 401",
    "selecties": 115,
    "bets": 0,
    "schaduwrijen": 1,
    "gemarkeerd_voor_slotkoers": 1,
    "hoogste_edge_pp": 16.47,
    "credits": {"uitgegeven": 3, "over": 9324, "plafond": 193},
    "bevinding": "de eerste meetrij van de meetstand (QPR +0.25, +14,13 pp), en meteen een "
                 "halve dag die buiten de meting valt",
}
json.dump(sh, open(P, "w"), indent=1, ensure_ascii=False)
print("bijgewerkt:", P)
