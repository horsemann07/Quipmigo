"""DexMate V1.0.9 — Windows host; --check works without Qt."""
import argparse,json,logging,sys,sqlite3
from logging.handlers import RotatingFileHandler
from desktop.core import ROOT,VERSION,data_dir
from desktop.release import verify_runtime, diagnostics, secure_environment, backup_database

def check():
 p=ROOT/'assets/desktop_overlay.html'
 if not verify_runtime(ROOT):print('Renderer integrity check failed. Re-extract trusted release.');return 1
 text=p.read_text(encoding='utf-8')
 if 'window.dexDesktop=' not in text or 'desktop-css' not in text:print('Invalid renderer');return 1
 print(f'DexMate {VERSION}: local renderer present ({p.stat().st_size:,} bytes). Windows runtime is not checked by this command.');return 0

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');parser.add_argument('--diagnostics',action='store_true');parser.add_argument('--backup',metavar='FILE',help='Create a new local database backup');parser.add_argument('--show',action='store_true',help='Open dashboard on startup');parser.add_argument('--demo',action='store_true',help='Play one water reminder preview');parser.add_argument('--cpu',action='store_true',help='Use CPU 3D fallback');parser.add_argument('--safe',action='store_true',help='Disable optional native event integrations for troubleshooting');a=parser.parse_args()
 if a.check:return check()
 if a.diagnostics:
  print(json.dumps(diagnostics(ROOT,data_dir()),indent=2));return 0
 if a.backup:
  try:backup_database(data_dir()/'tasks.sqlite3',a.backup);print('Backup created. Keep it private.');return 0
  except (OSError,ValueError,RuntimeError,sqlite3.Error) as e:print('Backup failed:',type(e).__name__);return 1
 if not verify_runtime(ROOT):print('Renderer integrity check failed. Re-extract trusted release.');return 1
 removed=secure_environment()
 data=data_dir();data.mkdir(parents=True,exist_ok=True);handler=RotatingFileHandler(data/'dexmate.log',maxBytes=512*1024,backupCount=2,encoding='utf-8');logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s',handlers=[handler]);logging.info('Starting DexMate %s',VERSION)
 if removed:logging.warning('Ignored WebEngine environment overrides: %s',', '.join(removed))
 try:
  from PySide6.QtWidgets import QApplication,QMessageBox
  from PySide6.QtCore import QLockFile,QTimer
  from desktop.host import Host
 except ImportError as e:logging.exception('Missing Qt dependencies');print('Install requirements.txt:',e);return 1
 app=QApplication([sys.argv[0]]);app.setApplicationName('DexMate');app.setQuitOnLastWindowClosed(False)
 lock=QLockFile(str(data/'instance.lock'));lock.setStaleLockTime(0)
 if not lock.tryLock(0):
  if a.show or a.demo:QMessageBox.information(None,'DexMate','DexMate is already running. Double-click its tray icon.')
  return 0
 host=None
 try:
  host=Host(app,data,a.cpu,safe=a.safe)
  if a.show or a.safe or not host.tray_available:host.show_dashboard()
  if a.demo:QTimer.singleShot(350,lambda:host.start('water'))
  return app.exec()
 except Exception:
  logging.exception('Desktop startup failed')
  print('Startup failed. See '+str(data/'dexmate.log'),file=sys.stderr)
  # Do not spin a modal Qt event loop after a native startup failure.
  return 1
 finally:
  try:
   if host is not None:host.quit()
  except Exception:logging.exception('Desktop cleanup failed')
  finally:lock.unlock()

if __name__=='__main__':sys.exit(main())
