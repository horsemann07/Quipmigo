"""Qt checklist smoke test; run with the app's PySide6 environment."""
import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication
from desktop.filter_controls import DialogueChecklist
app=QApplication([])
lang=DialogueChecklist('en');values=[];lang.selectionChanged.connect(values.append)
assert not lang.checks['en'].isEnabled()
lang.checks['hi-Latn'].click();assert lang.currentData()=='all' and values==['all']
lang.checks['en'].click();assert lang.currentData()=='hi-Latn'
lang.all_button.click();assert lang.currentData()=='all'
hum=DialogueChecklist('all',humour=True);assert not hum.smart.isChecked()
hum.smart.click();assert hum.currentData()=='smart'
hum.checks['friendly'].click();assert hum.currentData()=='savage' and not hum.smart.isEnabled()
hum.all_button.click();assert hum.currentData()=='smart' and hum.smart.isChecked()
hum.smart.click();assert hum.currentData()=='all'
assert hum.checks['friendly'].isChecked() and hum.checks['savage'].isChecked()
print('PASS: checkable language and humour, Select all, Smart Mix, legacy Mixed, no empty selection.')
