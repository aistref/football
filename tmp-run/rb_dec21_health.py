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
    s["last_checked"] = "2026-12-21"
    if rol:
        s["role"] = rol
    oud = s.get("detail")
    if isinstance(oud, dict):
        oud = oud.get("_eerder") or json.dumps(oud, ensure_ascii=False)
    s["detail"] = (f"{oud} || 21 dec (run B): {detail}" if oud else f"21 dec (run B): {detail}")


zet("fotmob", "http_403_twintigste_dag",
    "scripts/idcheck.py gemeten over alle 33 competitie-id's van de repo: 33 van de 33 geven "
    "'FotmobError: HTTP 403 op https://www.fotmob.com/api/data/leagues?id=...', op BEIDE "
    "seizoensnotaties (2025/2026 en 2025). Afsluitcode 1, maar dat is hier 'bron antwoordt niet' "
    "en niet 'id stil verdwenen uit de runlijst' — alle zeventien fotmob_id's van de Run B-lijst "
    "staan nog correct in data/coverage.json, Serie B (ITA) inbegrepen op 86. Twintigste dag op "
    "rij. Gevolg voor deze run: geen xG, geen context (poort 7 niet meetbaar), geen marktvorm en "
    "geen voorbeschouwingsblok (§6b-5i).")
zet("the_odds_api", "ok",
    "api_check.py bij de start van de run: 28 actieve voetbalcompetities, 24 van de 36 sportkeys "
    "van de repo actief vandaag, quota 6.312 over / 13.688 gebruikt deze maand. NIET actief uit "
    "DEZE runlijst: 2. Bundesliga, Allsvenskan, Austrian Bundesliga, MLS, Swiss Super League en "
    "Série A — alle zes in winterstop of met een afgelopen kalenderjaarseizoen. Twee "
    "bulk-aanroepen (h2h+spreads+totals, regio eu) à 3 credits = 6; /events over 12 sportkeys "
    "kostte 0 (x-requests-last: 0 op alle twaalf); Stage 0 had niets af te wikkelen, dus "
    "closing.py kostte 0. Stand na afloop: 6.306.")
zet("espn_site_api", "ok_als_derde_fixturebron",
    "deze run niet als uitslagbron nodig (Stage 0 had niets openstaan), wel als DERDE "
    "fixturebron gebruikt om de daglijst te controleren. esp.2 bevestigt Celta Fortuna – Eldense "
    "op 19:30Z; nor.1 geeft 0 events voor 20, 21 en 22 december met 13 december als laatste "
    "reguliere ronde, en rou.1 is stil blijven staan op september 2025 en is voor Roemenië dus "
    "onbruikbaar. Nul credits.",
    rol="uitslagen + fixtures, PRIMAIRE bron voor settling.DayIndex sinds 18 dec")
zet("betexplorer", "ok",
    "alle zeventien competities van de Run B-lijst opgevraagd; vijftien gaven een pagina met nul "
    "of uitsluitend latere duels, twee gaven een duel van vandaag. Eén daarvan is het Roemeense "
    "duel dat The Odds API NIET heeft (Roemenië heeft geen sportkey) en dat daarmee het "
    "bestaansrecht van deze tweede bron laat zien; het andere is het Spaanse duel onder een "
    "andere naam — 'Celta Vigo B – Eldense' tegen 'Celta Fortuna – CD Eldense' bij /events. "
    "teamnames.norm koppelt die twee niet, dus de dubbeltelling is met de hand afgevangen "
    "(tmp-run/rb_dec21_merge.py). Dat is het vierde geval in negen dagen (13, 19, 20 en 21 dec) "
    "en het is de moeite waard dat ooit in teamnames op te lossen.",
    rol="odds + fixtures (geen uitslagen)")
