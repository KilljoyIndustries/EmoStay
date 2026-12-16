#!/bin/sh
set -eu
cd "$(dirname "$0")"
app="$HOME/.local/share/emostay"
menu="$HOME/.local/share/applications"
mkdir -p "$app" "$menu"
install -m755 emostay.py "$app/"
install -m644 emoji.json LICENSE UNICODE-LICENSE.txt "$app/"
sed "s|^Exec=.*|Exec=\"$app/emostay.py\"|" emostay.desktop > "$menu/emostay.desktop"
echo "Installed EmoStay. Launch from your Applications menu."
