"""Stage 6 — de drie prijsjachtbets naar data/picks.jsonl en de drie prijsjacht-schaduwrijen
naar data/shadow.jsonl. `ledger.py add` keurt een prijsjachtpick op _prijsjacht_checks (§2).
"""
import json, subprocess, sys

d = json.load(open("tmp-run/ra_dec20_bets.json"))
bestaand = {json.loads(l)["id"] for l in open("data/picks.jsonl") if l.strip()}
for p in d["picks"]:
    if p["id"] in bestaand:
        print("OVERGESLAGEN (bestaat al):", p["id"]); continue
    r = subprocess.run([sys.executable, "scripts/ledger.py", "add", "--json", json.dumps(p, ensure_ascii=False)],
                       capture_output=True, text=True)
    print(("OK   " if r.returncode == 0 else "FOUT ") + p["id"])
    if r.stdout.strip():
        print("   ", r.stdout.strip()[:300])
    if r.returncode != 0:
        print("   ", (r.stderr or "").strip()[:500])

bestaand_s = {json.loads(l)["id"] for l in open("data/shadow.jsonl") if l.strip()}
nieuw = [r for r in d["shadow"] if r["id"] not in bestaand_s]
with open("data/shadow.jsonl", "a") as fh:
    for r in nieuw:
        fh.write(json.dumps(r, ensure_ascii=False) + "\n")
print("prijsjacht-schaduwrijen toegevoegd:", len(nieuw),
      "(overgeslagen:", len(d["shadow"]) - len(nieuw), ")")
