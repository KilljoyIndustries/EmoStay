"""Run via tests/run.sh on a disposable X11 display only."""
import os
import subprocess
import sys
import traceback
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

if not os.environ.get('DISPLAY') or os.environ.get('EMOSTAY_TEST_DISPLAY') != os.environ['DISPLAY']:
    sys.exit('Use sh tests/run.sh')
sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
from emostay import DATA, Gdk, GLib, Gio, Gtk, Palette, STATE

app = Gtk.Application(application_id='io.github.emostay.Test', flags=Gio.ApplicationFlags.NON_UNIQUE)
app.register()
passed = False


def editor():
    window = Gtk.Window(title='Scratch message')
    entry = Gtk.Entry()
    window.add(entry)
    window.show_all()
    entry.grab_focus()
    window.present()
    return window, entry


def checks():
    assert len(DATA) == len({row[0] for row in DATA}) == 3781
    assert not STATE.exists()
    window, text = editor()
    p = Palette(app)
    yield 500
    assert p.auto.get_active() and p.pin.get_active()
    assert p.get_window().get_state() & Gdk.WindowState.ABOVE
    for _ in range(8):
        other, _entry = editor()
        yield 225
        assert p.target == other.get_window()
        other.destroy()
        window.present()
        yield 240
        assert p.target == window.get_window()
    print('PASS · eight window switches and closures')

    for glyph in ['😐', '😂', '😎']:
        p.present()
        yield 180
        p.choose(glyph)
        yield 250
    assert text.get_text() == '😐😂😎' and p.get_visible(), text.get_text()
    assert p.recent[:3] == ['😎', '😂', '😐']
    print('PASS · repeated automatic insertion and recent picks')

    # A delayed paste must not target a different window or new clipboard text.
    target = window.get_window()
    other, other_text = editor()
    yield 220
    cb = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
    with patch.object(p.paste, 'send') as send:
        p.deliver(target, p.serial, 6, '😎')
        p.deliver(other.get_window(), p.serial - 1, 0, '😎')
        cb.set_text('replaced', -1)
        p.deliver(other.get_window(), p.serial, 0, '😎')
        send.assert_not_called()
    assert other_text.get_text() == ''
    other.destroy()
    window.present()
    yield 240
    p.present()
    yield 180
    window.destroy()
    p.choose('🙂')
    yield 260
    assert p.get_visible() and cb.wait_for_text() == '🙂'
    print('PASS · stale target, changed clipboard and closed destination')

    p.auto.set_active(False)
    p.search.set_text('lol')
    yield 400
    assert '😂' in p.items
    glyph = p.items[0]
    p.search.emit('activate')
    yield 150
    assert cb.wait_for_text() == glyph
    p.favorite(p.grid.get_child_at(0, 0), SimpleNamespace(button=3), glyph)
    p.select(None, 0)
    yield 300
    assert p.items == [glyph]
    for group in (2, 3):
        p.select(None, group)
        yield 380
        adj = p.scroll.get_vadjustment()
        assert adj.get_value() == 0
        adj.set_value(adj.get_upper())
        yield 180
        i = len(p.items) - 1
        assert p.grid.get_child_at(i % 7, i // 7).get_label() == p.items[-1]
        assert adj.get_value() > 300
    p.search.set_text('face')
    yield 400
    assert len(p.items) > 56 and p.scroll.get_vadjustment().get_value() == 0
    print('PASS · search, Enter, manual copy, favorites and scrolling')

    p.resize(475, 510)
    yield 550
    size = tuple(p.get_size())
    assert size == (475, 510), size
    p.pin.set_active(False)
    p.close()
    yield 350
    p = Palette(app)
    yield 500
    assert tuple(p.get_size()) == size and p.pin.get_active()
    assert glyph in p.favs and p.recent[0] == glyph and not p.auto.get_active()
    subprocess.run(['wmctrl', '-n', '2'], check=True)
    yield 250
    subprocess.run(['wmctrl', '-s', '1'], check=True)
    yield 280
    wid = hex(p.get_window().get_xid())
    assert 'IsViewable' in subprocess.check_output(['xwininfo', '-id', wid], text=True)
    print('PASS · resize, saved preferences, pinned relaunch and workspace switch')
    p.destroy()


steps = checks()


def advance():
    global passed
    try:
        delay = next(steps)
    except StopIteration:
        passed = True
        Gtk.main_quit()
    except Exception:
        traceback.print_exc()
        Gtk.main_quit()
    else:
        GLib.timeout_add(delay, advance)
    return False


GLib.idle_add(advance)
Gtk.main()
sys.exit(0 if passed else 1)
