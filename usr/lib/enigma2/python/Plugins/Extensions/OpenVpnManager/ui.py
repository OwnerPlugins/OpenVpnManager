# -*- coding: utf-8 -*-
"""OpenVpnManager - look and base screen (same style as IPK Maker), drawn for 1920x1080 and scaled to HD / WQHD."""
import os
import re

from enigma import getDesktop, eTimer, eListboxPythonMultiContent, gFont, \
    RT_HALIGN_LEFT, RT_HALIGN_RIGHT, RT_VALIGN_CENTER, RT_VALIGN_BOTTOM
from twisted.internet.threads import deferToThread

from Components.ActionMap import ActionMap
from Components.Label import Label
from Components.MenuList import MenuList
from Components.MultiContent import MultiContentEntryText
try:
    from Components.MultiContent import MultiContentEntryPixmapAlphaBlend as PixEntry
except ImportError:
    from Components.MultiContent import MultiContentEntryPixmapAlphaTest as PixEntry
from Components.Sources.StaticText import StaticText
from Screens.MessageBox import MessageBox
from Screens.Screen import Screen
from Tools.LoadPixmap import LoadPixmap

from . import _, PLUGIN_PATH, debug

try:
    F = getDesktop(0).size().width() / 1920.0
except Exception:
    F = 1.0
RES = "wqhd" if F > 1.2 else "fhd" if F > 0.75 else "hd"
IMG = os.path.join(PLUGIN_PATH, "images", RES)


def S(v):
    return int(round(v * F))


C_TEXT, C_MUTED, C_LIGHT, C_WHITE = 0xe8edf5, 0x8ea3c2, 0xd6e4f7, 0xffffff
C_YELLOW, C_GREEN, C_ORANGE, C_INFO, C_RED = 0xffcc00, 0x5fd38a, 0xffb86b, 0xcfe0f5, 0xff7a7a
LEFT = RT_HALIGN_LEFT | RT_VALIGN_CENTER
RIGHT = RT_HALIGN_RIGHT | RT_VALIGN_CENTER
BOTTOM = RT_HALIGN_LEFT | RT_VALIGN_BOTTOM
DOT = u"  \u00b7  "


def _scale(skin):
    if abs(F - 1.0) < 0.01:
        return skin
    skin = re.sub(r'(position|size)="(\d+),(\d+)"', lambda m: '%s="%d,%d"' %
                  (m.group(1), S(int(m.group(2))), S(int(m.group(3)))), skin)
    return re.sub(r'font="(\w+);(\d+)"', lambda m: 'font="%s;%d"' % (m.group(1), max(13, S(int(m.group(2))))), skin)


def fit(text, width, font):
    """Cuts the text with '...' when it does not fit the width (estimate)."""
    text = (text or "").replace("\n", " ")
    room, used = width / (font * 0.52), 0
    for i, ch in enumerate(text):
        used += 1.95 if ord(ch) >= 0x2e80 else 1  # Chinese characters are twice as wide
        if used > room:
            return text[:max(1, i - 3)].rstrip() + "..."
    return text


def pix(name):
    return LoadPixmap(path=os.path.join(IMG, name + ".png"))


def picture(name, x, y, size):
    return ('<widget name="%s" position="%d,%d" size="%d,%d" alphatest="blend" zPosition="3" />' %
            (name, x, y, size, size))


def box(x, y, w, h, fill="#0a111e", border="#23324d"):
    return ('<eLabel position="%d,%d" size="%d,%d" backgroundColor="%s" zPosition="1" />'
            '<eLabel position="%d,%d" size="%d,%d" backgroundColor="%s" zPosition="1" />' %
            (x, y, w, h, border, x + 2, y + 2, w - 4, h - 4, fill))


def label(name, x, y, w, h, size, color="#e8edf5", bg="#0e1626", extra=""):
    return ('<widget name="%s" position="%d,%d" size="%d,%d" font="Regular;%d" foregroundColor="%s" '
            'backgroundColor="%s" transparent="1" zPosition="3" %s/>' % (name, x, y, w, h, size, color, bg, extra))


