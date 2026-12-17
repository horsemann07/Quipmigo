import json,sys,struct,unittest,tempfile,math,collections
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from advanced_behavior import DialogueSelector,BANK
rig=json.loads((R/'assets/advanced_rig.json').read_text(encoding='utf-8'));skin=rig['skin']
class Advanced(unittest.TestCase):
    def test_skin_normalization(self):
        self.assertEqual(len(skin['j']),len(skin['w']));self.assertEqual(len(skin['v'])//3,len(skin['j'])//4)
        for i in range(0,len(skin['w']),4):self.assertAlmostEqual(sum(skin['w'][i:i+4]),1,places=5)
        self.assertTrue(all(0<=j<len(rig['joints']) for j in skin['j']))
    def test_closed_connected_topology(self):
        edges=collections.Counter(); adj=collections.defaultdict(set);f=skin['i']
        for i in range(0,len(f),3):
            a,b,c=f[i:i+3]
            for x,y in ((a,b),(b,c),(c,a)):edges[tuple(sorted((x,y)))]+=1;adj[x].add(y);adj[y].add(x)
        self.assertEqual(set(edges.values()),{2});seen=set();stack=[0]
        while stack:
            n=stack.pop()
            if n not in seen:seen.add(n);stack.extend(adj[n]-seen)
        self.assertEqual(len(seen),len(skin['v'])//3)
    def test_glb_skin(self):
        b=(R/'assets/spider_man_advanced.glb').read_bytes();self.assertEqual(struct.unpack_from('<4sII',b),(b'glTF',2,len(b)));size,tag=struct.unpack_from('<I4s',b,12);g=json.loads(b[20:20+size]);self.assertEqual(len(g['skins'][0]['joints']),37);self.assertEqual(len(g['animations']),21);self.assertIn('WEIGHTS_0',g['meshes'][0]['primitives'][0]['attributes']);self.assertIn('JOINTS_0',g['meshes'][0]['primitives'][0]['attributes']);bl=struct.unpack_from('<I',b,20+size)[0];self.assertEqual(bl,g['buffers'][0]['byteLength']);self.assertTrue(all(v['byteOffset']+v['byteLength']<=bl for v in g['bufferViews']))
    def test_fingers_lenses(self):
        names={j['name'] for j in rig['joints']};self.assertTrue({'lens_L','lens_R','index_1_R','thumb_2_L'}<=names);self.assertNotEqual(rig['clips']['point'][1][1]['index_1_R'],rig['clips']['point'][1][1]['middle_1_R']);self.assertIn('hang_facepalm',rig['clips'])
    def test_dialogue_filters(self):
        self.assertEqual(len(BANK),len({x['text'] for x in BANK}));self.assertEqual(len(BANK),len({x['id'] for x in BANK}));s=DialogueSelector(seed=1)
        for ch in {x['character'] for x in BANK}:
            for event in {x['event'] for x in BANK if x['character']==ch}:
                for language in ('en','hi-Latn'):
                    for level in ('friendly','savage'):
                        d=s.pick(ch,event,language,level);self.assertEqual((d['character'],d['event'],d['language'],d['level']),(ch,event,language,level))
        self.assertEqual(s.pick('spider_man','snooze',snoozes=3)['level'],'savage')
    def test_persistence_and_no_repeat(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'history.json';a=DialogueSelector(p,1);first=a.pick('spider_man','water')['id'];b=DialogueSelector(p,1);self.assertNotEqual(first,b.pick('spider_man','water')['id']);b.clear();self.assertEqual(DialogueSelector(p).history,{})
    def test_detail_indices(self):
        for p in rig['parts']:
            self.assertEqual(len(p['i'])%3,0);self.assertTrue(all(isinstance(i,int) and 0<=i<len(p['v'])//3 for i in p['i']))
    def test_strict_spiderman_no_repeat(self):
        s=DialogueSelector(seed=9)
        for language in ('en','hi-Latn'):
            for level in ('friendly','savage'):
                a=s.pick('spider_man','water',language,level);b=s.pick('spider_man','water',language,level);self.assertNotEqual(a['id'],b['id'])
    def test_dual_anchor(self):self.assertEqual(len(rig['scenes']['slingshot'][0]['anchor2']),2)
if __name__=='__main__':unittest.main()
