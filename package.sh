#!/bin/sh
set -eu
umask 022
cd "$(dirname "$0")"
# Fixed release date for repeatable builds, including from a source ZIP.
export SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH:-1797811200}"
root=$(mktemp -d)
trap 'rm -rf -- "$root"' EXIT
mkdir -p "$root/DEBIAN" "$root/usr/share/emostay" "$root/usr/share/applications" "$root/usr/share/doc/emostay"
chmod 755 "$root"
cat > "$root/DEBIAN/control" <<'CONTROL'
Package: emostay
Version: 1.0.0
Architecture: all
Maintainer: Killjoy Industries <hello@killjoyindustries.com>
Homepage: https://github.com/KilljoyIndustries/EmoStay
Section: utils
Priority: optional
Depends: python3, python3-gi, gir1.2-gtk-3.0, fonts-noto-color-emoji, libxtst6, libx11-6
Description: Persistent emoji picker for Linux desktops
 Pin a searchable palette beside a chat and pick several emoji without
 reopening it. Supports automatic paste on X11 and manual paste on Wayland.
CONTROL
install -m755 emostay.py "$root/usr/share/emostay/"
install -m644 emoji.json "$root/usr/share/emostay/"
install -m644 emostay.desktop "$root/usr/share/applications/"
install -m644 README.md CHANGELOG.md "$root/usr/share/doc/emostay/"
{ cat LICENSE; printf '\nEmoji catalog\n\n'; cat UNICODE-LICENSE.txt; } > "$root/usr/share/doc/emostay/copyright"
find "$root" -exec touch -d "@$SOURCE_DATE_EPOCH" {} +
dpkg-deb --root-owner-group --build "$root" "${1:-emostay_1.0.0_all.deb}"
