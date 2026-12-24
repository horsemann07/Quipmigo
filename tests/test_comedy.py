import unittest,json,sys,collections
from pathlib import Path
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'src'))
from advanced_behavior import BANK,DialogueSelector
class ComedyTests(unittest.TestCase):
 def test_authored_pools(self):
  rows=[r for r in BANK if r['character']=='spider_man'];self.assertEqual(len(rows),1040)
  self.assertEqual(len({r['text'] for r in rows}),len(rows))
  for event in ('water','movement','morning','evening','entertainment','done','snooze','dismiss'):
   for lang in ('en','hi-Latn'):
    for level in ('friendly','savage'):
     self.assertGreaterEqual(sum(r['event']==event and r['language']==lang and r['level']==level for r in rows),2)
 def test_runtime_bank_matches_source(self):
  for path in (R/'assets/desktop_overlay.html',R/'playground/Spider-Man-Cinematic.html'):
   s=path.read_text(encoding='utf-8');i=s.index('BANK=')+5;bank,_=json.JSONDecoder().raw_decode(s[i:]);self.assertEqual(bank,BANK);self.assertNotIn('BANK.push(',s)
 def test_no_repeat_complete_pool(self):
  for event in ('water','movement','morning','evening','entertainment','done','snooze','dismiss'):
   for lang in ('en','hi-Latn'):
    for level in ('friendly','savage'):
     p=[r for r in BANK if r['character']=='spider_man' and r['event']==event and r['language']==lang and r['level']==level];s=DialogueSelector(seed=45);ids=[s.pick('spider_man',event,lang,level)['id'] for _ in range(len(p))];self.assertEqual(len(set(ids)),len(p));self.assertNotEqual(ids[-1],s.pick('spider_man',event,lang,level)['id'])
 def test_meme_lines_and_styles(self):
  rows=[r for r in BANK if r['character']=='spider_man'];self.assertGreaterEqual(sum('\n' in r['text'] for r in rows),7);self.assertGreaterEqual(len({r['style'] for r in rows}),5)
 def test_motion_not_rewritten(self):
  s=(R/'assets/desktop_overlay.html').read_text(encoding='utf-8');self.assertIn('CIN.plan(scene)',s);self.assertIn('comicGesture()',s);self.assertIn('snoozeCounts[event]',s)
if __name__=='__main__':unittest.main()