def key_box(x, w, key, name, room):
    """A key that is not a colour (MENU, HELP...) drawn in the bottom bar, with its label."""
    return (box(x, 930, w, 42, "#1c2c49", "#8ea3c2") +
            '<eLabel position="%d,932" size="%d,38" text="%s" font="Regular;21" halign="center" valign="center" '
            'foregroundColor="#ffffff" backgroundColor="#1c2c49" transparent="1" zPosition="3" />' % (x + 2, w - 4, key) +
            label(name, x + w + 10, 922, room, 58, 21, "#e8edf5", "#0a111e", 'valign="center" '))


def frame(name, content, title_x=36, step=440):
    """Common window: border, title bar, content area, colour-key bar (a colour every step pixels)."""
    keys = ""
    for i, k in enumerate(("red", "green", "yellow", "blue")):
        x = 36 + i * step
        keys += ('<ePixmap position="%d,934" size="34,34" pixmap="%s/key_%s.png" alphatest="blend" zPosition="2" />'
                 '<widget source="key_%s" render="Label" position="%d,922" size="%d,58" font="Regular;26" '
                 'valign="center" foregroundColor="#e8edf5" backgroundColor="#0a111e" transparent="1" zPosition="3" />' %
                 (x, IMG, k, k, x + 50, step - 60))
    return _scale(
        '<screen name="%s" position="center,center" size="1800,1000" flags="wfNoBorder" backgroundColor="#05080f">'
        '<eLabel position="0,0" size="1800,1000" backgroundColor="#23324d" zPosition="-2" />'
        '<eLabel position="2,2" size="1796,996" backgroundColor="#0e1626" zPosition="-1" />'
        '<eLabel position="2,2" size="1796,76" backgroundColor="#13233d" zPosition="1" />'
        '<eLabel position="2,78" size="1796,2" backgroundColor="#23324d" zPosition="1" />'
        '<widget name="title" position="%d,14" size="1000,50" font="Regular;34" foregroundColor="#e8edf5" '
        'backgroundColor="#13233d" transparent="1" zPosition="3" valign="center" />'
        '<widget name="headright" position="1050,20" size="714,40" font="Regular;22" halign="right" valign="center" '
        'foregroundColor="#8ea3c2" backgroundColor="#13233d" transparent="1" zPosition="3" />'
        '<eLabel position="2,902" size="1796,2" backgroundColor="#23324d" zPosition="1" />'
        '<eLabel position="2,904" size="1796,94" backgroundColor="#0a111e" zPosition="1" />'
        '%s%s</screen>' % (name, title_x, keys, content))


def list_widget(name, x, y, w, h):
    return ('<widget name="%s" position="%d,%d" size="%d,%d" backgroundColor="#0e1626" '
            'backgroundColorSelected="#1e5aa8" foregroundColor="#e8edf5" foregroundColorSelected="#ffffff" '
            'scrollbarMode="showOnDemand" zPosition="2" />' % (name, x, y, w, h))


def divider(x):
    return '<eLabel position="%d,80" size="2,822" backgroundColor="#23324d" zPosition="1" />' % x


class Rows(MenuList):
    """Hand-drawn list (MultiContent): each entry is [key, graphic elements...]."""

    def __init__(self, height, fonts):
        MenuList.__init__(self, [], enableWrapAround=False, content=eListboxPythonMultiContent)
        for i, size in enumerate(fonts):
            self.l.setFont(i, gFont("Regular", S(size)))
        self.l.setItemHeight(S(height))

    def key(self):
        cur = self.l.getCurrentSelection()
        return cur[0] if cur else None

    def fill(self, rows, index=None):
        """New content, keeping the cursor where it was."""
        old = self.getSelectedIndex() if self.list else 0
        self.setList(rows)
        if rows:
            self.moveToIndex(min(len(rows) - 1, old if index is None else index))