zet("footballdata_couk", "ok_maar_dekt_vandaag_maar_een_duel",
    "van de drie duels in het inzetvenster staat er één in een mmz4281-divisie MET "
    "schotenkolommen (SP2, Segunda División) en dus rekende de meetstand 1 van 3 door. De andere "
    "twee liggen per ontwerp buiten de schotenbron: Eliteserien en Romanian SuperLiga staan "
    "alleen in een extra-bestand zonder schotenkolommen. Dat is een gat in de meting en geen "
    "storing (§3 Meetstand, regel 2). Het Eliteserien-bestand telt 16 ploegen en 240 duels, met "
    "31/10/2026 als laatste duel.")
zet("understat", "niet_aangeroepen",
    "dekt geen enkele competitie van deze runlijst (vijf comps: EPL, La Liga, Serie A, "
    "Bundesliga, Ligue 1). Niet aangeroepen.")
zet("prijsjacht", "ok_dag_6_nul_signalen_run_b",
    "2 duels met prijzen van de 3 in het venster; Pinnacle op beide, Unibet NL op ÉÉN (HamKam – "
    "Kongsvinger). NUL signalen boven de lat van 2,0% — derde Run B-dag op rij zonder signaal. "
    "De vijf selecties van dat ene duel lopen van -0,63% (1X2 thuis @1,68, eerlijk via Pinnacle) "
    "tot -16,28% (1X2 gelijkspel @4,00); de vertaler was nodig voor de twee Over/Under-regels, "
    "omdat Unibet NL op 3,5 noteert en Pinnacle op 3,25. Bij Celta Fortuna – CD Eldense noteren "
    "twintig boeken maar Unibet NL niet, dus daar was geen vergelijking mogelijk. Nul bets, nul "
    "schaduwrijen. Stage 0 had geen slotkoersen op te halen; de reeks staat onveranderd op 11 van "
    "de 30 die regel 18 vraagt, op +7,9% (t = +2,87).",
    rol="meetstand, tweede spoor (§3) + echte bets sinds 17 dec")
zet("eenbronsduel_eliteserien", "waarneming",
    "HamKam – Kongsvinger (21 dec 18:00 NL) staat ALLEEN bij The Odds API, onder sportkey "
    "soccer_norway_eliteserien en sport_title 'Eliteserien - Norway'. BetExplorer's "
    "Eliteserien-pagina geeft nul rijen en ESPN nor.1 geeft nul events voor 21 december, met "
    "13 december als laatste reguliere ronde. Kongsvinger komt in het football-data "
    "Eliteserien-bestand 2026 niet voor (16 ploegen), dus dit is een kwalificatie-/promotieduel "
    "en geen reguliere speelronde. Twaalf bookmakers noteren het, waaronder Pinnacle, dus het "
    "duel bestaat; het valt alleen bij de andere twee bronnen niet onder Eliteserien. Geen bet en "
    "geen meetrij, dus deze onzekerheid raakt geen enkele uitkomst van deze run.")

d["last_run_run_b"] = {
    "datum": "2026-12-21", "bets": 0, "duels_in_het_venster": 3, "doorgerekend": 1,
    "meetrijen": 0, "prijsjachtsignalen": 0,
    "bevinding": "De kleinste Run B-dag sinds de meetstand begon: drie duels in het inzetvenster, "
                 "tegen 24 gisteren en 40 eergisteren. Veertien van de zeventien competities "
                 "spelen niet — winterstop in acht, afgelopen kalenderjaarseizoen in vier "
                 "(Eliteserien regulier, Allsvenskan, MLS, Série A) en de volgende Engelse en "
                 "Italiaanse ronde staat op 26 december. Beide sporen kwamen leeg terug: "
                 "prijsjacht had maar één duel om te vergelijken (hoogste EV -0,63%) en het "
                 "modelspoor maar één duel om door te rekenen, met +6,89 pp als hoogste tegen een "
                 "lat van 12,0 pp. Nieuw vandaag: een vierde geval in negen dagen waarin "
                 "teamnames.norm twee namen van hetzelfde duel niet koppelt (Celta Vigo B = Celta "
                 "Fortuna), en een duel dat maar op één bron staat (HamKam – Kongsvinger, een "
                 "Noors kwalificatieduel).",
}
json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
print("bijgewerkt:", p)
