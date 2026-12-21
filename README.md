# EmoStay

**It stays open. That's the feature.**

Pin the emoji picker beside your chat. Pick an emoji, keep typing, then pick another. EmoStay stays where you put it, even when you switch workspaces on Linux Mint Cinnamon.

![EmoStay adds three emoji to one message without closing the picker](demo.gif)

[Download for Linux Mint](https://github.com/KilljoyIndustries/EmoStay/releases/latest) · [Release notes](CHANGELOG.md) · [Report a problem](https://github.com/KilljoyIndustries/EmoStay/issues)

## Install on Linux Mint

1. Open **Download for Linux Mint** above and select `emostay_1.0.0_all.deb` under **Assets**.
2. Double-click the downloaded file and choose **Install**.
3. Open **EmoStay** from the Mint menu. Click a text field in your chat, then choose an emoji.

The package includes the desktop launcher and declares its dependencies so Mint can install them for you. To check the download, put `SHA256SUMS` and the installer in the same folder and run `sha256sum -c SHA256SUMS` there.

## Pick, paste, repeat

| Action | How |
| --- | --- |
| Search 3,781 emoji | Type a name or alias like `lol`. Press Enter to pick the first result. |
| Save a favorite | Right-click an emoji. Right-click it again to remove it. |
| Find a recent pick | Open the clock tab. The star tab holds your favorites. |
| Browse a category | Scroll through the whole list in one window. |
| Move or resize | Drag the title or the bottom-right corner. EmoStay remembers its size and position. |
| Keep the picker on top | Use the pin. It starts enabled at each launch. |

**Every pick replaces your clipboard.** On X11, automatic paste sends Ctrl+V to the target window. If you close that window, the emoji is still available to paste yourself. Toggle the clipboard button to switch to copy only, especially in terminals and apps with different shortcuts.

The release was tested on Linux Mint 22.3 Cinnamon with X11. On Wayland, use manual paste. Window placement and pinning depend on your desktop. Some newer emoji need an updated font.

## Privacy and removal

EmoStay works offline. No account, ads, subscriptions or telemetry. It keeps your settings, favorites and 35 most recent picks in `~/.config/emostay/settings.json`. Close the app before deleting that file to reset your preferences.

Remove the package through Mint's package manager. If you used the per-user installer below, remove `~/.local/share/applications/emostay.desktop` and `~/.local/share/emostay/` instead.

## Run from source

Use system Python 3 with `python3-gi`, `gir1.2-gtk-3.0`, `fonts-noto-color-emoji`, `libx11-6` and `libxtst6`. From the source directory, run `/usr/bin/python3 emostay.py`. For a per-user menu entry, run `sh install.sh`. Choose one installation method to avoid a local launcher overriding a newer package.

Build a Debian package with `sh package.sh`. Run the isolated GUI checks with `sh tests/run.sh`. They require Xvfb, xauth, Metacity, wmctrl and xwininfo. The tests use a temporary display, clipboard and settings directory.

To rebuild the catalog, pass [Unicode Emoji 16.0 test data](https://unicode.org/Public/emoji/16.0/emoji-test.txt) to `python3 catalog.py` on standard input and save its output as `emoji.json`.

The code uses the [MIT license](LICENSE). The catalog uses the [Unicode License](UNICODE-LICENSE.txt).

A [Killjoy Industries](https://github.com/KilljoyIndustries) project. 😐
