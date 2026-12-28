import unittest,tempfile,json,re
from pathlib import Path
from desktop.duo import GROUPS,SCENES,DUO_SKILLS,DuoRotation,dialogue
from desktop.core import Settings,choose_character

class DuoTests(unittest.TestCase):
    def test_catalog(self):
        self.assertEqual([len(v) for v in GROUPS.values()],[6,2,1,1,1,1])
        self.assertEqual(len(SCENES),12)
        self.assertEqual(len(DUO_SKILLS),13)
        self.assertEqual(set(SCENES),{'W01','W02','W03','W04','W05','W06','M01','M02','AM01','PM06','T01','C01'})
        self.assertEqual(GROUPS['deadline'],['T01'])
        self.assertEqual(GROUPS['celebration'],['C01'])
    def test_rotation_and_restart(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'duo.json'
            for group,rows in GROUPS.items():
                ids=[DuoRotation(path).pick(group) for _ in rows]
                self.assertEqual(len(set(ids)),len(rows))
                self.assertEqual(DuoRotation(path).pick(group),ids[0])
    def test_invalid_data(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'history.json';p.write_text('{"water":[null,{}, "C01", "W01", "W01"]}')
            r=DuoRotation(p);self.assertEqual(r.history['water'],['W01'])
            self.assertNotEqual(r.pick('water'),'W01')
    def test_settings(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'settings.json';Settings(character='duo',duo_skill='W02').save(p)
            s=Settings.load(p);self.assertEqual((s.character,s.duo_skill),('duo','W02'))
            p.write_text('{"character":"duo","duo_skill":"missing"}')
            self.assertEqual(Settings.load(p).duo_skill,'auto')
        for char in ('spider','grogu','duo'):
            for _ in range(20):self.assertNotEqual(choose_character('random',char),char)
    def test_dialogue(self):
        self.assertIn('Jerry: Test joke',dialogue('water','Test joke','all'))
        self.assertIn('paani',dialogue('water','Test joke','hi-Latn'))
        self.assertIn('We both need a break',dialogue('evening','Test joke','all','PM06'))
