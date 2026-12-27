# -*- coding: utf-8 -*-
"""OpenVpnManager - look and base screen (same style as IPK Maker), drawn for 1920x1080 and scaled to HD / WQHD."""
import os
import re

from enigma import BT_SCALE, getDesktop, eTimer, eListboxPythonMultiContent, gFont, \
    RT_HALIGN_LEFT, RT_HALIGN_RIGHT, RT_VALIGN_CENTER, RT_VALIGN_BOTTOM
from twisted.internet.threads import deferToThread

from Components.ActionMap import ActionMap
from Components.Label import Label
from Components.MenuList import MenuList
from Components.MultiContent import MultiContentEntryText
from Components.Pixmap import Pixmap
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
# one set of images, drawn for 1920x1080: Enigma2 resizes it (scale="1" in the skins, BT_SCALE in the lists)
IMG = os.path.join(PLUGIN_PATH, "images")


BIG = [False]  # larger small texts, chosen in the settings


def font_of(size):
    """The small texts are the ones hard to read from far away."""
    return size if not BIG[0] or size > 24 else max(22, min(26, int(round(size * 1.15))))


def S(v):
    return int(round(v * F))


C_TEXT, C_MUTED, C_LIGHT, C_WHITE = 0xf2efec, 0xb0a8a0, 0xe6ddd4, 0xffffff
C_YELLOW, C_GREEN, C_ORANGE, C_INFO, C_RED = 0xffcc00, 0x5fd38a, 0xffb86b, 0xddd6cf, 0xff7a7a
LEFT = RT_HALIGN_LEFT | RT_VALIGN_CENTER
RIGHT = RT_HALIGN_RIGHT | RT_VALIGN_CENTER
BOTTOM = RT_HALIGN_LEFT | RT_VALIGN_BOTTOM
DOT = u"  \u00b7  "


def _scale(skin):
    if BIG[0]:
        skin = re.sub(r'font="(\w+);(\d+)"', lambda m: 'font="%s;%d"' % (m.group(1), font_of(int(m.group(2)))), skin)
    if abs(F - 1.0) < 0.01:
        return skin
    skin = re.sub(r'(position|size)="(\d+),(\d+)"', lambda m: '%s="%d,%d"' %
                  (m.group(1), S(int(m.group(2))), S(int(m.group(3)))), skin)
    return re.sub(r'font="(\w+);(\d+)"', lambda m: 'font="%s;%d"' % (m.group(1), max(13, S(int(m.group(2))))), skin)


def fit(text, width, font):
    """Cuts the text with '...' when it does not fit the width (estimate)."""
    text = (text or "").replace("\n", " ")
    room, used = width / (font_of(font) * 0.52), 0
    for i, ch in enumerate(text):
        used += 1.95 if ord(ch) >= 0x2e80 else 1  # Chinese characters are twice as wide
        if used > room:
            return text[:max(1, i - 3)].rstrip() + "..."
    return text


def pix(name):
    return LoadPixmap(path=os.path.join(IMG, name + ".png"))


def picture(name, x, y, size):
    return ('<widget name="%s" position="%d,%d" size="%d,%d" alphatest="blend" scale="1" zPosition="3" />' %
            (name, x, y, size, size))


def box(x, y, w, h, fill="#121213", border="#45403c"):
    return ('<eLabel position="%d,%d" size="%d,%d" backgroundColor="%s" zPosition="1" />'
            '<eLabel position="%d,%d" size="%d,%d" backgroundColor="%s" zPosition="1" />' %
            (x, y, w, h, border, x + 2, y + 2, w - 4, h - 4, fill))


def label(name, x, y, w, h, size, color="#f2efec", bg="#1a1a1b", extra=""):
    return ('<widget name="%s" position="%d,%d" size="%d,%d" font="Regular;%d" foregroundColor="%s" '
            'backgroundColor="%s" transparent="1" zPosition="3" %s/>' % (name, x, y, w, h, size, color, bg, extra))


def key_box(x, w, key, name, room):
    """A key that is not a colour (MENU, HELP...) drawn in the bottom bar, with its label."""
    return (box(x, 930, w, 42, "#3a342f", "#b0a8a0") +
            '<eLabel position="%d,932" size="%d,38" text="%s" font="Regular;21" halign="center" valign="center" '
            'foregroundColor="#ffffff" backgroundColor="#3a342f" transparent="1" zPosition="3" />' % (x + 2, w - 4, key) +
            label(name, x + w + 10, 922, room, 58, 21, "#f2efec", "#121213", 'valign="center" '))


def frame(name, content, title_x=36, step=440):
    """Common window: border, title bar, content area, colour-key bar (a colour every step pixels)."""
    keys = ""
    for i, k in enumerate(("red", "green", "yellow", "blue")):
        x = 36 + i * step
        keys += ('<widget name="dot_%s" position="%d,934" size="34,34" pixmap="%s/key_%s.png" alphatest="blend" scale="1" zPosition="2" />'
                 '<widget source="key_%s" render="Label" position="%d,922" size="%d,58" font="Regular;26" '
                 'valign="center" foregroundColor="#f2efec" backgroundColor="#121213" transparent="1" zPosition="3" />' %
                 (k, x, IMG, k, k, x + 50, step - 60))
    return _scale(
        '<screen name="%s" position="center,center" size="1800,1000" flags="wfNoBorder" backgroundColor="#0a0a0a">'
        '<eLabel position="0,0" size="1800,1000" backgroundColor="#45403c" zPosition="-2" />'
        '<eLabel position="2,2" size="1796,996" backgroundColor="#1a1a1b" zPosition="-1" />'
        '<eLabel position="2,2" size="1796,76" backgroundColor="#2a2624" zPosition="1" />'
        '<eLabel position="2,78" size="1796,2" backgroundColor="#45403c" zPosition="1" />'
        '<widget name="title" position="%d,14" size="1000,50" font="Regular;34" foregroundColor="#f2efec" '
        'backgroundColor="#2a2624" transparent="1" zPosition="3" valign="center" />'
        '<widget name="headright" position="1050,20" size="714,40" font="Regular;22" halign="right" valign="center" '
        'foregroundColor="#b0a8a0" backgroundColor="#2a2624" transparent="1" zPosition="3" />'
        '<eLabel position="2,902" size="1796,2" backgroundColor="#45403c" zPosition="1" />'
        '<eLabel position="2,904" size="1796,94" backgroundColor="#121213" zPosition="1" />'
        '%s%s</screen>' % (name, title_x, keys, content))


