#!/usr/bin/python3
"""A persistent emoji palette for GTK desktops."""
import ctypes as C
import json
import os
from pathlib import Path
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib, Gio

ROOT = Path(__file__).resolve().parent
STATE = Path(GLib.get_user_config_dir()) / "emostay" / "settings.json"
DATA = json.loads((ROOT / "emoji.json").read_text())
NAMES = {e:n for e,n,g in DATA}
GROUPS = list(dict.fromkeys(g for e,n,g in DATA))
ALIASES = {"😂":"lol tears laughing funny haha", "🤣":"lol rofl funny haha",
           "👍":"yes like ok", "❤️":"love", "💩":"shit poop", "🙏":"thanks please",
           "😎":"cool", "😈":"devil mischievous", "😭":"cry tears", "🔥":"lit hot",
           "💀":"dead", "🥰":"love", "😆":"lol haha", "👋":"hello bye"}
INDEX = [(e, (e+' '+n+' '+ALIASES.get(e,'')+' '+ALIASES.get(e[0], '')).casefold(), g)
         for e,n,g in DATA]
CSS = b"""
window, #palette, viewport, grid {background:#1c1d20; color:#f3f3f4;}
#palette {border:1px solid #424449; border-radius:10px; padding:9px;}
button {background:none; box-shadow:none; border:0; color:#bcbec7; min-width:0;
 min-height:0; padding:0; border-radius:7px; text-shadow:none;}
button:hover {background:#35383e;color:white;}
button:checked {background:#20473f;color:#80efcf;}
button:disabled {color:#54575c;}
#title {font-size:15px;font-weight:bold;}
#hint {color:#abaeb6;font-size:12px;}
#section {color:#dfe0e4;font-weight:bold;font-size:12px;}
entry {background:#292b30; color:white; border:1px solid #393c43;
 border-radius:8px; padding:3px 8px; box-shadow:none;}
entry:focus {border-color:#56cda9;}
#glyph {font-family:"Noto Color Emoji";font-size:24px;}
#tab {font-size:16px;}
#grip {color:#92959a;}
"""
def load():
    try:
        return json.loads(STATE.read_text())
    except (OSError, ValueError):
        return {}

class Paste:
    """Only send Ctrl+V after the selected X11 window has regained focus."""
    def __init__(self):
        x = self.x = C.CDLL("libX11.so.6")
        xt = self.xt = C.CDLL("libXtst.so.6")
        ptr = C.c_void_p
        x.XOpenDisplay.argtypes = [C.c_char_p]
        x.XOpenDisplay.restype = ptr
        x.XKeysymToKeycode.argtypes = [ptr, C.c_ulong]
        x.XFlush.argtypes = [ptr]
        xt.XTestFakeKeyEvent.argtypes = [ptr,C.c_uint,C.c_int,C.c_ulong]
        self.display = x.XOpenDisplay(None)
        if not self.display:
            raise OSError("X11 unavailable")

    def send(self):
        ctrl, v = [self.x.XKeysymToKeycode(self.display,k) for k in (0xffe3, 0x76)]
        if not ctrl or not v:
            return False
        for key,down in ((ctrl,1),(v,1),(v,0),(ctrl,0)):
            self.xt.XTestFakeKeyEvent(self.display,key,down,0)
        self.x.XFlush(self.display)
        return True

