import unittest
from desktop.recovery import decode_snapshot,recovery_reason,fallback_line
from desktop.core import ROOT,Settings
class RecoveryTests(unittest.TestCase):
 def test_json_bridge(self):
  self.assertEqual(decode_snapshot('{"mode":"talk","line":"boss’s jokes"}')['line'],'boss’s jokes')
  for bad in (None,'undefined','[]','{"mode":"bad"}'):
   self.assertIsNone(decode_snapshot(bad))
 def test_no_callback(self):
  self.assertIsNotNone(recovery_reason(9,0,0,'loading',0,'1'))
 def test_stuck_entrance(self):
  self.assertIsNotNone(recovery_reason(16,0,15,'entrance',0,'1'))
  self.assertIsNone(recovery_reason(16,0,15,'entrance',0,'0.5'))
 def test_stuck_exit(self):
  self.assertIsNotNone(recovery_reason(30,0,29,'responding',10,'1'))
  self.assertIsNone(recovery_reason(30,0,29,'talk',10,'1'))
 def test_native_dialogue(self):
  for event in ('water','morning','evening','movement','entertainment'):
   self.assertTrue(fallback_line(ROOT/'assets/desktop_overlay.html',Settings().request(event)))
