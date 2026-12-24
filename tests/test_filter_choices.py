"""Checklists encode all and individual choices as existing settings values."""
import tempfile
import unittest
from pathlib import Path
from desktop.filter_choices import selected_choices,filter_value,toggle_choice
from desktop.core import Settings
from desktop.comedy import DesktopComedy
from desktop.core import ROOT

class FilterChoicesTests(unittest.TestCase):
    def test_roundtrip_existing_values(self):
        for humour,values in ((False,('all','en','hi-Latn')),(True,('smart','all','friendly','savage'))):
            for value in values:
                self.assertEqual(filter_value(selected_choices(value,humour=humour),humour=humour,smart=value=='smart'),value)
    def test_select_both_and_switch(self):
        selection=selected_choices('en')
        selection=toggle_choice(selection,'hi-Latn',True)
        self.assertEqual(filter_value(selection),'all')
        selection=toggle_choice(selection,'en',False)
        self.assertEqual(filter_value(selection),'hi-Latn')
        self.assertEqual(toggle_choice(selection,'hi-Latn',False),('hi-Latn',))
    def test_humour_combination(self):
        s=toggle_choice(('friendly',),'savage',True,humour=True)
        self.assertEqual(filter_value(s,humour=True,smart=True),'smart')
        self.assertEqual(filter_value(s,humour=True,smart=False),'all')
        self.assertEqual(filter_value(toggle_choice(s,'friendly',False,humour=True),humour=True),'savage')
    def test_invalid_empty_and_unknown(self):
        for selection in ((),('abc',)):
            with self.assertRaises(ValueError):filter_value(selection)
    def test_real_bank_and_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'settings.json';a=DesktopComedy(ROOT/'assets/desktop_overlay.html',Path(tmp)/'history.json',seed=4)
            for language in ('all','en','hi-Latn'):
                for mode in ('smart','all','friendly','savage'):
                    s=Settings(language=filter_value(selected_choices(language)),humour=filter_value(selected_choices(mode,humour=True),humour=True,smart=mode=='smart'))
                    s.save(path);self.assertEqual(Settings.load(path),s)
                    row=a.pick('water',s.language,s.humour)
                    self.assertIn(s.language,('all',row['language']))
                    self.assertIn(s.humour,('smart','all',row['level']))
