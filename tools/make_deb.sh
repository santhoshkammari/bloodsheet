#!/bin/sh
# Builds the .deb for the current tree: ./tools/make_deb.sh [VERSION]
# The version defaults to package.blood's. Output: dist/bloodsheet_<ver>_<arch>.deb
set -e
here=$(cd "$(dirname "$0")/.." && pwd)
ver=${1:-$(sed -n 's/.*version: "\([^"]*\)".*/\1/p' "$here/package.blood")}
arch=$(dpkg --print-architecture)
[ -x "$here/bloodsheet" ] || { echo "build first: blood build --opt 3 -o bloodsheet" >&2; exit 1; }
work=$(mktemp -d)
pkg=$work/bloodsheet
mkdir -p $pkg/DEBIAN $pkg/usr/bin $pkg/usr/share/applications \
         $pkg/usr/share/icons/hicolor/scalable/apps $pkg/usr/share/doc/bloodsheet
install -m755 "$here/bloodsheet" $pkg/usr/bin/bloodsheet
install -m644 "$here/linux/bloodsheet.desktop" $pkg/usr/share/applications/
install -m644 "$here/linux/bloodsheet.svg" $pkg/usr/share/icons/hicolor/scalable/apps/
install -m644 "$here/LICENSE" $pkg/usr/share/doc/bloodsheet/copyright
cat > $pkg/DEBIAN/control <<EOF
Package: bloodsheet
Version: $ver
Architecture: $arch
Maintainer: Santhosh Kammari <santhoshkammari@users.noreply.github.com>
Section: office
Priority: optional
Depends: libc6
Description: Fast, small spreadsheet for X11
 Bloodsheet opens and edits CSV, TSV, JSON, parquet, xlsx, xlsb, xls, ods and
 plain text. It draws straight into shared memory over the X11 socket: no
 toolkit, no GPU, starts in milliseconds and stays small beside other
 programs. Formulas, sorting, find and replace, undo, clipboard and a CSV
 that stays on disk.
Homepage: https://github.com/santhoshkammari/bloodsheet
EOF
mkdir -p "$here/dist"
rm -f "$here/dist/bloodsheet_${ver}_${arch}.deb"
dpkg-deb --build --root-owner-group $pkg "$here/dist/bloodsheet_${ver}_${arch}.deb"
rm -rf $work
echo "built dist/bloodsheet_${ver}_${arch}.deb"