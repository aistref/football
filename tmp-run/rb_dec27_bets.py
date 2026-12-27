"""Prijsjacht regel 14 — van signaal naar gepubliceerde bet. Run B 27 dec 2026."""
import json
from datetime import date, datetime, timezone
from scripts import prijsjacht

DAY = date(2026, 12, 27)
sigs = json.load(open("tmp-run/rb_dec27_prijsjacht.json"))
NU = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

best = sorted(sigs["beste"], key=lambda s: -s["ev"])
picks = prijsjacht.to_picks(best, day=DAY, run="B",
                            competition_of=lambda s: s.get("competition", ""),
                            captured_at=NU)
bet_events = {s["event_id"] for s in best if any(
    p["home"] == s["home"] and p["away"] == s["away"] for p in picks)}

# De overige signalen gaan als schaduwrij door (regel 14); een duel dat een bet wordt niet.
rest = [s for s in best if s["event_id"] not in bet_events]
shadow = []
for s in rest:
    shadow.extend(prijsjacht.shadow_rows([s], day=DAY, run="B", competition=s["competition"]))
shadow = prijsjacht.mark_top(shadow)

json.dump({"picks": picks, "captured_at": NU, "shadow": shadow},
          open("tmp-run/rb_dec27_bets.json", "w"), indent=1, ensure_ascii=False)
print(f"{len(picks)} bet(s), {len(shadow)} schaduwrij(en) uit prijsjacht  (captured_at {NU})")
for p in picks:
    print(f"  {p['id']}")
    print(f"    {p['home']} - {p['away']} | {p['market']} {p['selection']} @{p['odds']} "
          f"ev {p['ev']*100:+.2f}%  bron {p['bron_eerlijk']}  book {p['book']}  aftrap {p.get('kickoff_utc')}")
