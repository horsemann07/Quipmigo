"""Regression tests for v1.0.6 project, deadline and dialogue behavior."""
import collections
from datetime import date, timedelta
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from desktop.core import ROOT
from desktop.comedy import DesktopComedy, runtime_bank, EVENTS
from tasks.deadlines import deadline_label, deadline_preview
from tasks.store import TaskStore, day
from tasks.reminders import ReviewStore

RENDERER = ROOT / 'assets/desktop_overlay.html'

class ProjectAndDeadlineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'tasks.sqlite3'
        self.store = TaskStore(self.path)

    def test_upgrade_v1_preserves_plans_reviews_and_tasks(self):
        a = self.store.add('Old task', '2026-12-19', 'high')
        b = self.store.add('Archived old task')
        self.store.archive(b)
        self.store.save_plan([a], for_day='2026-12-18')
        reviews = ReviewStore(self.store)
        reviews.request('2026-12-18', 'manual')
        reviews.skip('evening', '2026-12-18')
        old_review = reviews.get('2026-12-18')
        # Reconstruct the original v1 layout with pre-existing rows.
        with self.store.connection() as db:
            db.execute('DROP TABLE water_log')
            db.execute('DROP TABLE deadline_notices')
            db.execute('DROP INDEX tasks_project')
            db.execute('ALTER TABLE tasks DROP COLUMN project_id')
            db.execute('DROP TABLE projects')
            db.execute('PRAGMA user_version=1')
        upgraded = TaskStore(self.path)
        self.assertEqual(upgraded.get(a)['project_name'], 'Unassigned')
        self.assertEqual(upgraded.get(b)['archived'], 1)
        self.assertEqual(upgraded.plan('2026-12-18')['tasks'][0]['id'], a)
        self.assertEqual(ReviewStore(upgraded).get('2026-12-18'), old_review)
        with upgraded.connection() as db:
            self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0], 3)
            self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(), [])

    def test_project_crud_and_safe_remove(self):
        p = self.store.add_project(' RideCast ')
        q = self.store.add_project('Quipmigo')
        with self.assertRaises(ValueError):
            self.store.add_project('RIDECAST')
        with self.assertRaises(ValueError):
            self.store.add_project('Unassigned')
        a = self.store.add('A', project_id=p)
        b = self.store.add('B', project_id=p)
        self.store.archive(b)
        self.store.save_plan([a], for_day='2026-12-18')
        self.store.rename_project(p, 'RideCast 2')
        self.assertEqual(self.store.get(a)['project_name'], 'RideCast 2')
        self.store.update(a, 'Edited A')
        self.assertEqual(self.store.get(a)['project_id'], p)
        self.store.update(a, 'Moved A', project_id=q)
        self.assertEqual(self.store.projects()[0]['pending'], 1)
        self.store.remove_project(p)
        self.assertIsNone(self.store.get(b)['project_id'])
        self.store.remove_project(q)
        self.assertIsNone(self.store.get(a)['project_id'])
        self.assertEqual(self.store.plan('2026-12-18')['tasks'][0]['id'], a)
        with self.assertRaises(ValueError):
            self.store.add('Invalid project', project_id=999)

    def test_combined_project_filters_and_sort(self):
        p = self.store.add_project('Platform')
        q = self.store.add_project('Personal')
        a = self.store.add('Zeta', '2026-12-18', 'low', project_id=p)
        b = self.store.add('Alpha', '2026-12-21', 'high', project_id=p)
        c = self.store.add('Beta', '2026-12-17', project_id=q)
        self.store.add('No date')
        ids = lambda **kw: [t['id'] for t in self.store.list(**kw)]
        self.assertEqual(ids(project_id=p), [b,a])
        self.assertEqual(ids(project_id=p, sort='due_date'), [a,b])
        self.assertEqual(ids(project_id=p, sort='description'), [b,a])
        self.assertEqual(ids(project_id=p, priority='high'), [b])
        self.assertEqual(ids(search='Platform',sort='due_date'), [a,b])
        self.assertEqual(ids(due_filter='overdue',for_day='2026-12-18'), [c])
        self.assertEqual(ids(due_filter='attention',sort='due_date',for_day='2026-12-18'), [c,a,b])
        self.assertEqual(len(ids(project_id=None)), 1)
        with self.assertRaises(ValueError):
            self.store.list(sort='DROP TABLE tasks')

    def test_due_boundary_and_notice_deduplication(self):
        today = '2026-12-18'
        p = self.store.add_project('Firmware')
        ids = [self.store.add('Task '+d,d,project_id=p) for d in
               ('2026-12-17','2026-12-18','2026-12-19','2026-12-21','2026-12-22')]
        self.store.add('Complete','2026-12-18',status='done')
        self.store.archive(self.store.add('Archived','2026-12-17'))
        self.store.add('No due date')
        rows = self.store.due_soon(today,unseen=True)
        self.assertEqual([t['id'] for t in rows],ids[:4])
        self.assertEqual([deadline_label(t,today) for t in rows],
                         ['1d overdue','Due today','Due tomorrow','Due in 3 days'])
        self.assertIn('+ 1 more in Tasks',deadline_preview(rows,today))
        self.store.mark_deadlines_shown(rows,today)
        reopened = TaskStore(self.path)
        self.assertEqual(reopened.due_soon(today,unseen=True),[])
        self.assertEqual(len(reopened.due_soon(today)),4)
        new = reopened.add('Added after morning','2026-12-20')
        self.assertEqual([t['id'] for t in reopened.due_soon(today,unseen=True)],[new])
        reopened.update(ids[0],'Rescheduled','2026-12-20',project_id=p)
        self.assertEqual({t['id'] for t in reopened.due_soon(today,unseen=True)},{ids[0],new})
        self.assertEqual(len(reopened.due_soon('2026-12-19',unseen=True)),6)

class DesktopRotationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.history = Path(self.tmp.name) / 'history.json'

    def test_all_1040_entries_and_second_cycle_no_recent_repeat(self):
        a = DesktopComedy(RENDERER,self.history,seed=4)
        self.assertEqual(len(a.rows),1040)
        expected = collections.Counter(r['event'] for r in a.rows)
        for event,count in expected.items():
            first = [a.pick(event)['id'] for _ in range(count//2)]
            a = DesktopComedy(RENDERER,self.history,seed=9)
            first += [a.pick(event)['id'] for _ in range(count-count//2)]
            self.assertEqual(len(set(first)),count)
            self.assertTrue(all(a.pick(event).get('neutral') for _ in range(count)))

    def test_all_language_humour_combinations_use_full_filtered_bank(self):
        rows = runtime_bank(RENDERER)
        for event in EVENTS:
            for language in ('en','hi-Latn','all'):
                for humour in ('friendly','savage','all'):
                    pool = {r['id'] for r in rows if r['event']==event
                            and language in ('all',r['language'])
                            and humour in ('all',r['level'])}
                    a = DesktopComedy(RENDERER,self.history.with_name(f'{event}-{language}-{humour}.json'),seed=5)
                    actual = [a.pick(event,language,humour)['id'] for _ in pool]
                    self.assertEqual(set(actual),pool)

    def test_corrupt_history_recovers(self):
        self.history.write_text('not JSON',encoding='utf-8')
        a = DesktopComedy(RENDERER,self.history)
        first = a.pick('water')['id']
        b = DesktopComedy(RENDERER,self.history)
        self.assertNotEqual(first,b.pick('water')['id'])

    def test_bridge_contract_and_icons(self):
        html = RENDERER.read_text(encoding='utf-8')
        self.assertIn('play(o.joke_id)',html)
        self.assertIn('respond(a,preferredId)',html)
        self.assertIn('pool.find(x=>x.id===preferredId)',html)
        for event in ('water','movement','morning','evening','deadline','entertainment'):
            self.assertTrue((ROOT/'assets/ui'/f'reminder-{event}.png').read_bytes().startswith(b'\x89PNG'))

try:
    from PySide6.QtWidgets import QApplication
    from PySide6.QtGui import QFont
    from PySide6.QtCore import QDate
    from desktop.polish import DueCalendar, reminder_graphic
    from desktop.tasks_ui import TaskPage, TaskDialog, PlanDialog
except ImportError:
    QApplication = None

@unittest.skipUnless(QApplication is not None,'PySide6 is not installed')
class NativeProjectWidgetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
        cls.app = QApplication.instance() or QApplication([])

    def test_calendar_and_reminder_pixmaps(self):
        cal = DueCalendar(dark=True)
        today = QDate.currentDate()
        self.assertEqual(cal.dateTextFormat(today).fontWeight(),QFont.Weight.Bold.value)
        self.assertNotEqual(cal.dateTextFormat(today.addDays(-1)).foreground().color(),
                            cal.dateTextFormat(today).foreground().color())
        cal.setSelectedDate(today.addDays(-1))
        self.assertEqual(cal.selectedDate(),today.addDays(-1))
        cal.setSelectedDate(today.addMonths(2))
        cal.setSelectedDate(today)
        self.assertEqual(cal.dateTextFormat(today).fontWeight(),QFont.Weight.Bold.value)
        for event in ('water','movement','morning','evening','deadline','entertainment'):
            self.assertFalse(reminder_graphic(event).pixmap().isNull())
        cal.deleteLater()

    def test_task_tabs_quick_entry_and_planner(self):
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as tmp:
            store = TaskStore(Path(tmp)/'tasks.sqlite3')
            p = store.add_project('Demo')
            a = store.add('Urgent',day(),project_id=p)
            store.add('Other')
            host = SimpleNamespace(tasks=store,quick_task=lambda **kw:None,choose_plan=lambda **kw:None)
            page = TaskPage(host)
            self.assertEqual(page.table.rowCount(),2)
            page.tabs.setCurrentIndex(1)
            page.project.setCurrentIndex(page.project.findData(p))
            self.assertEqual(page.table.rowCount(),1)
            self.assertTrue(page.table.isColumnHidden(1))
            dialog = TaskDialog(store,project_id=p)
            self.assertEqual(dialog.project.currentData(),p)
            dialog.description.setText('New project task')
            dialog.save()
            self.assertEqual(store.get(dialog.created_id)['project_id'],p)
            planner = PlanDialog(store)
            self.assertEqual(planner.deadline_items.count(),1)
            page.focus_deadlines()
            self.assertEqual(page.table.rowCount(),1)
            self.assertFalse(page.table.isColumnHidden(1))
            for widget in (page,dialog,planner):
                widget.deleteLater()
