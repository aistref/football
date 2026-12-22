"""Stage 3 slot — data/source-health.json bijwerken met wat DEZE run gemeten heeft (§3)."""
import sys, json
sys.path.insert(0, ".")
from datetime import datetime, timezone

p = "data/source-health.json"
d = json.load(open(p))
d["last_run"] = datetime.now(timezone.utc).isoformat()
S = d["sources"]


def zet(naam, status, detail, rol=None):
    s = S.setdefault(naam, {})
    s["status"] = status
    s["last_checked"] = "2026-12-22"
    if rol:
        s["role"] = rol
    oud = s.get("detail")
    if isinstance(oud, dict):
        oud = oud.get("_eerder") or json.dumps(oud, ensure_ascii=False)
    s["detail"] = (f"{oud} || 22 dec (run B): {detail}" if oud else f"22 dec (run B): {detail}")


zet("fotmob", "http_403_eenentwintigste_dag",
    "scripts/idcheck.py gemeten over alle 33 competitie-id's van de repo: 33 van de 33 geven "
    "'FotmobError: HTTP 403 op https://www.fotmob.com/api/data/leagues?id=...', op BEIDE "
    "seizoensnotaties (2025/2026 en 2025). Afsluitcode 1, maar dat is hier 'bron antwoordt niet' "
    "en niet 'id stil verdwenen uit de runlijst' — alle zeventien fotmob_id's van de Run B-lijst "
    "staan nog correct in data/coverage.json, Serie B (ITA) inbegrepen op 86. Eenentwintigste dag "
    "op rij. Gevolg voor deze run: geen xG, geen context (poort 7 niet meetbaar), geen marktvorm "
    "en geen voorbeschouwingsblok (§6b-5i).")
zet("the_odds_api", "ok",
    "api_check.py bij de start van de run: 26 actieve voetbalcompetities, 24 van de 36 sportkeys "
    "van de repo actief vandaag, quota 6.261 over / 13.739 gebruikt deze maand. NIET actief uit "
    "DEZE runlijst: 2. Bundesliga, Allsvenskan, Eliteserien, MLS, Swiss Super League en "
    "Série A — alle zes in winterstop of met een afgelopen kalenderjaarseizoen. Eliteserien is "
    "sinds gisteren van actief naar niet-actief gegaan: het kwalificatieduel HamKam – "
    "Kongsvinger van 21 dec was daar de laatste notering. Eén bulk-aanroep (h2h+spreads+totals, "
    "regio eu) à 3 credits voor English League One; /events over 12 sportkeys kostte 0 "
    "(x-requests-last: 0 op alle twaalf); Stage 0 had niets af te wikkelen, dus closing.py kostte "
    "0. Stand na afloop: 6.258.")
zet("espn_site_api", "ok_als_derde_fixturebron",
    "deze run niet als uitslagbron nodig (Stage 0 had niets openstaan), wel als DERDE "
    "fixturebron over zestien competitiecodes. eng.3 bevestigt Mansfield Town – Leyton Orient op "
    "2026-12-22T19:45Z, exact de commence_time van The Odds API. De vijftien andere codes geven "
    "nul events voor vandaag (cze.1, rou.1, ned.2, gre.1, esp.2, ita.2, aut.1, sui.1, nor.1, "
    "swe.1, ger.2, usa.1, bra.1, eng.4). ÉÉN code faalt: cro.1 geeft HTTP 400 Bad Request op de "
    "scoreboard-route — niet eerder genoteerd. Dat raakt vandaag niets (Kroatië heeft geen duel "
    "en BetExplorer gaf er nul rijen), maar het betekent dat Kroatië op dit moment bij géén van "
    "de drie fixturebronnen bereikbaar is. Nul credits.",
    rol="uitslagen + fixtures, PRIMAIRE bron voor settling.DayIndex sinds 18 dec")
zet("betexplorer", "ok",
    "alle zeventien competities van de Run B-lijst opgevraagd; acht gaven een pagina met "
    "uitsluitend latere duels, acht gaven nul rijen (winterstop of seizoen af) en één gaf het "
    "duel van vandaag. Dat duel staat er onder een KORTERE naam dan bij The Odds API — "
    "'Mansfield – Leyton Orient' tegen 'Mansfield Town – Leyton Orient'. teamnames.norm koppelt "
    "die twee niet, dus de dubbeltelling is met de hand afgevangen "
    "(tmp-run/rb_dec22_merge.py). Dat is het VIJFDE geval in tien dagen (13, 19, 20, 21 en "
    "22 dec) en de derde verschillende vorm: een weggelaten achtervoegsel, waar het op 21 dec een "
    "andere clubnaam was (Celta Vigo B = Celta Fortuna) en op 7 dec een weggelaten 'SK'. "
    "Het 1X2-marktgemiddelde over 6 boeken (2.01 / 3.62 / 3.33) is bewaard in de run-state.",
    rol="odds + fixtures (geen uitslagen)")
