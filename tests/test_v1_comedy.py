import unittest,json,sys,collections,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from advanced_behavior import BANK,DialogueSelector
from desktop.core import VERSION
ROWS=[r for r in BANK if r['character']=='spider_man']
class V1Comedy(unittest.TestCase):
 def test_release_version(self):self.assertRegex(VERSION,r'^\d+\.\d+\.\d+$')
 def test_all_500_numbered_sources(self):
  source=(ROOT/'assets/comedy/user_500.txt').read_text(encoding='utf-8').splitlines();changes={r['source_number']:r for r in json.loads((ROOT/'assets/comedy/v1_wording_changes.json').read_text(encoding='utf-8'))}
  rows=[r for r in ROWS if 'source_number' in r];self.assertEqual(sorted(r['source_number'] for r in rows),list(range(1,501)));self.assertEqual(set(collections.Counter(r['category'] for r in rows).values()),{50});self.assertEqual(len({r['category'] for r in rows}),10)
  for r in rows:
   i=r['source_number'];self.assertEqual(r['text'],changes[i]['active'] if i in changes else source[i-1]);
   if i in changes:self.assertEqual(changes[i]['original'],source[i-1])
 def test_runtime_event_mapping(self):
  self.assertEqual(collections.Counter(r['event'] for r in ROWS),dict(water=150,movement=200,morning=125,evening=125,entertainment=310,done=51,snooze=51,dismiss=28))
 def test_large_pool_without_repeat_across_restart(self):
  with tempfile.TemporaryDirectory() as tmp:
   path=Path(tmp)/'history.json';a=DialogueSelector(path,13);ids=[a.pick('spider_man','entertainment')['id'] for _ in range(130)];b=DialogueSelector(path,9);ids += [b.pick('spider_man','entertainment')['id'] for _ in range(180)];self.assertEqual(len(set(ids)),310);self.assertNotEqual(b.pick('spider_man','entertainment')['id'],ids[-1])
 def test_all_categories_in_lab(self):
  s=(ROOT/'playground/Comedy-Lab.html').read_text(encoding='utf-8');start=s.index('const rows=')+11;rows,_=json.JSONDecoder().raw_decode(s[start:]);self.assertEqual(rows,ROWS)
 def test_motion_assets_unchanged_from_baseline_contract(self):
  self.assertEqual(len(json.loads((ROOT/'assets/cinematic_rig.json').read_text(encoding='utf-8'))['scenes']),13)
