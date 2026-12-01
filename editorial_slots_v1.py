"""Durable due-slot selection, never a promise of Pages publication time."""
from datetime import datetime,time
from zoneinfo import ZoneInfo
ROME=ZoneInfo('Europe/Rome')
BASE=('10:00','18:00')
def aware(value):
    stamp=datetime.fromisoformat(value)
    if stamp.tzinfo is None or stamp.utcoffset() is None:raise ValueError('slot requires timezone')
    return stamp.astimezone(ROME)
def candidates(queue,history,now):
    if now.tzinfo is None:raise ValueError('aware clock required')
    now=now.astimezone(ROME);used={r.get('release_slot') for r in history};ids={r['id'] for r in history}
    due=[datetime.combine(now.date(),time.fromisoformat(h),ROME).isoformat() for h in BASE]
    base=next((s for s in due if aware(s)<=now and s not in used),None)
    choices=[];slots={}
    for row in queue:
        if row.get('id') in ids:continue
        explicit=row.get('publish_after')
        if explicit:
            stamp=aware(explicit)
            if stamp>now:continue
            slot=stamp.isoformat()
        elif row.get('kind')=='news':slot=now.isoformat()
        else:slot=base
        if slot and slot not in used:
            choices.append(row);slots[row['id']]=slot
    return choices,slots
