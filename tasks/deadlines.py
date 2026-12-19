"""Shared deadline labels used by the morning planner, task page and reminders."""
from datetime import date
from .store import day, DEADLINE_DAYS


def deadline_label(task, for_day=None):
    due = task.get('due_date')
    if not due or task.get('status') == 'done' or task.get('archived'):
        return ''
    days = (date.fromisoformat(due) - date.fromisoformat(day(for_day))).days
    if days < 0:
        return f'{-days}d overdue'
    if days == 0:
        return 'Due today'
    if days == 1:
        return 'Due tomorrow'
    if days <= DEADLINE_DAYS:
        return f'Due in {days} days'
    return ''


def deadline_counts(tasks, for_day=None):
    target = day(for_day)
    overdue = sum(t['due_date'] < target for t in tasks)
    today = sum(t['due_date'] == target for t in tasks)
    return f'{overdue} overdue · {today} today · {len(tasks)-overdue-today} next {DEADLINE_DAYS} days'


def clipped(value, size):
    value = ' '.join(str(value).split())
    return value if len(value) <= size else value[:size-1] + '…'


def deadline_preview(tasks, for_day=None, limit=3):
    """Bound the overlay's size; full list is available in the task page."""
    if not tasks:
        return ''
    lines = [deadline_counts(tasks, for_day)]
    for task in tasks[:limit]:
        lines.append(f"{deadline_label(task, for_day)} · {clipped(task['description'], 40)} [{clipped(task.get('project_name','Unassigned'), 18)}]")
    if len(tasks) > limit:
        lines.append(f'+ {len(tasks)-limit} more in Tasks')
    return '\n'.join(lines)
