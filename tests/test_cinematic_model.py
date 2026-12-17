import json,struct,unittest,math,collections
from pathlib import Path
R=Path(__file__).resolve().parents[1]
class CinematicModel(unittest.TestCase):
    def test_cinematic_mesh_and_glb(self):
        d=json.loads((R/'assets/cinematic_rig.json').read_text(encoding='utf-8')); s=d['skin']; self.assertEqual(len(d['joints']),37); self.assertEqual(len(d['scenes']),13); self.assertEqual(len(d['clips']),21)
        self.assertEqual(len(s['c']),len(s['v'])); self.assertTrue(all(math.isfinite(x) and 0<=x<=1 for x in s['c'])); self.assertTrue(all(abs(sum(s['w'][i:i+4])-1)<1e-5 for i in range(0,len(s['w']),4)))
        self.assertTrue(all(0<=j<len(d['joints']) for j in s['j'])); self.assertTrue(all(0<=j<len(s['v'])//3 for j in s['i']))
        b=(R/'assets/spider_man_cinematic.glb').read_bytes(); self.assertEqual(struct.unpack_from('<4sII',b),(b'glTF',2,len(b))); size,tag=struct.unpack_from('<I4s',b,12); g=json.loads(b[20:20+size]); self.assertEqual(len(g['skins'][0]['joints']),37);self.assertEqual(len(g['animations']),21);self.assertTrue('COLOR_0' in g['meshes'][0]['primitives'][0]['attributes']); self.assertTrue(all(v['byteOffset']+v['byteLength']<=g['buffers'][0]['byteLength'] for v in g['bufferViews']))
    def test_offline_preview_includes_runtime(self):
        s=(R/'playground/Spider-Man-Cinematic.html').read_text(encoding='utf-8');self.assertIn('const CIN=',s);self.assertIn('id="scrub"',s);self.assertNotIn('<script src=',s);self.assertIn('function webSegments',s)
