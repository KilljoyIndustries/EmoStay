#!/bin/sh
# Start a dedicated display, settings folder and clipboard.
set -eu
cd "$(dirname "$0")/.."
appdir=${1:-"$PWD"}
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
export HOME="$scratch" XDG_CONFIG_HOME="$scratch/config" XDG_DATA_HOME="$scratch/data"
export XDG_CACHE_HOME="$scratch/cache" XDG_RUNTIME_DIR="$scratch/run"
mkdir -m 700 "$XDG_RUNTIME_DIR"
export GDK_BACKEND=x11 GSETTINGS_BACKEND=memory NO_AT_BRIDGE=1 GTK_USE_PORTAL=0 GIO_USE_VFS=local
export PYTHONDONTWRITEBYTECODE=1
unset WAYLAND_DISPLAY SESSION_MANAGER
export DBUS_SESSION_BUS_ADDRESS=disabled:
xvfb-run -a sh -ec '
    metacity --sm-disable >"$HOME/wm.log" 2>&1 &
    wm=$!
    trap "kill $wm 2>/dev/null || true" EXIT
    for i in $(seq 1 60); do
        wmctrl -m >/dev/null 2>&1 && break
        sleep 0.1
    done
    wmctrl -m >/dev/null || { cat "$HOME/wm.log"; exit 1; }
    EMOSTAY_TEST_DISPLAY="$DISPLAY" timeout 45 /usr/bin/python3 -I tests/palette.py "$1"
' test "$appdir"
