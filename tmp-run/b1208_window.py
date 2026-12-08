"""Filter de daglijst op het inzetvenster [08:00 NL 8 dec, 08:00 NL 9 dec)."""
import json, os, sys, re
from datetime import date, datetime, timedelta, timezone
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
NL = timezone(timedelta(hours=1))   # wintertijd
WIN_START = datetime(2026,12,8,8,0,tzinfo=NL)
WIN_END   = WIN_START + timedelta(days=1)
DAY = date(2026,12,8)

d = json.load(open(os.path.join(os.path.dirname(__file__),'b1208_stage1.json')))

def bx_dt(when):
    if not when: return None
    when = when.strip()
    m = re.match(r'^(Today|Tomorrow)\s+(\d{1,2}):(\d{2})$', when)
    if m:
        base = DAY if m.group(1)=='Today' else DAY+timedelta(days=1)
        return datetime(base.year,base.month,base.day,int(m.group(2)),int(m.group(3)),tzinfo=NL)
    m = re.match(r'^(\d{1,2})\.(\d{1,2})\.\s+(\d{1,2}):(\d{2})$', when)
    if m:
        dd,mm,hh,mi = map(int,m.groups())
        yr = DAY.year if mm>=DAY.month else DAY.year+1
        return datetime(yr,mm,dd,hh,mi,tzinfo=NL)
    return None

res = {}
for comp, r in d.items():
    in_win_bx, in_win_ev = [], []
    unparsed = []
    for m in r['bx']:
        dt = bx_dt(m['when'])
        if dt is None:
            unparsed.append(m); continue
        if WIN_START <= dt < WIN_END:
            in_win_bx.append({**m, 'kickoff_nl': dt.isoformat()})
    for e in r['events']:
        dt = datetime.fromisoformat(e['commence'].replace('Z','+00:00')).astimezone(NL)
        if WIN_START <= dt < WIN_END:
            in_win_ev.append({**e, 'kickoff_nl': dt.isoformat()})
    res[comp] = {'bx': in_win_bx, 'events': in_win_ev, 'unparsed': unparsed,
                 'sport_key': r['sport_key'], 'bx_total': len(r['bx']),
                 'ev_total': len(r['events']), 'bx_error': r['bx_error'],
                 'events_error': r['events_error']}
    if in_win_bx or in_win_ev or unparsed:
        print(f"== {comp}  (bx {len(in_win_bx)} / events {len(in_win_ev)} / onparsed {len(unparsed)})")
        for m in sorted(in_win_bx, key=lambda x:x['kickoff_nl']):
            print(f"   bx   {m['kickoff_nl'][11:16]}  {m['home']} - {m['away']}  {m['odds']}")
        for e in sorted(in_win_ev, key=lambda x:x['kickoff_nl']):
            print(f"   ev   {e['kickoff_nl'][11:16]}  {e['home']} - {e['away']}")
        for m in unparsed:
            print(f"   ??   when={m['when']!r}  {m['home']} - {m['away']}  {m['odds']}")
    else:
        nxt = sorted([w for w in (m['when'] for m in r['bx']) if w])
        print(f"-- {comp}: GEEN WEDSTRIJD in venster (bx {len(r['bx'])} komende; eerstvolgende {nxt[0] if nxt else '-'})")
json.dump(res, open(os.path.join(os.path.dirname(__file__),'b1208_window.json'),'w'), ensure_ascii=False, indent=1)
