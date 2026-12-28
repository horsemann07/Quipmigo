"""Quipmigo — cross-platform host; --check works without Qt."""
import argparse,json,logging,sys,sqlite3,tempfile
from pathlib import Path
from logging.handlers import RotatingFileHandler
from desktop.core import ROOT,VERSION,data_dir
from desktop.release import verify_runtime, diagnostics, secure_environment, backup_database, migrate_legacy_data
from desktop.platforms import platform_api
installation_guard = platform_api.installation_guard
set_app_identity = platform_api.set_app_identity

def check():
 p=ROOT/'assets/desktop_overlay.html'
 if not verify_runtime(ROOT):print('Renderer integrity check failed. Re-extract trusted release.');return 1
 text=p.read_text(encoding='utf-8')
 if 'window.dexDesktop=' not in text or 'desktop-css' not in text:print('Invalid renderer');return 1
 print(f'Quipmigo {VERSION}: local renderer present ({p.stat().st_size:,} bytes). Native desktop behavior is not checked by this command.');return 0

def run_desktop(a,removed,data_override=None):
 try:
  from PySide6.QtWidgets import QApplication,QMessageBox
  from PySide6.QtCore import QLockFile,QTimer
  from desktop.host import Host
 except ImportError as e:logging.exception('Missing Qt dependencies');print('Install requirements.txt:',e);return 1
 if not a.mock_macos:set_app_identity()
 app=QApplication([sys.argv[0]]);app.setApplicationName('Quipmigo macOS Simulator' if a.mock_macos else 'Quipmigo');app.setApplicationDisplayName(app.applicationName());app.setQuitOnLastWindowClosed(False)
 data=Path(data_override) if data_override is not None else data_dir()
 legacy=data.with_name('DexMate')
 # Use the same legacy lock as the old app; do not take a snapshot from an
 # active old UI or allow two migrations to race. No empty new DB on failure.
 if not a.mock_macos and not data.exists() and legacy.is_dir():
  old_lock=QLockFile(str(legacy/'instance.lock'));old_lock.setStaleLockTime(0)
  if not old_lock.tryLock(0):
   QMessageBox.warning(None,'Quipmigo','Exit DexMate from the system tray before importing your existing data, then try again.')
   return 1
  try:
   migrate_legacy_data(data,legacy)
  except Exception:
   logging.exception('Legacy data migration failed')
   QMessageBox.warning(None,'Quipmigo','Existing DexMate data could not be imported. The original data was preserved. Back it up and resolve the issue before retrying.')
   return 1
  finally:
   old_lock.unlock()
 data.mkdir(parents=True,exist_ok=True)
 lock=QLockFile(str(data/'instance.lock'));lock.setStaleLockTime(0)
 if not lock.tryLock(0):
  if a.show or a.demo:QMessageBox.information(None,'Quipmigo','Quipmigo is already running. Open it from the tray or menu bar.')
  return 0
 host=None
 try:
  handler=RotatingFileHandler(data/'quipmigo.log',maxBytes=512*1024,backupCount=2,encoding='utf-8')
  logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s',handlers=[handler])
  logging.info('Starting Quipmigo %s',VERSION)
  if removed:logging.warning('Ignored WebEngine environment overrides: %s',', '.join(removed))
  host=Host(app,data,a.cpu,safe=a.safe)
  if a.show or a.safe or a.mock_macos or not host.tray_available:host.show_dashboard()
  if a.mock_macos:host.dashboard.stack.setCurrentIndex(host.dashboard.stack.count()-1)
  if a.demo:QTimer.singleShot(350,lambda:host.start('water'))
  return app.exec()
 except Exception:
  logging.exception('Desktop startup failed')
  print('Startup failed. See '+str(data/'quipmigo.log'),file=sys.stderr)
  # Do not spin a modal Qt event loop after a native startup failure.
  return 1
 finally:
  try:
   if host is not None:host.quit()
  except Exception:logging.exception('Desktop cleanup failed')
  finally:lock.unlock()

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');parser.add_argument('--diagnostics',action='store_true');parser.add_argument('--backup',metavar='FILE',help='Create a new local database backup');parser.add_argument('--show',action='store_true',help='Open dashboard on startup');parser.add_argument('--demo',action='store_true',help='Play one water reminder preview');parser.add_argument('--cpu',action='store_true',help='Use CPU 3D fallback');parser.add_argument('--safe',action='store_true',help='Disable optional native event integrations for troubleshooting');parser.add_argument('--mock-macos',action='store_true',help='Simulate macOS scheduling using disposable data; no native integrations');a=parser.parse_args()
 if a.mock_macos and (a.check or a.diagnostics or a.backup or a.safe):parser.error('--mock-macos cannot be combined with --check, --diagnostics, --backup or --safe')
 if a.check:return check()
 if a.diagnostics:
  print(json.dumps(diagnostics(ROOT,data_dir()),indent=2));return 0
 if a.backup:
  try:backup_database(data_dir()/'tasks.sqlite3',a.backup);print('Backup created. Keep it private.');return 0
  except (OSError,ValueError,RuntimeError,sqlite3.Error) as e:print('Backup failed:',type(e).__name__);return 1
 if not verify_runtime(ROOT):print('Renderer integrity check failed. Re-extract trusted release.');return 1
 removed=secure_environment()
 try:
  if a.mock_macos:
   from desktop import platforms
   from desktop.platforms.mock_macos import MockMacPlatform
   platforms.platform_api=MockMacPlatform()
   with tempfile.TemporaryDirectory(prefix='quipmigo-macos-simulator-',ignore_cleanup_errors=True) as temp:
    try:return run_desktop(a,removed,temp)
    finally:logging.shutdown()
  with installation_guard():
   return run_desktop(a,removed)
 except Exception:
  logging.exception('Desktop initialization failed')
  return 1

if __name__=='__main__':sys.exit(main())