def T(x, y, w, h, text, font=0, color=C_TEXT, sel=C_WHITE, flags=LEFT):
    return MultiContentEntryText(pos=(S(x), S(y)), size=(S(w), S(h)), font=font, flags=flags, text=text,
                                 color=color, color_sel=sel)


def P(x, y, size, name):
    return PixEntry(pos=(S(x), S(y)), size=(S(size), S(size)), png=pix(name))


class Timer(object):
    def __init__(self, callback):
        self.t = eTimer()
        try:
            self.conn = self.t.timeout.connect(callback)
        except AttributeError:
            self.t.callback.append(callback)

    def start(self, ms, once=False):
        self.t.start(ms, once)

    def stop(self):
        self.t.stop()


class State(object):
    """What the threads may look at. openATV empties a screen (self.__dict__.clear()) as soon as it is closed, so a
    thread that is still working must never read the attributes of the screen."""

    def __init__(self):
        self.gone = self.busy = False


class BaseScreen(Screen):
    """Title, colour keys, HELP on every screen, errors shown instead of crashing Enigma2."""
    page = "start"  # page of the guide opened by HELP / INFO

    def setupBase(self, title, keys):
        self["title"] = Label(title)
        self["headright"] = Label("")
        for k, txt in zip(("red", "green", "yellow", "blue"), keys):
            self["key_" + k] = StaticText(txt)
        self._title, self._first = title, None
        self.state = State()
        self.onLayoutFinish.append(self._baseLayout)
        self.onClose.append(self._baseClose)

    def atStart(self, fn):
        """fn runs when the window is ready. onLayoutFinish only accepts methods of the screen: openATV
        would pass anything else to exec()."""
        self._first = fn

    def _baseLayout(self):
        self.setTitle(self._title)
        if self._first:
            self.guard(self._first)()

    def _baseClose(self):
        self.state.gone = True

    @property
    def busy(self):
        return self.state.busy

    def guard(self, fn):
        def wrapped(*args, **kwargs):
            try:
                return fn(*args, **kwargs)
            except Exception:
                last = debug.error("%s.%s" % (self.__class__.__name__, getattr(fn, "__name__", "?")))
                try:
                    self.message(_("Unexpected error:\n%s") % last, MessageBox.TYPE_ERROR)
                except Exception:
                    pass
        return wrapped

    def actions(self, mapping):
        mapping.setdefault("info", self.openGuide)
        mapping.setdefault("displayHelp", self.openGuide)
        self["actions"] = ActionMap(
            ["OkCancelActions", "ColorActions", "DirectionActions", "MenuActions", "EPGSelectActions", "HelpActions",
             "NumberActions"],
            dict((k, self._key(v)) for k, v in mapping.items()), -1)

    def _key(self, fn):
        """A key must answer 1 (handled): openATV hands the value back to Enigma2, which wants a number."""
        safe = self.guard(fn)

        def pressed():
            safe()
            return 1
        return pressed

    def openGuide(self):
        from .guide import GuideScreen
        self.session.open(GuideScreen, self.page)

    def openCB(self, callback, screen, *args, **kwargs):
        self.session.openWithCallback(self.guard(callback), screen, *args, **kwargs)

    def message(self, text, kind=MessageBox.TYPE_INFO, timeout=-1):
        self.session.open(MessageBox, text, kind, timeout=timeout)

    def run(self, fn, done, failed, *args):
        """fn in a thread, done/failed back in the GUI (only if the screen is still open)."""
        state = self.state

        def finish(result):
            state.busy = False
            if not state.gone:
                self.guard(done)(result)

        def error(failure):
            state.busy = False
            if not state.gone:
                self.guard(failed)(failure.value)
            else:
                debug.error("thread", repr(failure.value))
        state.busy = True
        deferToThread(fn, *args).addCallbacks(finish, error)
