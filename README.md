# EmoStay

**It stays open. That's the feature.**

Pin EmoStay beside your chat, pick an emoji and keep typing. The picker stays where you left it, ready for the next one.

![Three emojis added to one message while EmoStay stays open](demo.gif)

## Get started

Download the .deb from [Releases](https://github.com/KilljoyIndustries/EmoStay/releases) when available, double-click it in Mint and choose Install. Alternatively run `sh install.sh`
from this source folder for a per-user installation. Choose one method.
Launch EmoStay from the Mint menu. No accounts, ads, subscriptions or telemetry. EmoStay runs offline.

Click a text field first, then pick an emoji. On X11 the clipboard button
enables automatic Ctrl+V into the previous normal window. Picking an emoji
replaces the clipboard. Disable automatic paste when using terminals or other
apps with different paste shortcuts. On Wayland use Ctrl+V manually. Window
placement and pinning depend on compositor support.

- Drag the title to move. Drag the bottom-right corner to resize.
- The pin starts enabled at every launch.
- Right-click to add or remove favorites. Use the star and clock for saved and recent picks.
- Search by English name or common alias. Enter picks the first result.
- Scroll continuously through each category or search result list. The X closes the app.

Settings and history stay in `~/.config/emostay/settings.json`.
To uninstall a per-user install, remove ~/.local/share/applications/emostay.desktop
and ~/.local/share/emostay. For a package install use Mint's package manager.

## Development

Run `/usr/bin/python3 emostay.py` using system Python 3 with python3-gi, gir1.2-gtk-3.0,
fonts-noto-color-emoji and libxtst6. Run `sh package.sh` to build a Debian package.
To refresh emoji.json, pipe https://unicode.org/Public/emoji/16.0/emoji-test.txt
through python3 catalog.py. Glyph rendering depends on the installed font.
Code is MIT licensed. Unicode data is covered by UNICODE-LICENSE.txt.

A [Killjoy Industries](https://github.com/KilljoyIndustries) project.
