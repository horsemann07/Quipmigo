"""Read-only presentation of the real scheduler state; no Qt or separate countdown clock."""
from datetime import datetime
from math import ceil
from tasks.reminders import Reminder

def duration(seconds):
    minutes,seconds=divmod(max(0,ceil(seconds)),60)
    return f'{minutes:02d}:{seconds:02d}'

def last_label(stamp):
    if not stamp:return 'Not shown yet'
    try:return datetime.fromisoformat(stamp).astimezone().strftime('%d %b, %H:%M:%S')
    except (ValueError,TypeError):return 'Unknown'

def overview(scheduler,settings,local,idle,db,blocked=False,monotonic=0):
    date=local.date().isoformat();rows={}
    paused=scheduler.locked or idle is None or idle>=300
    for event in ('water','movement'):
        remaining=scheduler.remaining(event,settings);count=duration(remaining)
        if not getattr(settings,event+'_enabled'): status='Paused by you'
        elif scheduler.inflight and scheduler.inflight.event==event:status='Reminder showing'
        elif paused:status='Paused — locked or inactive'
        elif blocked and remaining<=0:status='Due — waiting for availability'
        elif scheduler.retry.get(Reminder(event),0)>monotonic and remaining<=0:status='Due — retry pending'
        elif event in scheduler.snoozes and remaining>0:status='Snoozed'
        elif remaining<=0:status='Due now'
        else:status='Counting active time'
        rows[event]=dict(status=status,next=count,last=last_label(db['last'].get(event)))
    for event in ('morning','evening'):
        if not getattr(settings,event+'_enabled'):status='Paused by you'
        elif scheduler.inflight and scheduler.inflight.event==event:status='Reminder showing'
        elif event=='morning':
            if db['plan_saved']:status='Today’s plan saved'
            elif db.get('morning_skipped'):status='Today’s planning skipped'
            elif scheduler.day!=date:status='Waiting for first active session'
            else:status='Today’s plan pending'
        elif db['pending_review']:status='Review pending: '+db['pending_review']
        elif db['review_saved']:status='Today’s review saved'
        elif db.get('evening_skipped'):status='Today’s review skipped'
        else:status='Waiting for logout after 19:00 or shutdown'
        target=date if event=='morning' else db['pending_review']
        retry=scheduler.retry.get(Reminder(event,target),0) if target else 0
        if retry>monotonic and 'pending' in status:status+=' · retry in '+duration(retry-monotonic)
        rows[event]=dict(status=status,next='First active session' if event=='morning' else 'Logout / shutdown',last=last_label(db['last'].get(event)))
    return rows

def tray_text(rows):
    def short(event):
        r=rows[event];s=r['status']
        if s.startswith('Paused'):return 'Paused'+(' '+r['next'] if event in ('water','movement') else '')
        if s=='Reminder showing':return 'Showing'
        if 'saved' in s:return 'Done'
        if 'skipped' in s.lower():return 'Skipped'
        if event in ('water','movement'):return ('Due' if s.startswith('Due') else r['next'])+(' snoozed' if s=='Snoozed' else '')
        return 'Pending' if 'pending' in s.lower() else 'Waiting'
    return 'DexMate\nWater: '+short('water')+' | Walk: '+short('movement')+'\nMorning: '+short('morning')+' | Evening: '+short('evening')
