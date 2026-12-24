#!/usr/bin/env bash
set -euo pipefail

BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

mkdir -p \
    "$HOME/.local/share/applications" \
    "$HOME/.config/autostart" \
    "$HOME/.config/fish/functions" \
    "$HOME/.local/share/icons/hicolor/scalable/apps" \
    "$HOME/.local/share/icons/hicolor/256x256/apps"

cp "$BASE/assets/smx-r47-studio.svg" "$HOME/.local/share/icons/hicolor/scalable/apps/smx-r47-studio.svg"
cp "$BASE/assets/smx-r47-studio.png" "$HOME/.local/share/icons/hicolor/256x256/apps/smx-r47-studio.png"

sed "s|__APP_DIR__|$BASE|g" "$BASE/packaging/smx-r47-studio.desktop" > "$HOME/.local/share/applications/smx-r47-studio.desktop"
sed "s|__APP_DIR__|$BASE|g" "$BASE/packaging/smx-r47-apply.desktop" > "$HOME/.config/autostart/smx-r47-apply.desktop"
sed "s|__APP_DIR__|$BASE|g" "$BASE/packaging/smx-r47.fish" > "$HOME/.config/fish/functions/smx-r47.fish"

if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -f -t "$HOME/.local/share/icons/hicolor" >/dev/null 2>&1 || true
fi
if command -v kbuildsycoca6 >/dev/null 2>&1; then
    kbuildsycoca6 --noincremental >/dev/null 2>&1 || true
fi

echo "User installation complete (icons, .desktop, autostart, Fish 'smx-r47')."

if [[ "${1:-}" == "--udev" ]]; then
    sudo cp "$BASE/packaging/99-smx-r47.rules" /etc/udev/rules.d/
    sudo udevadm control --reload-rules
    sudo udevadm trigger
    echo "udev rule installed."
else
    echo "Optional udev rule: sudo cp $BASE/packaging/99-smx-r47.rules /etc/udev/rules.d/ && sudo udevadm control --reload-rules && sudo udevadm trigger"
fi
