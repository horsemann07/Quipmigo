"""Generate the Windows EXE version resource from desktop.core.VERSION."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from desktop.core import VERSION


def version_resource(version):
    if not re.fullmatch(r'\d+\.\d+\.\d+', version):
        raise ValueError('Expected a three-part numeric release version.')
    numbers = tuple(map(int, version.split('.'))) + (0,)
    if any(n > 65535 for n in numbers):
        raise ValueError('Windows version components must be <= 65535.')
    return f"""VSVersionInfo(
  ffi=FixedFileInfo(filevers={numbers}, prodvers={numbers},
    mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[StringFileInfo([StringTable('040904B0', [
    StringStruct('CompanyName', 'Quipmigo'),
    StringStruct('FileDescription', 'Quipmigo Desktop Companion'),
    StringStruct('FileVersion', '{version}'),
    StringStruct('InternalName', 'Quipmigo'),
    StringStruct('OriginalFilename', 'Quipmigo.exe'),
    StringStruct('ProductName', 'Quipmigo'),
    StringStruct('ProductVersion', '{version}')
  ])]), VarFileInfo([VarStruct('Translation', [1033, 1200])])]
)
"""


if __name__ == '__main__':
    target = ROOT / 'output' / 'build-info' / 'version.txt'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(version_resource(VERSION), encoding='utf-8')
    print(f'Prepared Windows version resource for {VERSION}.')
