#!/bin/sh
# Install AI WorkStation as a Linux app in Omalauncher.
set -e
SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/.local/share/ai-workstation"
APPS="$HOME/.local/share/applications"
ICONS="$HOME/.local/share/icons/hicolor/256x256/apps"

mkdir -p "$DEST" "$APPS" "$ICONS"
for f in index.html style.css app.js server.py run.sh icon.svg icon-user.svg silk.png; do
  cp "$SRC/$f" "$DEST/$f"
  chmod 644 "$DEST/$f"
done
chmod 755 "$DEST" "$DEST/run.sh" "$DEST/server.py"

ICON_NAME="ai-workstation"
if command -v rsvg-convert >/dev/null 2>&1; then
  rsvg-convert -w 256 "$SRC/icon.svg" > "$ICONS/ai-workstation.png"
elif command -v convert >/dev/null 2>&1; then
  convert -background none "$SRC/icon.svg" -resize 256x256 "$ICONS/ai-workstation.png"
else
  cp "$SRC/icon.svg" "$DEST/icon.svg"
  ICON_NAME="$DEST/icon.svg"
fi

cat > "$APPS/ai-workstation.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=AI WorkStation
Comment=Локальная рабочая станция для ИИ-агентов через OpenCode
Exec=env AI_WS_LAUNCHER=1 "$DEST/run.sh"
Icon=$ICON_NAME
Terminal=false
Categories=Utility;Development;
StartupWMClass=eva
DESKTOP

chmod 755 "$APPS" "$ICONS"
[ -f "$ICONS/ai-workstation.png" ] && chmod 644 "$ICONS/ai-workstation.png"
chmod 644 "$APPS/ai-workstation.desktop"
echo "AI WorkStation installed for Omalauncher: $DEST"
echo "Desktop entry: $APPS/ai-workstation.desktop"
