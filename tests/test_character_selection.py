import tempfile,unittest,json
from pathlib import Path
from desktop.core import Settings,choose_character,GROGU_SKILLS,popup_position
class CharacterSelection(unittest.TestCase):
 def test_defaults_and_migration(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'settings.json'
   p.write_text('{"theme":"light"}')
   self.assertEqual(Settings.load(p).character,'spider')
   for c in ['grogu','duo','random','spider']:
    Settings(character=c).save(p)
    self.assertEqual(Settings.load(p).character,c)
   p.write_text('{"character":"unknown"}')
   self.assertEqual(Settings.load(p).character,'spider')
 def test_random_avoids_immediate_repeat(self):
  self.assertIn(choose_character('random','spider'),('grogu','duo'))
  self.assertIn(choose_character('random','grogu'),('spider','duo'))
  self.assertEqual(choose_character('spider','spider'),'spider')
  self.assertIn(choose_character('random'),('spider','grogu','duo'))

 def test_skill_validation(self):
  self.assertEqual(len(GROGU_SKILLS),14)
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'settings.json';Settings(character='grogu',grogu_skill='9').save(p)
   self.assertEqual(Settings.load(p).grogu_skill,'9')
   p.write_text('{"grogu_skill": "invalid"}');self.assertEqual(Settings.load(p).grogu_skill,'auto')
 def test_popup_clearance(self):
  self.assertGreater(popup_position((0,0,1920,1080),(365,250),{'x':.5,'y':.8,'radius':.1})[0],popup_position((0,0,1920,1080),(365,250),{'x':.5,'y':.8})[0])
