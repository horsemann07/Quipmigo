# -*- mode: python ; coding: utf-8 -*-
"""macOS bundle recipe; build with bash scripts/build.sh on the target architecture."""
import os
from pathlib import Path
root = Path(SPECPATH).resolve().parents[1]
version = os.environ['QUIPMIGO_BUILD_VERSION']
arch = os.environ['QUIPMIGO_BUILD_ARCH']
a = Analysis(
    [str(root/'main.py')], pathex=[str(root)], binaries=[],
    datas=[
        (str(root/'assets/branding'), 'assets/branding'),
        (str(root/'assets/ui'), 'assets/ui'),
        (str(root/'assets/desktop_overlay.html'), 'assets'),
        (str(root/'assets/runtime-integrity.json'), 'assets'),
    ],
    hiddenimports=['AppKit','Foundation','Quartz'],
    hookspath=[], hooksconfig={}, runtime_hooks=[], excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='Quipmigo',
          debug=False, bootloader_ignore_signals=False, strip=False, upx=False,
          console=False, argv_emulation=False, target_arch=arch,
          codesign_identity=None, entitlements_file=None)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='Quipmigo')
app = BUNDLE(coll, name='Quipmigo.app', icon=str(root/'assets/branding/symbol.png'),
             bundle_identifier='io.github.horsemann07.quipmigo', version=version,
             info_plist={'CFBundleDisplayName':'Quipmigo',
                         'CFBundleShortVersionString':version,
                         'CFBundleVersion':version,
                         'NSHighResolutionCapable':True})
