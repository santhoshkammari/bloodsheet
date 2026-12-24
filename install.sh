#!/bin/sh
# Installs for the current user: the program, its menu entry and its icon. Remove with: install.sh --remove
set -e
here=$(cd "$(dirname "$0")" && pwd); bin=$HOME/.local/bin; share=${XDG_DATA_HOME:-$HOME/.local/share}
if [ "$1" = --remove ]; then
    rm -f "$bin/bloodsheet" "$share/applications/bloodsheet.desktop" "$share/icons/hicolor/scalable/apps/bloodsheet.svg"; exit
fi
install -Dm755 "$here/bloodsheet" "$bin/bloodsheet"
install -Dm644 "$here/linux/bloodsheet.svg" "$share/icons/hicolor/scalable/apps/bloodsheet.svg"
install -Dm644 "$here/linux/bloodsheet.desktop" "$share/applications/bloodsheet.desktop"
sed -i "s|^Exec=bloodsheet|Exec=$bin/bloodsheet|" "$share/applications/bloodsheet.desktop"
update-desktop-database "$share/applications" 2>/dev/null || true
echo "installed $bin/bloodsheet"
