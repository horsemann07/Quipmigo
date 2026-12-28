"""Runtime integrity, privacy-safe diagnostics, and local SQLite backups."""
import hashlib, json, os, sqlite3, tempfile, sys, platform
from pathlib import Path
from importlib.metadata import version, PackageNotFoundError

ASSET = 'assets/desktop_overlay.html'
MANIFEST = 'assets/runtime-integrity.json'

def digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def verify_runtime(root):
    root = Path(root).resolve()
    try:
        manifest = root / MANIFEST
        if manifest.stat().st_size > 4096: return False
        data = json.loads(manifest.read_text(encoding='utf-8'))
        asset = root / ASSET
        return (isinstance(data, dict) and data.get('file') == ASSET
                and asset.resolve().is_relative_to(root) and not asset.is_symlink()
                and asset.stat().st_size == data.get('bytes')
                and digest(asset) == data.get('sha256'))
    except (OSError, ValueError, TypeError): return False

def local_renderer_allowed(path, target, *, local=True, query='', host=''):
    """Only the exact bundled file; fragments used for renderer selection are OK."""
    if not local or query or host or not target: return False
    try: return Path(target).resolve() == Path(path).resolve()
    except (OSError, ValueError, TypeError): return False

def db_health(path):
    path = Path(path)
    if not path.is_file(): return {'status':'not_created'}
    try:
        db = sqlite3.connect(path.resolve().as_uri()+'?mode=ro', uri=True, timeout=1)
        try:
            check = db.execute('PRAGMA quick_check').fetchall()
            fk = db.execute('PRAGMA foreign_key_check').fetchone()
            return {'status':'ok' if check==[('ok',)] and fk is None else 'failed',
                    'schema':db.execute('PRAGMA user_version').fetchone()[0]}
        finally: db.close()
    except sqlite3.Error: return {'status':'unavailable'}

def backup_database(source, destination):
    """Consistent online backup; never overwrite a backup or the source."""
    source, destination = Path(source).resolve(), Path(destination).absolute()
    if not source.is_file(): raise FileNotFoundError('Task database does not exist')
    if source == destination.resolve(): raise ValueError('Backup must differ from source')
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation avoids clobbering a previous backup, even under a race.
    with destination.open('xb'): pass
    try:
        src=sqlite3.connect(source.as_uri()+'?mode=ro', uri=True, timeout=2)
        try:
            dst=sqlite3.connect(destination, timeout=2)
            try: src.backup(dst)
            finally: dst.close()
        finally: src.close()
        if db_health(destination)['status'] != 'ok': raise RuntimeError('Backup integrity check failed')
    except BaseException:
        destination.unlink(missing_ok=True)
        raise
    return destination

def diagnostics(root, data):
    from .platforms import platform_api
    from dataclasses import asdict
    packages={}
    for name in ('PySide6','PyInstaller'):
        try: packages[name]=version(name)
        except PackageNotFoundError: packages[name]='not installed'
    return {'python':platform.python_version(),'platform':sys.platform,
            'sqlite':sqlite3.sqlite_version,'packages':packages,
            'platform_capabilities':asdict(platform_api.capabilities),
            'runtime_integrity':verify_runtime(root),'database':db_health(Path(data)/'tasks.sqlite3'),
            'unsafe_webengine_overrides_present':any(k in os.environ for k in ('QTWEBENGINE_DISABLE_SANDBOX','QTWEBENGINE_CHROMIUM_FLAGS','QTWEBENGINE_REMOTE_DEBUGGING','QTWEBENGINEPROCESS_PATH')),
            'scope':'No task descriptions, usernames, paths, logs, or device identifiers included.'}

def secure_environment():
    """Do not inherit Chromium flags or remote-debug settings into production."""
    removed=[]
    for key in ('QTWEBENGINE_DISABLE_SANDBOX','QTWEBENGINE_CHROMIUM_FLAGS','QTWEBENGINE_REMOTE_DEBUGGING','QTWEBENGINEPROCESS_PATH'):
        if key in os.environ:
            os.environ.pop(key);removed.append(key)
    return removed


def migrate_legacy_data(target, legacy=None):
    """Copy the previous brand's user data once; never overwrite either store.

    The desktop launcher holds the legacy QLockFile before calling this.
    A SQLite backup includes committed WAL transactions. Publish a staged
    directory only after all copies succeed; prior data remains untouched.
    """
    import shutil
    target = Path(target)
    legacy = Path(legacy) if legacy is not None else target.with_name('DexMate')
    if target.exists() or not legacy.is_dir():
        return False
    if legacy.is_symlink():
        raise ValueError('Legacy data directory is a symbolic link; migrate manually.')
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.quipmigo-migration-', dir=target.parent) as tmp:
        stage = Path(tmp) / 'data'
        stage.mkdir()
        for name in ('tasks.sqlite3', 'settings.json', 'comedy-history.json'):
            source = legacy / name
            if source.is_symlink():
                raise ValueError('Legacy data file is a symbolic link; migrate manually.')
            if not source.exists():
                continue
            if not source.is_file():
                raise ValueError('Legacy data entry is not a regular file.')
            if name == 'tasks.sqlite3':
                backup_database(source, stage / name)
            else:
                shutil.copy2(source, stage / name)
        if target.exists():
            return False
        stage.rename(target)
    return True
