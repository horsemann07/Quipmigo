import unittest
from desktop.hover_logic import HoverGate,popup_location
from desktop.core import ROOT

class TrayBrand105(unittest.TestCase):
    def test_hover_delay_and_leave(self):
        g=HoverGate()
        self.assertFalse(g.update(True,False,0))
        self.assertFalse(g.update(True,False,.5))
        self.assertTrue(g.update(True,False,.6))
        self.assertFalse(g.update(False,False,.7))
        self.assertFalse(g.update(True,False,2))
    def test_menu_suppression_until_leave(self):
        g=HoverGate();g.update(True,False,0)
        self.assertTrue(g.update(True,False,1))
        self.assertFalse(g.update(True,True,2))
        self.assertFalse(g.update(True,False,3))
        g.update(False,False,4);g.update(True,False,5)
        self.assertTrue(g.update(True,False,6))
    def test_click_suppresses_hover(self):
        g=HoverGate();g.update(True,False,0);g.reset(suppress=True)
        self.assertFalse(g.update(True,False,5))
        g.update(False,False,6);g.update(True,False,7)
        self.assertTrue(g.update(True,False,8))
    def test_bottom_and_top_placement(self):
        self.assertEqual(popup_location((1900,1040,20,20),(260,150),(0,0,1920,1040)),(1660,882))
        self.assertEqual(popup_location((0,0,20,20),(260,150),(0,0,1920,1040)),(0,28))
    def test_negative_monitor_origin(self):
        x,y=popup_location((-1910,-20,20,20),(260,150),(-1920,-1080,1920,1040))
        self.assertTrue(-1920<=x<=-260 and -1080<=y<=-190)
    def test_logo_and_packaging(self):
        p=ROOT/'assets/branding'
        self.assertTrue((p/'logo.png').read_bytes().startswith(b'\x89PNG'))
        self.assertTrue((p/'symbol.png').read_bytes().startswith(b'\x89PNG'))
        ico=(p/'quipmigo.ico').read_bytes();self.assertEqual(ico[:4],b'\x00\x00\x01\x00');self.assertGreaterEqual(int.from_bytes(ico[4:6],'little'),7)
        s=(ROOT/'scripts/build.cmd').read_text(encoding='utf-8');self.assertIn('--icon "%CD%\\assets\\branding\\quipmigo.ico"',s);self.assertIn('assets\\branding;assets/branding',s)
