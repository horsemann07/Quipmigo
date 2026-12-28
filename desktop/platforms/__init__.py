"""Select one backend; new platforms implement the same small interface."""
import sys
from .base import Platform, data_directory, resource_root

def select(platform=None):
    platform = sys.platform if platform is None else platform
    if platform == 'win32':
        from .windows import WindowsPlatform
        return WindowsPlatform()
    if platform == 'darwin':
        from .macos import MacPlatform
        return MacPlatform()
    return Platform()

platform_api = select()
