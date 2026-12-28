import tempfile,unittest,json
from pathlib import Path
from unittest.mock import patch
from desktop.comedy import DesktopComedy,WEEK,fingerprint
from desktop.performance import PerformanceRotation
from desktop.core import ROOT,SKILLS,Settings,SPEEDS
from desktop.duo import GROUPS
class EngineTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.path=Path(self.tmp.name)
    def test_seven_day_restarts_and_filter_switch(self):
        t=[1000000];p=self.path/'jokes.json';bank=ROOT/'assets/desktop_overlay.html'
        a=DesktopComedy(bank,p,seed=1,clock=lambda:t[0]);ids=set()
        for i in range(sum(x['event']=='water' for x in a.rows)):
            r=a.pick('water','all','smart');self.assertNotIn(fingerprint(r['text']),ids);ids.add(fingerprint(r['text']))
            if i%10==0:a=DesktopComedy(bank,p,seed=i,clock=lambda:t[0])
        self.assertTrue(a.pick('water','en','friendly')['neutral'])
        t[0]+=WEEK-1
        self.assertTrue(DesktopComedy(bank,p,clock=lambda:t[0]).pick('water')['neutral'])
        t[0]+=1
        self.assertIn(fingerprint(DesktopComedy(bank,p,clock=lambda:t[0]).pick('water')['text']),ids)
    def test_legacy_history_migration(self):
        p=self.path/'jokes.json';bank=ROOT/'assets/desktop_overlay.html'
        a=DesktopComedy(bank,p);r=next(x for x in a.rows if x['event']=='water')
        p.write_text(json.dumps({'water':[r['id']]}))
        b=DesktopComedy(bank,p,clock=lambda:1000000)
        self.assertIn(fingerprint(r['text']),b.history)
        self.assertEqual(json.loads(p.read_text())['version'],2)
    def test_failed_history_write_does_not_display_joke(self):
        a=DesktopComedy(ROOT/'assets/desktop_overlay.html',self.path/'jokes.json')
        with patch('desktop.comedy.atomic_json',return_value=False):
            self.assertTrue(a.pick('water')['neutral'])
    def test_rotation_all_characters_and_skills(self):
        p=self.path/'bag.json'
        def engine():return PerformanceRotation(p,seed=5)
        self.assertEqual(len({engine().character('random','water') for _ in range(3)}),3)
        self.assertEqual(len({engine().spider('random',SKILLS) for _ in range(21)}),21)
        self.assertEqual(len({engine().grogu('auto','water') for _ in range(13)}),13)
        self.assertEqual(set(engine().duo('water') for _ in GROUPS['water']),set(GROUPS['water']))
        self.assertEqual(set(engine().speed('auto') for _ in range(3)),{'0.5','1','2'})
        self.assertEqual(engine().character('spider','water'),'spider')
        self.assertEqual(engine().duo('water','M01') in GROUPS['water'],True)
    def test_speed_persistence(self):
        p=self.path/'settings.json';Settings(speed='auto').save(p);self.assertEqual(Settings.load(p).speed,'auto')
