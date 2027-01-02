"""Stage 6 — Run B 2 jan 2027. De bets naar data/picks.jsonl en de schaduwrijen naar
data/shadow.jsonl. `ledger.py add` keurt elke pick (par. 2 / _prijsjacht_checks)."""
import json, subprocess, sys

d = json.load(open("/home/user/football/tmp-run/rb_jan02_bets.json"))
picks = d["analyse_picks"] + d["prijs_picks"]
schaduw = d["meet_schaduw"] + d["prijs_schaduw"]

bestaand = {json.loads(l)["id"] for l in open("data/picks.jsonl") if l.strip()}
ok = 0
for p in picks:
    if p["id"] in bestaand:
        print("OVERGESLAGEN (bestaat al):", p["id"]); continue
    r = subprocess.run([sys.executable, "scripts/ledger.py", "add"],
                       input=json.dumps(p, ensure_ascii=False), capture_output=True, text=True)
    print(("OK   " if r.returncode == 0 else "FOUT ") + p["id"])
    if r.stdout.strip(): print("   ", r.stdout.strip()[:400])
    if r.returncode != 0: print("   ", (r.stderr or "").strip()[:600])
    else: ok += 1

bestaand_s = {json.loads(l)["id"] for l in open("data/shadow.jsonl") if l.strip()}
nieuw = [r for r in schaduw if r["id"] not in bestaand_s]
if nieuw:
    with open("data/shadow.jsonl", "a") as fh:
        for r in nieuw:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
print(f"\n{ok} van {len(picks)} pick(s) toegevoegd; {len(nieuw)} schaduwrij(en) toegevoegd "
      f"(overgeslagen: {len(schaduw) - len(nieuw)})")
