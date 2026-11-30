import json
from scripts import fotmob
from scripts.settling import DayIndex
from datetime import date
idx = DayIndex()
m = idx.lookup(date(2026,11,28), "Los Angeles FC", "St. Louis City")
print(json.dumps(m, ensure_ascii=False)[:1200] if m else "niet gevonden")
if m:
    mid = m.get("id")
    d = fotmob.fetch_match_details(mid) if hasattr(fotmob,'fetch_match_details') else None
    print([f for f in dir(fotmob) if 'match' in f.lower()])
