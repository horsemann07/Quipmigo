#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
[[ "$(uname -s)" == Darwin ]] || { echo "The macOS bundle must be built on macOS."; exit 1; }
[[ -x .venv/bin/python ]] || { echo "Run bash scripts/setup.sh first"; exit 1; }
.venv/bin/python main.py --check
ARCH="$(.venv/bin/python -c 'import platform; print(platform.machine())')"
case "$ARCH" in arm64|x86_64) ;; *) echo "Unsupported architecture $ARCH"; exit 1;; esac
VERSION="$(.venv/bin/python -c 'from desktop.core import VERSION; print(VERSION)')"
export QUIPMIGO_BUILD_ARCH="$ARCH" QUIPMIGO_BUILD_VERSION="$VERSION"
mkdir -p output/macos
.venv/bin/python -m PyInstaller --noconfirm --clean --distpath output/macos --workpath output/build-macos packaging/macos/Quipmigo.spec
APP="output/macos/Quipmigo.app"
test -x "$APP/Contents/MacOS/Quipmigo"
"$APP/Contents/MacOS/Quipmigo" --check
"$APP/Contents/MacOS/Quipmigo" --diagnostics
codesign --verify --deep --strict "$APP"
mkdir -p output/macos-release
ZIP="output/macos-release/Quipmigo-v${VERSION}-macOS-${ARCH}-Beta.zip"
rm -f "$ZIP"
ditto -c -k --sequesterRsrc --keepParent "$APP" "$ZIP"
# Confirm the archive preserves the application layout and executable symlinks.
unzip -tq "$ZIP"
echo "Local beta bundle: $APP"
echo "Portable archive: $ZIP (ad-hoc signed, not notarized)"
# Create a drag-to-Applications disk image (not notarized).
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT
ditto "$APP" "$STAGE/Quipmigo.app"
ln -s /Applications "$STAGE/Applications"
DMG="output/macos-release/Quipmigo-v${VERSION}-macOS-${ARCH}-Beta.dmg"
rm -f "$DMG"
hdiutil create -volname "Quipmigo Beta" -srcfolder "$STAGE" -format UDZO -ov "$DMG"
hdiutil verify "$DMG"
echo "Disk image: $DMG"
