"""Expanded bank, persistent rotation and Smart Mix filter regressions."""
import tempfile,unittest,collections
from pathlib import Path
from desktop.comedy import DesktopComedy,EVENTS
from desktop.core import ROOT,Settings
from desktop.recovery import fallback_line

class SmartMixTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'history.json'
        self.renderer=ROOT/'assets/desktop_overlay.html'
    def test_mode_persists_and_fallback_supported(self):
        self.assertEqual(Settings().humour,'smart')
        p=Path(self.tmp.name)/'settings.json';Settings(humour='smart').save(p)
        self.assertEqual(Settings.load(p).humour,'smart')
        for e in ('water','movement','morning','evening','entertainment'):
            self.assertTrue(fallback_line(self.renderer,Settings().request(e)))
    def test_new_sources_balanced(self):
        a=DesktopComedy(self.renderer,self.path)
        new=[r for r in a.rows if 'extension_number' in r]
        self.assertEqual(sorted(r['extension_number'] for r in new),list(range(1,501)))
        self.assertEqual(collections.Counter((r['language'],r['level']) for r in new),
                         {(l,h):125 for l in ('en','hi-Latn') for h in ('friendly','savage')})
    def test_each_smart_pool_full_cycle_and_restart(self):
        for event in EVENTS:
            for lang in ('all','en','hi-Latn'):
                p=self.path.with_name(f'{event}-{lang}.json')
                a=DesktopComedy(self.renderer,p,seed=3)
                expected={r['id'] for r in a.rows if r['event']==event and lang in ('all',r['language'])}
                first=[a.pick(event,lang,'smart',source_event='water')['id'] for _ in range(len(expected)//2)]
                a=DesktopComedy(self.renderer,p,seed=6)
                first += [a.pick(event,lang,'smart',source_event='water')['id'] for _ in range(len(expected)-len(first))]
                self.assertEqual(set(first),expected)
                self.assertEqual(a.pick(event,lang,'smart',source_event='water')['id'],first[0])
    def test_switching_from_existing_modes_preserves_history(self):
        a=DesktopComedy(self.renderer,self.path,seed=7)
        seen={a.pick('water','en','friendly')['id'] for _ in range(5)}
        a=DesktopComedy(self.renderer,self.path,seed=9)
        self.assertNotIn(a.pick('water','all','smart')['id'],seen)
    def test_smart_mix_varies_early_choices(self):
        a=DesktopComedy(self.renderer,self.path,seed=5)
        rows=[a.pick('water','all','smart') for _ in range(10)]
        self.assertEqual({r['language'] for r in rows},{'en','hi-Latn'})
        self.assertEqual({r['level'] for r in rows},{'friendly','savage'})
        self.assertGreaterEqual(len({r['style'] for r in rows}),4)
