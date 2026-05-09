#!/usr/bin/env python3
import argparse, datetime as dt, json
from pathlib import Path

def expand(p): return Path(p).expanduser()
def parse_date(s):
    if s == 'today': return dt.date.today().isoformat()
    if s == 'yesterday': return (dt.date.today()-dt.timedelta(days=1)).isoformat()
    return s

def load_config(path): return json.loads(Path(path).read_text())
def default_daily(date):
    return {"date": date, "body": {}, "activity": {}, "sleep": {}, "water": {"total_ml": None, "entries": []}, "meals": {}, "notes": None}

def parse_raw(raw):
    summary = raw.get('activities', {}).get('summary', {})
    activities = raw.get('activities', {}).get('activities', []) or []
    logged=[]
    for a in activities:
        logged.append({
            "type": a.get('activityParentName') or a.get('name') or 'Unknown',
            "name": a.get('name'),
            "duration_min": round((a.get('duration') or 0)/60000, 1),
            "calories": a.get('calories'),
            "steps": a.get('steps'),
            "startTime": ' '.join(x for x in [a.get('startDate'), a.get('startTime')] if x)
        })
    lightly=summary.get('lightlyActiveMinutes') or 0
    fairly=summary.get('fairlyActiveMinutes') or 0
    very=summary.get('veryActiveMinutes') or 0
    activity={
        "steps": summary.get('steps') or 0,
        "active_minutes": lightly+fairly+very,
        "total_calories": summary.get('caloriesOut') or 0,
        "resting_hr": summary.get('restingHeartRate'),
        "source": "fitbit",
        "logged_activities": logged
    }
    main=None
    for rec in raw.get('sleep', {}).get('sleep', []) or []:
        if rec.get('isMainSleep'):
            main=rec; break
    sleep={"source":"fitbit"}
    if main:
        stages=main.get('levels', {}).get('summary', {})
        sleep.update({
            "duration_min": int((main.get('duration') or 0)/60000),
            "efficiency_pct": main.get('efficiency'),
            "deep_min": stages.get('deep', {}).get('minutes') or 0,
            "light_min": stages.get('light', {}).get('minutes') or 0,
            "rem_min": stages.get('rem', {}).get('minutes') or 0,
            "wake_min": stages.get('wake', {}).get('minutes') or 0,
            "startTime": main.get('startTime'),
            "endTime": main.get('endTime')
        })
    return activity, sleep

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('date')
    ap.add_argument('--config', default='config/project.json')
    args=ap.parse_args()
    date=parse_date(args.date)
    cfg=load_config(args.config)
    raw_dir=expand(cfg['paths']['raw_dir']); daily_dir=expand(cfg['paths']['daily_dir'])
    raw_file=raw_dir/f'{date}.json'; daily_file=daily_dir/f'{date}.json'
    raw=json.loads(raw_file.read_text())
    daily=json.loads(daily_file.read_text()) if daily_file.exists() else default_daily(date)
    activity, sleep=parse_raw(raw)
    # Only update API-owned fields. Manual body/meals/water/notes are preserved.
    daily['date']=date
    daily['activity']=activity
    daily['sleep']=sleep
    daily_dir.mkdir(parents=True, exist_ok=True)
    daily_file.write_text(json.dumps(daily, ensure_ascii=False, indent=2)+"\n")
    print(f"Synced {date}: steps={activity.get('steps')}, sleep={sleep.get('duration_min')}min, workouts={len(activity.get('logged_activities', []))}")
if __name__ == '__main__': main()