class Palette(Gtk.ApplicationWindow):
    def __init__(self,app):
        super().__init__(application=app,title="EmoStay")
        self.set_icon_name("face-smile")
        self.set_decorated(False)
        self.set_keep_above(True)
        self.set_focus_on_map(False)
        self.s = load()
        self.favs = self.s.get("favorites",[])
        self.recent = self.s.get("recent",[])
        self.target = self.paste = None
        self.timer = self.save_timer = self.serial = 0
        self.group = 0
        self.screen = self.get_screen()
        if "X11" in type(self.get_display()).__name__:
            try:
                self.paste = Paste()
                self.track(self.screen)
                self.poll = GLib.timeout_add(120,self.track,self.screen)
                self.connect("destroy",lambda *_:GLib.source_remove(self.poll))
            except (OSError,AttributeError):
                self.paste = None
        self.set_default_size(*self.s.get("size",[360,407]))
        if "position" in self.s:
            x,y = self.s["position"]
            d = self.get_display()
            r = d.get_monitor_at_point(x,y).get_workarea()
            self.move(max(r.x,min(x,r.x+r.width-340)),max(r.y,min(y,r.y+r.height-150)))
        style = Gtk.CssProvider()
        style.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(self.screen,style,800)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=6,name="palette")
        self.add(box)
        def row():
            bar = Gtk.Box(spacing=2)
            box.pack_start(bar,False,False,0)
            return bar
        top = row()
        drag = Gtk.EventBox()
        drag.add(Gtk.Label(label="  EmoStay",name="title",xalign=0))
        drag.connect("button-press-event",self.drag)
        top.pack_start(drag,True,True,0)
        def control(bar,icon,tip,fn,toggle=False):
            b = Gtk.ToggleButton() if toggle else Gtk.Button()
            b.add(Gtk.Image.new_from_icon_name(icon,Gtk.IconSize.MENU))
            b.set_tooltip_text(tip)
            b.set_size_request(30,29)
            b.set_focus_on_click(False)
            b.connect("clicked",fn)
            bar.pack_start(b,False,False,0)
            return b
        self.auto = control(top,"edit-paste-symbolic","Paste automatically (X11)",self.toggle_mode,True)
        self.auto.set_active(bool(self.paste and self.s.get("auto",True)))
        self.auto.set_sensitive(bool(self.paste))
        self.pin = control(top,"view-pin-symbolic","Keep on top",self.set_pinned,True)
        self.pin.set_active(True)
        control(top,"window-close-symbolic","Quit EmoStay",lambda b:self.close())
        self.search = Gtk.SearchEntry(placeholder_text="Search emoji")
        self.search.connect("search-changed",lambda e:self.refresh())
        self.search.connect("activate",lambda e:self.choose(self.items[0]) if self.items else None)
        box.pack_start(self.search,False,False,0)
        tabs = row()
        tabs.set_homogeneous(True)
        self.tabs = []
        for i,(symbol,tip) in enumerate(zip(["★","◷","😀","👋","🐾","🍕","🚗","⚽","💡","🔣","🏁"],
                                             ["Favorites","Recent"]+GROUPS)):
            b = Gtk.ToggleButton(label=symbol,name="tab")
            b.set_size_request(26,31)
            b.set_tooltip_text(tip)
            b.set_focus_on_click(False)
            b.connect("clicked",self.select,i)
            self.tabs.append(b)
            tabs.pack_start(b,True,True,0)
        self.section = Gtk.Label(name="section",xalign=0)
        box.pack_start(self.section,False,False,0)
        self.scroll = Gtk.ScrolledWindow()
        self.scroll.set_policy(Gtk.PolicyType.NEVER,Gtk.PolicyType.AUTOMATIC)
        box.pack_start(self.scroll,True,True,0)
        self.grid = Gtk.Grid(column_homogeneous=True)
        self.scroll.add(self.grid)
        foot = row()
        self.hint = Gtk.Label(name="hint",xalign=0)
        foot.pack_start(self.hint,True,True,0)
        grip = Gtk.EventBox()
        grip.add(Gtk.Label(label=" ◢",name="grip"))
        grip.connect("button-press-event",self.resize_grip)
        foot.pack_start(grip,False,False,0)
        self.mode()
        self.select(None,2)
        self.connect("configure-event",self.changed)
        self.connect("delete-event",lambda *_:self.save())
        self.show_all()
        self.set_pinned(self.pin)

    def set_pinned(self,button):
        pinned = button.get_active()
        self.set_keep_above(pinned)
        if pinned:
            self.stick()
        else:
            self.unstick()

    def x_request(self,fn):
        # Foreign windows may disappear between an X11 lookup and its reply.
        display = self.get_display()
        display.error_trap_push()
        try:
            value = fn()
        finally:
            error = display.error_trap_pop()
        return None if error else value

    def read_active(self):
        win = self.screen.get_active_window()
        if not win or win.is_destroyed():
            return None
        if win == self.get_window() or win.get_type_hint()==Gdk.WindowTypeHint.NORMAL:
            return win
        return None

    def track(self,screen,*args):
        win = self.x_request(self.read_active)
        if win != self.get_window():
            self.target = win
        return True

    def drag(self,w,e):
        if e.button==1:
            self.begin_move_drag(1,int(e.x_root),int(e.y_root),e.time)

    def resize_grip(self,w,e):
        if e.button==1:
            self.begin_resize_drag(Gdk.WindowEdge.SOUTH_EAST,1,int(e.x_root),int(e.y_root),e.time)

    def changed(self,*args):
        if self.save_timer:
            GLib.source_remove(self.save_timer)
        self.save_timer = GLib.timeout_add(350,self.save)

    def save(self):
        self.save_timer = 0
        STATE.parent.mkdir(parents=True,exist_ok=True)
        self.s.update(favorites=self.favs,recent=self.recent,size=list(self.get_size()),
                      position=list(self.get_position()),auto=self.auto.get_active())
        tmp = STATE.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.s))
        tmp.replace(STATE)
        return False

    def toggle_mode(self,*args):
        if self.timer:
            GLib.source_remove(self.timer)
        self.mode()

    def mode(self,*args):
        if hasattr(self,"hint"):
            self.hint.set_text("Right-click to favorite" if self.auto.get_active() else "Copy only · Ctrl+V to paste")
            self.timer = 0
        return False

    def status(self,msg):
        self.hint.set_text(msg)
        if self.timer:
            GLib.source_remove(self.timer)
        self.timer = GLib.timeout_add(1800,self.mode)

    def select(self,button,i):
        if getattr(self,"updating",False):
            return
        self.group = i
        self.search.set_text("")
        self.refresh()

    def refresh(self):
        query = self.search.get_text().strip().casefold()
        self.updating = True
        for i,b in enumerate(self.tabs):
            b.set_active(not query and i==self.group)
        self.updating = False
        if query:
            words = query.split()
            self.items = [e for e,n,g in INDEX if all(w in n for w in words)]
            title = "Search results"
        elif self.group<2:
            self.items = list([self.favs,self.recent][self.group])
            title = ["Favorites","Recently used"][self.group]
        else:
            title = GROUPS[self.group-2]
            self.items = [e for e,n,g in INDEX if g==title]
        self.section.set_text(" "+title+"  ·  "+str(len(self.items)))
        for b in self.grid.get_children():
            b.destroy()
        for col in range(len(self.items) or 7,7):
            self.grid.attach(Gtk.Box(),col,0,1,1)
        if not self.items:
            msg = ("Try another search" if self.search.get_text().strip() else
                   "Right-click an emoji to save it here" if not self.group else "Your picks will appear here")
            self.grid.attach(Gtk.Label(label=msg,margin_top=30),0,0,7,1)
        for i,e in enumerate(self.items):
            b = Gtk.Button(label=e,name="glyph")
            b.set_size_request(44,43)
            b.set_focus_on_click(False)
            b.set_tooltip_text(NAMES[e]+("  ★" if e in self.favs else ""))
            b.connect("clicked",lambda b,s=e:self.choose(s))
            b.connect("button-press-event",self.favorite,e)
            self.grid.attach(b,i%7,i//7,1,1)
        self.grid.show_all()
        self.scroll.get_vadjustment().set_value(0)

    def favorite(self,b,event,e):
        if event.button!=3:
            return False
        if e in self.favs:
            self.favs.remove(e)
            self.status("Removed from favorites")
        else:
            self.favs.insert(0,e)
            self.status("Saved to favorites")
        self.save()
        if self.group == 0 and not self.search.get_text().strip():
            GLib.idle_add(self.refresh)
        else:
            b.set_tooltip_text(NAMES[e]+("  ★" if e in self.favs else ""))
        return True

    def choose(self,e):
        self.serial += 1
        cb = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
        cb.set_text(e,-1)
        self.recent = [e]+[v for v in self.recent if v!=e][:34]
        self.save()
        if self.auto.get_active():
            self.track(self.screen)
        target = self.target
        if (self.auto.get_active() and target and not target.is_destroyed()
                and self.x_request(lambda: self.focus_target(target))):
            GLib.timeout_add(40,self.deliver,target,self.serial,0,e)
        else:
            self.status("Copied · Ctrl+V to paste")

    def focus_target(self,target):
        if not target.is_viewable():
            return False
        target.focus(Gtk.get_current_event_time())
        return True

    def deliver(self,target,serial,attempt,e):
        if serial!=self.serial:
            return False
        active = self.x_request(self.read_active)
        if active==target and not target.is_destroyed():
            if Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).wait_for_text()==e and self.x_request(self.read_active)==target and self.paste.send():
                self.status("Sent to active window")
                return False
        elif attempt<6 and (not active or active==self.get_window()):
            GLib.timeout_add(35,self.deliver,target,serial,attempt+1,e)
            return False
        self.status("Copied · Ctrl+V to paste")
        return False

def launch(app):
    if app.get_windows():
        app.get_windows()[0].present()
    else:
        Palette(app)

if __name__=="__main__":
    app = Gtk.Application(application_id="io.github.emostay.Palette")
    app.connect("activate",launch)
    app.run()
