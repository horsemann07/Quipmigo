import unittest
from desktop.core import popup_position
class ReminderAnchorTests(unittest.TestCase):
 def test_beside_left_and_right(self):
  area=(0,0,1920,1040);size=(365,270)
  x,y=popup_position(area,size,{'x':.25,'y':.85,'radius':.08})
  self.assertGreater(x,1920*.33);self.assertGreater(y,600)
  x,y=popup_position(area,size,{'x':.75,'y':.85,'radius':.08})
  self.assertLess(x+365,1920*.67);self.assertGreater(y,600)
 def test_wide_duo_above(self):
  x,y=popup_position((0,0,1920,1040),(365,270),{'x':.5,'y':.8,'radius':.38,'radiusY':.13})
  self.assertLess(y+270,1040*.67);self.assertAlmostEqual(x+365/2,960,delta=1)
 def test_invalid_and_negative_monitor(self):
  x,y=popup_position((-1280,-100,1280,720),(365,250),{'x':float('nan'),'y':None,'radius':-9})
  self.assertGreaterEqual(x,-1280);self.assertLessEqual(x+365,0)
  self.assertGreaterEqual(y,-100);self.assertLessEqual(y+250,620)
