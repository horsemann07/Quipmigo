import sys,unittest,struct,json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from behavior import Selector,DIALOGUES,RIG,TITLES
class Task01Tests(unittest.TestCase):
    def test_scene_shuffle(self):
        s=Selector(1);n=len(RIG['scenes']);x=[s.performance()['entrance'] for _ in range(n*3)];self.assertEqual(len(set(x[:n])),n);self.assertTrue(all(a!=b for a,b in zip(x,x[1:])))
    def test_dialogue_shuffle(self):
        for ch,p in DIALOGUES.items():
            for e in TITLES:
                s=Selector(3);n=len(p[e]);x=[s.dialogue(ch,e) for _ in range(n*2)];self.assertEqual(len(set(x[:n])),n);self.assertTrue(all(a!=b for a,b in zip(x,x[1:])))
    def test_unique_texts(self):
        lines=[line for p in DIALOGUES.values() for e in TITLES for line in p[e]];self.assertEqual(len(lines),len(set(lines)))
    def test_scene_continuity(self):
        for scene,parts in RIG['scenes'].items():
            for part in parts:self.assertIn(part['clip'],RIG['clips']);self.assertGreater(part['d'],0)
            for a,b in zip(parts,parts[1:]):self.assertEqual(a['b'][:2],b['a'][:2],scene)
    def test_clips(self):
        names={j['name'] for j in RIG['joints']}
        for clip,frames in RIG['clips'].items():
            self.assertEqual(frames[0][0],0);self.assertEqual(sorted(set(t for t,_ in frames)),[t for t,_ in frames]);self.assertTrue(all(set(p)<=names for _,p in frames))
    def test_glb(self):
        b=(ROOT/'assets/spider_man_proxy.glb').read_bytes();magic,version,total=struct.unpack_from('<4sII',b);self.assertEqual((magic,version,total),(b'glTF',2,len(b)));size,tag=struct.unpack_from('<I4s',b,12);self.assertEqual(tag,b'JSON');g=json.loads(b[20:20+size]);bl,tag=struct.unpack_from('<I4s',b,20+size);self.assertEqual(tag,b'BIN\x00');self.assertEqual(bl,g['buffers'][0]['byteLength']);self.assertEqual(len(g['animations']),len(RIG['clips']))
        for view in g['bufferViews']:self.assertLessEqual(view['byteOffset']+view['byteLength'],bl)
    def test_pending_character_rejected(self):
        with self.assertRaises(ValueError):Selector().performance(character='iron_man')
    def test_event_title(self):
        for e in ('water','morning','evening','entertainment'):self.assertEqual(Selector().performance(e)['title'],TITLES[e])
if __name__=='__main__':unittest.main()
