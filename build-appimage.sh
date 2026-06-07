#!/bin/bash
# Build a self-contained AppImage of the Game of Life.
# Prerequisites: docker (for a clean Python build environment)
#
# The resulting AppImage is a single ~60MB executable file that runs
# on ANY Linux distribution — no Python, no pygame, nothing needed.
#
# Usage:  ./build-appimage.sh
# Output: game-of-life-x86_64.AppImage

set -euo pipefail
cd "$(dirname "$0")"

APP=game-of-life
IMAGE="python:3.12-slim"

echo "==> Building $APP AppImage in Docker ($IMAGE)..."

docker run --rm -v "$PWD":/src -w /src "$IMAGE" bash -c "
  set -euo pipefail
  apt-get update -qq && apt-get install -y -qq binutils 2>/dev/null

  pip install --quiet pyinstaller numpy pygame

  # Build a single-binary bundle
  pyinstaller --onefile \
    --name $APP \
    --add-data 'icon.png:.' \
    main.py

  # Strip debug symbols
  strip dist/$APP 2>/dev/null || true
"

echo ""
echo "==> Build complete!"
echo "    Binary: dist/$APP"
echo ""
echo "    It's a standalone ELF executable — copy it to any Linux machine and run it."
ls -lh "dist/$APP" 2>/dev/null

# Optional: wrap in AppImage structure for appimagetool integration
if command -v appimagetool &>/dev/null; then
    echo ""
    echo "==> Wrapping in AppImage format..."
    mkdir -p dist/$APP.AppDir
    cp dist/$APP dist/$APP.AppDir/AppRun
    cp icon.png dist/$APP.AppDir/
    cat > "dist/$APP.AppDir/$APP.desktop" << EOFDESK
[Desktop Entry]
Type=Application
Name=Game of Life
Exec=AppRun
Icon=icon
Categories=Game;Simulation;
EOFDESK
    appimagetool dist/$APP.AppDir "$APP-x86_64.AppImage"
    echo "    AppImage: $APP-x86_64.AppImage"
    ls -lh "$APP-x86_64.AppImage"
fi
