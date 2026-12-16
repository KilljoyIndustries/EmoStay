#!/bin/sh
set -eu
umask 022
cd "$(dirname "$0")"
root=$(mktemp -d)
mkdir -p "$root/DEBIAN" "$root/usr/share/emostay" "$root/usr/share/applications"
chmod 755 "$root"
cat > "$root/DEBIAN/control" <<'CONTROL'
Package: emostay
Version: 1.0.0
Architecture: all
Maintainer: EmoStay contributors <emostay@localhost>
Section: utils
Priority: optional
Depends: python3, python3-gi, gir1.2-gtk-3.0, fonts-noto-color-emoji, libxtst6, libx11-6
Description: Persistent emoji palette for Linux desktops
 Search, save and paste emoji while keeping the palette visible.
CONTROL
install -m755 emostay.py "$root/usr/share/emostay/"
install -m644 emoji.json LICENSE UNICODE-LICENSE.txt "$root/usr/share/emostay/"
install -m644 emostay.desktop "$root/usr/share/applications/"
dpkg-deb --root-owner-group --build "$root" "${1:-emostay_1.0.0_all.deb}"
