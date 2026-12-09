"""Rayo Vallecano – Ath Bilbao staat bij BetExplorer op vandaag 20:00 en NIET in de
/events-daglijst. Dit is de controle of dat een gat in de prijsbron is of een fout label."""
import json, os, urllib.request
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from scripts import oddsapi

NL = ZoneInfo("Europe/Amsterdam")
key = os.environ["ODDS_API_KEY"]
for comp in ("La Liga (ESP)", "Championship (ENG)"):
    sk = oddsapi.sport_key(comp)
    url = f"{oddsapi.BASE}/sports/{sk}/events/?apiKey={key}&dateFormat=iso"
    with urllib.request.urlopen(urllib.request.Request(url), timeout=45) as r:
        body = json.loads(r.read())
    print(f"=== {comp} ({sk}) — {len(body)} komende events")
    for ev in sorted(body, key=lambda e: e["commence_time"])[:8]:
        ko = datetime.fromisoformat(ev["commence_time"].replace("Z", "+00:00"))
        print("   ", ko.astimezone(NL).strftime("%a %Y-%m-%d %H:%M NL"), ev["home_team"], "-", ev["away_team"])
