#!/bin/sh
# Installs the latest Bloodsheet release on Linux x86_64:
#   curl -fsSL https://raw.githubusercontent.com/santhoshkammari/bloodsheet/main/curl-install.sh | sh
# System-wide (dpkg) when sudo is ready, otherwise into ~/.local. Remove with:
#   sudo dpkg -r bloodsheet   or   rm ~/.local/bin/bloodsheet
set -e
repo=santhoshkammari/bloodsheet
arch=$(dpkg --print-architecture 2>/dev/null || uname -m)
[ "$arch" = x86_64 ] && arch=amd64
[ "$arch" = amd64 ] || { echo "bloodsheet releases are amd64 only (this machine: $(uname -m))" >&2; exit 1; }
tag=$(curl -fsSLI -o /dev/null -w '%{url_effective}' "https://github.com/$repo/releases/latest")
ver=${tag##*/}
case $ver in v[0-9]*) ;; *) echo "could not find the latest release at github.com/$repo" >&2; exit 1 ;; esac
num=${ver#v}
base="https://github.com/$repo/releases/download/$ver"
deb="bloodsheet_${num}_amd64.deb"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
echo "downloading $deb"
curl -fsSL -o "$tmp/$deb" "$base/$deb"
curl -fsSL -o "$tmp/SHA256SUMS" "$base/SHA256SUMS"
( cd "$tmp" && grep " $deb\$" SHA256SUMS | sha256sum -c - >/dev/null ) || { echo "checksum mismatch, not installing" >&2; exit 1; }
if command -v dpkg >/dev/null && sudo -n true 2>/dev/null; then
    sudo dpkg -i "$tmp/$deb"
    echo "installed system-wide: $(command -v bloodsheet)"
    bloodsheet --version
elif command -v dpkg-deb >/dev/null; then
    dpkg-deb -x "$tmp/$deb" "$tmp/x"
    bin=$HOME/.local/bin; share=${XDG_DATA_HOME:-$HOME/.local/share}
    mkdir -p "$bin" "$share/applications" "$share/icons/hicolor/scalable/apps"
    install -m755 "$tmp/x/usr/bin/bloodsheet" "$bin/bloodsheet"
    install -m644 "$tmp/x/usr/share/applications/bloodsheet.desktop" "$share/applications/bloodsheet.desktop"
    install -m644 "$tmp/x/usr/share/icons/hicolor/scalable/apps/bloodsheet.svg" "$share/icons/hicolor/scalable/apps/bloodsheet.svg"
    sed -i "s|^Exec=bloodsheet|Exec=$bin/bloodsheet|" "$share/applications/bloodsheet.desktop"
    update-desktop-database "$share/applications" 2>/dev/null || true
    echo "installed $bin/bloodsheet (no sudo; re-run with passwordless sudo for a system-wide install)"
    "$bin/bloodsheet" --version
else
    tarball="bloodsheet-${num}-linux-x86_64.tar.gz"
    curl -fsSL -o "$tmp/$tarball" "$base/$tarball"
    tar xzf "$tmp/$tarball" -C "$tmp"
    mkdir -p "$HOME/.local/bin"
    install -m755 "$tmp/bloodsheet-${num}/bloodsheet" "$HOME/.local/bin/bloodsheet"
    echo "installed $HOME/.local/bin/bloodsheet"
    "$HOME/.local/bin/bloodsheet" --version
fi