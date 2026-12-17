import json,tempfile,unittest
from pathlib import Path
from desktop.core import Settings,SKILLS,EVENTS,blocked,popup_position,ROOT
class DesktopCoreTest(unittest.TestCase):
 def test_default(self):
  s=Settings();self.assertEqual(s.entrance,'random');self.assertFalse(s.dnd);self.assertTrue(s.fullscreen);self.assertEqual(s.response_timeout,10)
 def test_roundtrip(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'settings.json';s=Settings(theme='light',entrance='wall_right',language='hi-Latn',humour='savage',speed='2',dnd=True,monitor='primary');s.save(p);self.assertEqual(Settings.load(p),s);self.assertEqual(list(Path(d).iterdir()),[p])
 def test_invalid_values(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'settings.json';p.write_text(json.dumps(dict(entrance=[],theme='bad',dnd='true',response_timeout=-5,fullscreen=0,language={},speed=2,monitor=None)), encoding='utf-8');self.assertEqual(Settings.load(p),Settings());p.write_text('{broken', encoding='utf-8');self.assertEqual(Settings.load(p),Settings())
 def test_event_payload(self):
  for e in EVENTS:self.assertEqual(Settings().request(e)['event'],e)
  with self.assertRaises(ValueError):Settings().request('invalid')
 def test_blocking(self):
  self.assertTrue(blocked(Settings(),True));self.assertTrue(blocked(Settings(dnd=True)));self.assertTrue(blocked(Settings(),fullscreen=True));self.assertFalse(blocked(Settings(fullscreen=False),fullscreen=True));self.assertFalse(blocked(Settings()))
 def test_popup_positions(self):
  for a in [(0,0,1920,1040),(-1280,-100,1280,720),(1200,0,800,600)]:
   for root in [{'x':-1,'y':2},{'x':1.4,'y':-.2},{'x':.5,'y':.5}]:
    x,y=popup_position(a,(360,160),root);self.assertGreaterEqual(x,a[0]);self.assertGreaterEqual(y,a[1]);self.assertLessEqual(x+360,a[0]+a[2]);self.assertLessEqual(y+160,a[1]+a[3])
 def test_skill_count(self):self.assertEqual(len(SKILLS)-1,13)
 def test_renderer_asset(self):
  s=(ROOT/'assets/desktop_overlay.html').read_text(encoding='utf-8');self.assertIn('window.dexDesktop=',s);self.assertIn('background:transparent!important',s);self.assertIn("if(mode!=='ready')desktopRAF=requestAnimationFrame(frame)",s)
if __name__=='__main__':unittest.main()
