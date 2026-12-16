"""Stage 3 slot — data/source-health.json bijwerken met wat DEZE run gemeten heeft (par. 3)."""
import json
from datetime import datetime, timezone

p = "data/source-health.json"
d = json.load(open(p))
d["last_run"] = datetime.now(timezone.utc).isoformat()
S = d["sources"]


def zet(naam, status, detail, rol=None):
    s = S.setdefault(naam, {})
    s["status"] = status
    s["last_checked"] = "2026-12-16"
    if rol:
        s["role"] = rol
    oud = s.get("detail")
    if isinstance(oud, dict):
        oud = oud.get("_eerder") or json.dumps(oud, ensure_ascii=False)
    s["detail"] = (f"{oud} || 16 dec (run A): {detail}" if oud else f"16 dec (run A): {detail}")


zet("fotmob", "http_403_turnstile_silent_vijftiende_dag",
    "niet opnieuw bevraagd in deze run; de bronnentest van vanochtend (runs/2026-12-16-bronnentest-en-"
    "keuzes.md) mat op drie proefduels 403 TURNSTILE_SILENT, een Cloudflare-botcontrole waar eerder 401 "
    "stond. Vijftiende dag op rij zonder antwoord. Gevolg voor deze run: geen xG, geen context (poort 7 "
    "niet meetbaar), geen marktvorm (scripts/marketform.py leest Fotmob) en geen uitslagen.")
zet("the_odds_api", "ok",
    "api_check.py: 35 actieve voetbalcompetities, 29 van de 36 sportkeys van de repo actief vandaag, "
    "quota 7.018 over / 12.982 gebruikt deze maand. NIET actief: Allsvenskan, Austrian Bundesliga, "
    "Danish Superliga, Eliteserien, FA Cup, Ligue 2, Série A (BRA) — de FA Cup speelt pas in januari "
    "weer. Vier bulk-aanroepen (h2h+spreads+totals, regio eu) à 3 credits; /events over 21 sportkeys "
    "kostte 0.")
zet("espn_site_api", "ok_derde_dag_als_uitslagbron_en_vandaag_ook_als_FIXTUREbron",
    "tweede keer gebruikt voor de uitslagen (54 duels over 30 codes, alle tien openstaande schaduwrijen "
    "van 13 dec eenduidig gekoppeld, zwakste koppelscore 0,786, alle tien op FT) en VOOR HET EERST als "
    "fixturebron: ned.cup gaf de drie KNVB Beker-duels van vandaag, die The Odds API niet kán hebben "
    "omdat die competitie daar geen sportkey heeft. por.2 en pol.1 geven opnieuw HTTP 400, den.1 nul "
    "duels. eng.fa en ger.dfb_pokal gaven nul duels, wat klopt. Nul credits.")
zet("betexplorer", "ok_en_vier_bekerslugs_toegevoegd",
    "alle veertien duels van vandaag bevestigd (14 van 14, allemaal via de exacte koppeling na negen "
    "nieuwe aliassen voor de Spaanse en Nederlandse bekerronde). VIER SLUGS ONTBRAKEN in "
    "KNOWN_LEAGUE_URLS op de eerste dag dat de bekers op de runlijst staan: knvb-beker, copa-del-rey, "
    "dfb-pokal en fa-cup gaven `geen slug` en daarmee stil geen tweede bron. Alle vier gemeten en "
    "toegevoegd: knvb-beker 4 rijen / 3 vandaag, copa-del-rey 11 / 7, dfb-pokal 4 / 0, fa-cup 32 / 0. "
    "Voor de KNVB Beker is BetExplorer de ENIGE oddsbron.",
    rol="odds + fixtures")
zet("footballdata_couk", "ok_maar_dekt_maar_vier_van_de_veertien_duels",
    "de meetstand kon vier van de veertien duels doorrekenen. Reden is niet de bron maar de dag: tien "
    "van de veertien zijn bekerduels waarbij de twee clubs niet in dezelfde divisie staan, of waarbij "
    "minstens één club in geen enkele mmz4281-divisie voorkomt (amateurs en Primera Federación). De "
    "Ekstraklasa staat in een extra bestand zonder schotenkolommen. Par. 4 'In een beker ligt de basis "
    "per WEDSTRIJD' laat dan niets toe.")
zet("prijsjacht", "EERSTE_LIVE_RUN_nul_signalen_en_de_machinerie_werkt",
    "eerste run met prijsjacht (par. 3 Meetstand regel 10-13, besluit van de gebruiker van vanochtend). "
    "Elf duels met prijzen, Pinnacle op alle elf, Unibet NL op negen, vertaler-residu 0,003-0,008 tegen "
    "een grens van 0,02. NUL signalen: de hoogste EV van de dag is -0,19% (Rayo Majadahonda - Osasuna, "
    "Under 2.5) tegen een lat van +2,0%. Dat is een meting en geen storing. Bij Reus FC Reddis - Real "
    "Sociedad en Arosa - Atlético Madrid noteerde Unibet NL helemaal geen markt.",
    rol="meetstand, tweede spoor (par. 3)")
zet("cups_grens", "EARLY_START_bindt_vandaag_en_tien_van_de_veertien_duels_zijn_een_beker",
    "eerste dag van cups.EARLY_START (besluit van de gebruiker, vanochtend): de zes bekers staan vanaf "
    "vandaag op de runlijst in plaats van pas vanaf 1 januari. Effect meteen zichtbaar: van de veertien "
    "duels zijn er tien een beker (7 Copa del Rey, 3 KNVB Beker, 2 League Cup, 1 Coppa Italia) en "
    "speelden twaalf van de zestien gewone competities niet. Negen van die tien bekerduels komen op "
    "tier NONE uit, precies zoals run-a.md voor de vroege rondes voorspelt.",
    rol="runlijst")
zet("herijking_fitted_through", "STRUCTUREEL_achter_onder_de_meetstand_ongewijzigd",
    "recalibrate.load_fit().fitted_through staat op 2026-12-01, onveranderd sinds 13 dec. "
    "calibration.py settle wikkelde 0 waarnemingen af (10.065 van 10.542 compleet, 465 open). Onder de "
    "meetstand komt er geen nieuw ijkmateriaal van de soort die dat getal vooruit zet. Bekend en "
    "verwacht, geen overgeslagen stap.")
zet("meetstand", "nul_rijen_derde_keer_sinds_7_dec",
    "56 selecties in de koersband over vier doorgerekende duels, geen enkele boven de lat van 12,0 pp. "
    "De hoogste is Liverpool - Bournemouth, Under 3.5 @1,7056 (Matchbook, na commissie) op +10,88 pp. "
    "Nul schaduwrijen, nul markeringen voor een slotkoers. Eerder nul op 7 en 9 dec. De reeks blijft "
    "daarmee op 32 meetstandrijen staan, waarvan 21 met een slotkoersmarkering en 15 met een "
    "vastgelegde slotkoers.",
    rol="meting")
json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
print("source-health bijgewerkt;", len(S), "bronnen")