def list_widget(name, x, y, w, h):
    return ('<widget name="%s" position="%d,%d" size="%d,%d" backgroundColor="#1a1a1b" '
            'backgroundColorSelected="#9a4a16" foregroundColor="#f2efec" foregroundColorSelected="#ffffff" '
            'scrollbarMode="showOnDemand" zPosition="2" />' % (name, x, y, w, h))


def divider(x, y=80):
    return '<eLabel position="%d,%d" size="2,%d" backgroundColor="#45403c" zPosition="1" />' % (x, y, 902 - y)


TABS = 4


def tab_bar(active):
    """The cards under the title: CH+ / CH- or the keys 1-4 move between them. The content starts at y = 194."""
    out = '<eLabel position="2,192" size="1796,2" backgroundColor="#45403c" zPosition="1" />'
    for i in range(TABS):
        x, on = 24 + i * 441, i == active
        bg = "#9a4a16" if on else "#2a2624"
        out += ('<ePixmap position="%d,94" size="427,82" pixmap="%s/tab_%s.png" alphatest="blend" scale="1" zPosition="2" />'
                '<eLabel position="%d,112" size="44,46" text="%d" font="Regular;26" halign="center" valign="center" '
                'foregroundColor="#ffffff" backgroundColor="#141414" transparent="1" zPosition="3" />' %
                (x, IMG, "on" if on else "off", x + 18, i + 1) +
                label("tab%d" % i, x + 78, 98, 340, 42, 27, "#ffffff" if on else "#f2efec", bg, 'valign="center" ') +
                label("tabsub%d" % i, x + 78, 138, 340, 30, 19, "#e6ddd4" if on else "#b0a8a0", bg, 'valign="center" '))
    return out


class Rows(MenuList):
    """Hand-drawn list (MultiContent): each entry is [key, graphic elements...]."""

    def __init__(self, height, fonts):
        MenuList.__init__(self, [], enableWrapAround=False, content=eListboxPythonMultiContent)
        for i, size in enumerate(fonts):
            self.l.setFont(i, gFont("Regular", S(font_of(size))))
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
    return PixEntry(pos=(S(x), S(y)), size=(S(size), S(size)), png=pix(name), flags=BT_SCALE)


def Flag(x, y, code):
    """Flag of a country, 48x36; nothing if the code is unknown."""
    return [PixEntry(pos=(S(x), S(y)), size=(S(48), S(36)), png=pix("flags/" + code.lower()), flags=BT_SCALE)] if code else []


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


class KeyText(StaticText):
    """The text of a colour key: without a text its dot is not shown either."""

    def __init__(self, text, dot):
        StaticText.__init__(self, text)
        self.dot = dot
        dot.setVisible(bool(text))

    def setText(self, text):
        StaticText.setText(self, text)
        self.dot.setVisible(bool(text))


class BaseScreen(Screen):
    """Title, colour keys, HELP on every screen, errors shown instead of crashing Enigma2."""
    page = "start"  # page of the guide opened by HELP / INFO
    tab = None      # number of the card, for the screens that have the bar

    def setupBase(self, title, keys):
        # Enigma2 looks for a window with this name in the skin of the box before using ours. The name of the class
        # alone is too common: some skins have their own LogScreen, and the window stayed empty.
        self.skinName = "OpenVpnManager" + self.__class__.__name__
        self["title"] = Label(title)
        self["headright"] = Label("")
        for k, txt in zip(("red", "green", "yellow", "blue"), keys):
            self["dot_" + k] = Pixmap()
            self["key_" + k] = KeyText(txt, self["dot_" + k])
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

    def setupTabs(self, texts):
        """texts: [(title, second line)]"""
        for i, (title, sub) in enumerate(texts):
            self["tab%d" % i], self["tabsub%d" % i] = Label(fit(title, 340, 27)), Label(fit(sub, 340, 19))

    def goTab(self, n):
        """Overridden by the main screen. The other cards close and tell it where to go."""
        if n != self.tab:
            self.leave(n)

    def leave(self, tab=0):
        self.close(tab)

    def actions(self, mapping):
        if self.tab is not None:
            for i in range(TABS):
                mapping[str(i + 1)] = lambda n=i: self.goTab(n)
            # CH+ and CH- have different names in openATV and OpenPLi
            for name, step in (("nextBouquet", 1), ("nextService", 1), ("prevBouquet", -1), ("prevService", -1)):
                mapping[name] = lambda s=step: self.goTab((self.tab + s) % TABS)
        mapping.setdefault("info", self.openGuide)
        mapping.setdefault("displayHelp", self.openGuide)
        self["actions"] = ActionMap(
            ["OkCancelActions", "ColorActions", "DirectionActions", "MenuActions", "EPGSelectActions", "HelpActions",
             "NumberActions", "ChannelSelectBaseActions"],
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