zet("footballdata_couk", "ok_dekt_vandaag_het_enige_duel",
    "het enige duel in het inzetvenster staat in E2 (English League One) MET schotenkolommen, dus "
    "de meetstand rekende 1 van 1 door — voor het eerst sinds 13 december is er geen enkel duel "
    "dat buiten de schotenbron viel. Het E2-bestand telt 231 duels van dit seizoen, met "
    "19/12/2026 als laatste. Schoten op doel per duel: Mansfield 4,22 voor / 4,00 tegen over 18 "
    "duels, Leyton Orient 3,89 / 4,44 over 18. Geen credits.")
zet("understat", "niet_aangeroepen",
    "dekt geen enkele competitie van deze runlijst (vijf comps: EPL, La Liga, Serie A, "
    "Bundesliga, Ligue 1). Niet aangeroepen.")
zet("prijsjacht", "ok_dag_7_nul_signalen_run_b",
    "voor het eerst in vier Run B-dagen was de opzet compleet: 1 duel met prijzen van de 1 in het "
    "venster, Pinnacle erbij, Unibet NL erbij, en Unibet NL noteert er twee markten (h2h en "
    "totals). NUL signalen boven de lat van 2,0% — vierde Run B-dag op rij zonder signaal, maar "
    "voor een andere reden dan de drie ervoor: daar viel er niets te vergelijken, hier stáát "
    "Unibet NL op alle vergelijkbare selecties onder de eerlijke prijs. Hoogste EV -4,65% "
    "(1X2 thuis @2,04 tegen Pinnacle margevrij 49,0%). Nul bets, nul schaduwrijen. Stage 0 had "
    "geen slotkoersen op te halen; de reeks staat onveranderd op 11 van de 30 die regel 18 "
    "vraagt, op +7,9% (t = +2,87), lopende stand +2,30 eenheden (EUR 11,50).",
    rol="meetstand, tweede spoor (§3) + echte bets sinds 17 dec")
zet("source_health_detail_vorm", "gerepareerd_door_vereniging",
    "scripts/branchaudit.py meldde 93 ontbrekende bladpaden in dit bestand. Uitgezocht: 78 ervan "
    "zijn last_run_run_*-velden, en dat is een momentopname die élke run overschrijft — geen "
    "verloren meting. De overige vijftien zijn WEL echte waarnemingen, en ze waren echt weg: "
    "tussen 9 en 12 december is `detail` bij vijf bronnen van een dict met sleutels naar één "
    "doorlopende string omgezet, en bij die omzetting zijn de blokken van 2 t/m 9 december voor "
    "fotmob, betexplorer, footballdata_couk en the_odds_api NIET meegenomen (main begon pas bij "
    "12 dec). Voor understat ontbraken de uitbreiding van 8 dec (run A) en de drie losse "
    "waarnemingen van 8 en 9 dec. Deze run heeft ze uit de takken "
    "claude/zealous-edison-gfbkrg en claude/elegant-cannon-qcjv3x teruggehaald en chronologisch "
    "ingevoegd, met het voorvoegsel '[hersteld uit tak door Run B 22 dec 2026]'. §3 Stage -2 "
    "schrijft vereniging voor en dit is precies dat geval. LET OP voor een volgende run: "
    "branchaudit.py blijft die 93 melden zolang `detail` op main een string is en op de oude "
    "takken een dict — het vergelijkt bladpaden, en een stringveld heeft er geen. De inhoud zit "
    "er nu wél in; de melding is vanaf nu een vormverschil en geen gat. De vier ontbrekende "
    "schaduwrijen die hetzelfde script meldt zijn de dubbeltellingen die op 7 nov 2026 met opzet "
    "zijn verwijderd — die horen NIET terug (§3 Stage -2).")

d["last_run_run_b"] = {
    "datum": "2026-12-22", "bets": 0, "duels_in_het_venster": 1, "doorgerekend": 1,
    "meetrijen": 0, "prijsjachtsignalen": 0,
    "bevinding": "Eén wedstrijd in het inzetvenster, de kleinste Run B-dag tot nu toe: Mansfield "
                 "Town – Leyton Orient in de English League One. Zestien van de zeventien "
                 "competities spelen niet; de Engelse en Italiaanse divisies hervatten op "
                 "26 december en de rest ligt in winterstop of heeft zijn kalenderjaar "
                 "uitgespeeld. Drie fixturebronnen zijn het volledig eens over die ene "
                 "wedstrijd. Beide sporen kwamen leeg terug: prijsjacht had voor het eerst in "
                 "vier dagen een complete vergelijking (Pinnacle én Unibet NL) en Unibet NL stond "
                 "op alle selecties onder eerlijk, hoogste EV -4,65%; het modelspoor rekende het "
                 "duel door en kwam op +4,45 pp als hoogste tegen een lat van 12,0 pp. Twee "
                 "waarnemingen erbij: een vijfde naamkoppeling in tien dagen (Mansfield = "
                 "Mansfield Town) en een echte Stage -2-vereniging — vijftien waarnemingen van "
                 "2 t/m 9 december die bij een vormwijziging uit source-health waren gevallen, "
                 "zijn uit twee takken teruggehaald.",
}
json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
print("bijgewerkt:", p)
