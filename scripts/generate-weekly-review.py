#!/usr/bin/env python3
import argparse, datetime as dt, json
from pathlib import Path
from statistics import mean

def expand(p): return Path(p).expanduser()
def safe(v): return v if isinstance(v,(int,float)) else None
def avg(vals):
    xs=[x for x in vals if isinstance(x,(int,float))]
    return round(mean(xs),1) if xs else None
def fmt(v, unit=''): return '--' if v is None else f'{v}{unit}'
def norm_rating(r):
    if not r: return None
    s=str(r).strip().upper()
    if s.startswith('S+'): return 'S+'
    if s.startswith('S'): return 'S'
    if s.startswith('A'): return 'A'
    if s.startswith('B'): return 'B'
    if s.startswith('C'): return 'C'
    return s

def week_bounds(anchor, mode):
    monday=anchor-dt.timedelta(days=anchor.isoweekday()-1)
    if mode=='previous': monday-=dt.timedelta(days=7)
    return monday, monday+dt.timedelta(days=6)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--config', default='config/project.json')
    ap.add_argument('--date', default=dt.date.today().isoformat())
    ap.add_argument('--mode', choices=['previous','current'], default='previous')
    ap.add_argument('--stdout-only', action='store_true')
    args=ap.parse_args()
    cfg=json.loads(Path(args.config).read_text())
    daily_dir=expand(cfg['paths']['daily_dir']); out_dir=expand(cfg['paths']['weekly_review_dir'])
    start,end=week_bounds(dt.date.fromisoformat(args.date), args.mode)
    records=[]
    for p in sorted(daily_dir.glob('*.json')):
        d=json.loads(p.read_text())
        day=dt.date.fromisoformat(d.get('date', p.stem))
        if start<=day<=end:
            a=d.get('activity',{}); s=d.get('sleep',{}); w=d.get('water',{}); b=d.get('body',{}); meals=d.get('meals',{})
            ratings=[norm_rating(m.get('rating') or m.get('grade')) for m in meals.values() if isinstance(m,dict)]
            records.append({'date':day,'weight':safe(b.get('weight_kg')),'fat':safe(b.get('body_fat_pct')),'muscle':safe(b.get('skeletal_muscle_kg')),'steps':safe(a.get('steps')),'sleep':safe(s.get('duration_min')),'water':safe(w.get('total_ml')),'strength':sum(1 for x in a.get('logged_activities',[]) if 'strength' in str(x).lower() or 'weight' in str(x).lower() or '力量' in str(x)), 'ratings':[r for r in ratings if r]})
    targets=cfg.get('targets',{})
    ratings=[r for rec in records for r in rec['ratings']]
    sa=sum(1 for r in ratings if r in ('S+','S','A'))
    y,w,_=start.isocalendar()
    title=f'{y}-W{w:02d}'
    md=[]
    md.append(f'# Weekly Health Review {title}')
    md.append('')
    md.append(f'Period: {start} ~ {end}')
    md.append('')
    md.append('## Summary')
    md.append('')
    md.append(f'- Records: {len(records)}/7 days')
    md.append(f'- Avg weight: {fmt(avg([r["weight"] for r in records]), "kg")}')
    md.append(f'- Avg body fat: {fmt(avg([r["fat"] for r in records]), "%")}')
    md.append(f'- Avg muscle: {fmt(avg([r["muscle"] for r in records]), "kg")}')
    md.append(f'- Avg steps: {fmt(avg([r["steps"] for r in records]))}')
    md.append(f'- Avg sleep: {fmt(avg([r["sleep"] for r in records]), "min")}')
    md.append(f'- Avg water: {fmt(avg([r["water"] for r in records]), "ml")}')
    md.append(f'- Strength sessions: {sum(r["strength"] for r in records)}')
    md.append(f'- S+/S/A meal share: {round(sa/len(ratings)*100,1) if ratings else "--"}%')
    md.append('')
    md.append('## Data quality')
    md.append('')
    missing=[str(r['date']) for r in records if r['steps'] is None or r['sleep'] is None]
    md.append('- Missing key API fields: ' + (', '.join(missing) if missing else 'none'))
    md.append('')
    md.append('## Next actions')
    md.append('')
    md.append('- Keep API sync idempotent and preserve manual meal/water/body fields.')
    md.append('- Tune targets in config/project.json for your own goals.')
    text='\n'.join(md)+'\n'
    if not args.stdout_only:
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir/f'{title}.md').write_text(text)
    print(text)
if __name__ == '__main__': main()
