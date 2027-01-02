# -*- coding: utf-8 -*-
#
# OpenVpnManager - OpenVPN and WireGuard on Enigma2, made simple (Python 3).
# Written from scratch by Lululla; idea from VpnManager 1.x by murxer.
#
import os
import re
import shutil
import sys
import textwrap
import time
import unicodedata

from Components.config import config, configfile, ConfigSelection, ConfigSubsection, ConfigText, ConfigYesNo
from Components.Label import Label
from Components.Pixmap import Pixmap
from Plugins.Plugin import PluginDescriptor
from Screens.ChoiceBox import ChoiceBox
from Screens.Console import Console
from Screens.MessageBox import MessageBox
from Screens.Screen import Screen
from Screens.VirtualKeyBoard import VirtualKeyBoard
from enigma import BT_SCALE
from twisted.internet.threads import deferToThread

from . import _, __build__, __version__, backup, block, channels, clock, countries, debug, engine, learn, netinfo, others, reserve, servers, split, wireguard
from .guide import GuideScreen
from . import ui
from .ui import BaseScreen, Flag, PixEntry, Rows, S, T, P, Timer, frame, list_widget, divider, box, label, picture, pix, fit, key_box, \
    tab_bar, IMG, DOT, LEFT, RIGHT, BOTTOM, C_TEXT, C_MUTED, C_LIGHT, C_WHITE, C_YELLOW, C_GREEN, \
    C_ORANGE, C_RED, C_INFO
from . import phone
from .phone import PhoneScreen
from .sites import SitesScreen, summary
from .tests import DetailsScreen, PrivacyScreen, SpeedScreen, amount, duration, speed, speed_running

PLUGIN_NAME = "OpenVpnManager"

config.plugins.openvpnmanager = ConfigSubsection()
cfg = config.plugins.openvpnmanager
cfg.last = ConfigText(default="", fixed_size=False)
cfg.autostart = ConfigYesNo(default=False)
cfg.dns = ConfigSelection(default="vpn", choices=[("vpn", "vpn"), ("custom", "custom"), ("keep", "keep")])
cfg.dns1 = ConfigText(default="9.9.9.9", fixed_size=False)
cfg.dns2 = ConfigText(default="1.1.1.1", fixed_size=False)
cfg.show_ip = ConfigYesNo(default=True)
cfg.ext_menu = ConfigYesNo(default=True)
cfg.sort = ConfigSelection(default="name", choices=[("name", "name"), ("ping", "ping")])
cfg.notices = ConfigYesNo(default=True)
cfg.restart_stream = ConfigYesNo(default=True)
cfg.reserve = ConfigYesNo(default=False)
cfg.standby = ConfigYesNo(default=False)
cfg.updates = ConfigYesNo(default=True)
cfg.skipped = ConfigText(default="", fixed_size=False)  # version refused: not asked again
cfg.block = ConfigYesNo(default=False)
cfg.ipv6 = ConfigYesNo(default=False)
wireguard.IPV6[0] = cfg.ipv6.value
cfg.port = ConfigText(default="", fixed_size=False)  # of the page for the phone; empty: automatic
phone.CHOSEN[0] = cfg.port.value
cfg.big = ConfigYesNo(default=False)
cfg.clock = ConfigYesNo(default=False)
cfg.clock_vpn = ConfigText(default="", fixed_size=False)  # empty: the last one used
cfg.clock_on = ConfigText(default="20:00", fixed_size=False)
cfg.clock_off = ConfigText(default="23:00", fixed_size=False)
cfg.clock_days = ConfigSelection(default="all", choices=[(d, d) for d in clock.DAYS])
ui.BIG[0] = cfg.big.value
cfg.debug = ConfigYesNo(default=False)
cfg.log_folder = ConfigText(default="/tmp", fixed_size=False)
debug.setup(cfg.debug.value, cfg.log_folder.value)
PINGS = {"time": 0, "ms": {}}
LOOKED = []  # when the updates were looked for


def save(element, value):
    element.value = value
    element.save()
    configfile.save()


def memory():
    """For the report: free memory of the box, and what the VPN uses."""
    found = dict(re.findall(r"(\w+):\s+(\d+) kB", engine.read_text("/proc/meminfo", 4000)))
    pid = engine.active().get("pid") or engine.our_pid() or 0
    status = engine.read_text("/proc/%s/status" % pid, 4000)
    used, most = [re.search(r"%s:\s+(\d+)" % k, status) for k in ("VmRSS", "VmHWM")]
    return "total %d MB, free %d MB, VPN %s" % (int(found.get("MemTotal", 0)) // 1024, int(found.get(
        "MemAvailable", found.get("MemFree", 0))) // 1024, "%d MB (at most %d MB)" % (int(used.group(1)) // 1024, int((most or used).group(1)) // 1024) if used else "-")


def box_model():
    """For the report. A single file is not enough: on some boxes it only tells the brand."""
    found = []
    try:
        from Components.SystemInfo import BoxInfo
        found = [BoxInfo.getItem(k) for k in ("model", "machinebuild")]
    except Exception:  # images without it
        pass
    found += [engine.read_text(p, 60).strip() for p in ("/etc/enigma2/boxtype", "/proc/stb/info/vumodel", "/proc/stb/info/boxtype")]
    if not any(found):  # often not true: some drivers say dm8000 for every box
        found = [engine.read_text("/proc/stb/info/model", 60).strip()]
    names = []
    for name in found:
        if name and str(name) not in names:
            names.append(str(name))
    return ", ".join(names) or "?"


def without_parameters(text):
    """With the debug log on, OpenVPN writes two hundred lines of settings before it starts: they hide the useful ones."""
    return re.sub(r"(?m)^\S+ \S+ us=\d+ (?:  .*|Current Parameter Settings:|Connection profiles.*)\n", "", text)


def privacy_text():
    """For the report: the last privacy test, and why something did not answer."""
    last = netinfo.load(engine._run("privacy.json"))
    if not last:
        return "(not done)"
    return "\n".join(["%s - %s" % (last.get("time"), ", ".join("%s %s" % (k, {True: "ok", False: "NO"}.get(v, "?")) for k, v in last["checks"])),
                      "DNS servers in use: %s" % ", ".join("%s on %s" % tuple(w) for w in last["way"]),
                      "seen from outside: %s" % (", ".join(last["servers"]) or "-"), "problems: %s" % ("; ".join(last["problems"]) or "none")])


def dns_servers():
    return (cfg.dns1.value, cfg.dns2.value)


def state_text(state):
    return {"connected": _("Connected"), "connecting": _("Connecting..."), "retrying": _("Trying again..."),
            "failed": _("Not connected: error"), "off": _("Not connected")}[state]


STATE_COLOR = {"connected": C_GREEN, "connecting": C_YELLOW, "retrying": C_ORANGE, "failed": C_RED, "off": C_MUTED}


def problem_text(code, detail=""):
    text = {
        "auth": _("Login rejected by the server: check username and password (BLUE)."),
        "resolve": _("Server name not found: check the internet connection of the box."),
        "only6": _("This server has only an IPv6 address, and your line does not have IPv6: ask your provider for one with IPv4."),
        "server": _("The server does not answer. Try another server or a TCP configuration."),
        "cert": _("Certificate not valid: check date and time of the box, or download the files again."),
        "keypass": _("The password of the private key is wrong."),
        "tun": _("The network driver \"tun\" is missing: install the package kernel-module-tun."),
        "cipher": _("The server uses an encryption that this OpenVPN does not support."),
        "options": _("OpenVPN does not accept an option of this configuration:"),
        "no_openvpn": _("OpenVPN is not installed on this box."),
        "missing": _("Missing files, put them next to the configuration:"),
        "handshake": _("The WireGuard server does not answer: the key may have expired, or the network blocks it."),
        "wgengine": _("WireGuard cannot start on this box:"),
        "busy": _("Another VPN is already on, started by another plugin or by the system:"),
        "outside": _("This box has a VPN server, used to enter it from outside: connect this VPN once by hand to confirm."),
        "split": _("The list of sites cannot work on this box:"),
        "nordtoken": _("NordVPN does not accept this token: create a new one and paste it again."),
        "nordother": _("NordVPN gave an answer that the plugin does not know: download the WireGuard file from your account and import it."),
        "network": _("The box is not connected to the network."),
        "broken": _("The configuration is damaged or incomplete:"),
        "exists": _("This name already exists:"),
    }.get(code)
    if text is None:
        return _("The VPN stopped: see the connection log (BLUE).")
    return "%s %s" % (text, detail) if text.endswith(":") and detail else text


def error_text(e):
    if isinstance(e, engine.VpnError):
        return problem_text(e.code, e.detail)
    debug.error("background", repr(e))
    return _("Unexpected error:\n%s") % e


def label_of(p):
    """OpenVPN - UDP 1194: also tells ping_all how to measure."""
    return p.kind + DOT + p.proto


def ping_items(profiles):
    return [(p.name, p.server, p.proto + (" WireGuard" if p.wireguard else "")) for p in profiles]


def tab_texts():
    """[(title, second line)] of the cards."""
    data = netinfo.load(netinfo.SPEED_FILE)
    last = [speed(data[k]["dl"]) + " Mbps" for k in ("vpn", "line") if (data.get(k) or {}).get("dl")]
    return [(_("My VPNs"), _("Ready: %d") % len(engine.profiles())), (_("Import"), "OpenVPN, WireGuard"),
            (_("Tests"), last[0] if last else _("Speed test")), (_("Settings"), "DNS, " + _("LOG").lower())]


def ping_text(ms, name):
    """(text, colour) of a measured ping; empty when it was never measured."""
    if name not in ms:
        return "", C_MUTED
    v = ms[name]
    if v is None:
        return _("does not answer"), C_MUTED
    return ("< 1 ms" if v < 1 else "%.0f ms" % v), C_GREEN if v < 60 else C_YELLOW if v < 120 else C_ORANGE


class LoginMixin(object):
    """Asks username, password and key password with the virtual keyboard."""

    def askLogin(self, names, done):
        """The same login is saved for all the profiles in names."""
        def user_typed(user):
            if user:
                self.openCB(lambda pw: pw and store(user, pw), VirtualKeyBoard,
                            title=_("Password of the VPN"), text="")

        def store(user, password):
            def save_all(which):
                for n in which:
                    engine.Profile(n).set_login(user.strip(), password)

            save_all(names)
            more = servers.without_login(names[0])
            if not more:
                return done()
            self.openCB(lambda yes=None: (yes and save_all(more), done()), MessageBox,
                        _("%d other VPNs of the same provider have no username and password. Use these for them too?") % len(more),
                        MessageBox.TYPE_YESNO)
        self.openCB(user_typed, VirtualKeyBoard, title=_("Username of the VPN (not always the one of the website)"),
                    text=engine.Profile(names[0]).username())

    def askKeypass(self, name, done):
        def typed(password):
            if password:
                engine.Profile(name).set_keypass(password)
                done()
        self.openCB(typed, VirtualKeyBoard, title=_("Password of the private key"), text="")


class Nobody(object):
    """In place of a VPN, for the list of the channels without VPN."""
    name = channels.OUT


# ================================================================ main screen
class VpnHome(LoginMixin, BaseScreen):
    page = "home"
    ROWS = 8
    tab = 0

    def __init__(self, session):
        content = (
            '<ePixmap position="24,12" size="56,56" pixmap="%s/shield_connected.png" alphatest="blend" scale="1" zPosition="2" />'
            '<widget source="global.CurrentTime" render="Label" position="1500,20" size="264,40" font="Regular;26" '
            'halign="right" valign="center" foregroundColor="#b0a8a0" backgroundColor="#2a2624" transparent="1" '
            'zPosition="3"><convert type="ClockToText">Default</convert></widget>' % IMG +
            label("subtitle", 440, 22, 1040, 40, 22, "#b0a8a0", "#2a2624", 'valign="center" ') + tab_bar(0) +
            list_widget("list", 2, 196, 1040, 700) + divider(1042, 194) +
            box(1080, 208, 680, 396) + picture("icon", 1104, 222, 56) +
            '<widget name="flag" position="1688,224" size="48,36" alphatest="blend" scale="1" zPosition="4" />' +
            label("state", 1180, 214, 560, 42, 30, "#f2efec", "#121213", 'valign="center" ') +
            label("active", 1180, 254, 560, 30, 21, "#b0a8a0", "#121213", 'valign="center" '))
        for i in range(self.ROWS):
            y = 294 + i * 37
            content += (label("k%d" % i, 1104, y, 310, 36, 22, "#b0a8a0", "#121213", 'valign="center" ') +
                        label("v%d" % i, 1354, y, 382, 36, 22, "#f2efec", "#121213", 'halign="right" valign="center" '))
        content += (box(1080, 616, 680, 142) + label("selhead", 1104, 624, 640, 26, 18, "#b0a8a0", "#121213") +
                    label("selname", 1104, 650, 632, 40, 28, "#f2efec", "#121213", 'valign="center" ') +
                    label("selinfo", 1104, 692, 632, 60, 21, "#ddd6cf", "#121213") +
                    box(1080, 770, 680, 120, "#1b1608", "#7a6315") +
                    label("hint", 1104, 774, 632, 112, 23, "#ffe08a", "#1b1608", 'valign="center" '))
        self.skin = frame("OpenVpnManagerHome", content + key_box(1376, 88, "CH +/-", "chlabel", 80) +
                          key_box(1564, 82, "HELP", "helplabel", 136), title_x=96, step=334)
        Screen.__init__(self, session)
        self.setupBase(PLUGIN_NAME, (_("Exit"), "", "Ping", _("Edit")))
        self["subtitle"] = Label("v" + (__version__ + " " + __build__).strip())
        self.setupTabs(tab_texts())
        self["list"] = Rows(100, (32, 22))
        self["chlabel"], self["helplabel"] = Label("Tab"), Label(fit(_("Guide"), 136, 21))
        self["icon"], self["flag"] = Pixmap(), Pixmap()
        for n in ("state", "active", "selhead", "selname", "selinfo", "hint"):
            self[n] = Label("")
        for i in range(self.ROWS):
            self["k%d" % i], self["v%d" % i] = Label(""), Label("")
        self["selhead"].setText(_("SELECTED VPN"))
        self.monitor = engine.Monitor()
        self.status = {"state": "off", "name": None}
        self.profiles, self.drawn, self.ip, self.ip_asked, self.pinging = [], None, None, None, False
        self.timer = Timer(self.guard(self.poll))
        self.actions({"ok": self.toggle, "green": self.toggle, "cancel": self.close, "red": self.close,
                      "yellow": self.openPing, "blue": self.openMenu, "menu": self.openMenu,
                      "info": lambda: self.session.open(AboutScreen), "0": self.fastest,
                      "up": self["list"].up, "down": self["list"].down,
                      "left": self["list"].pageUp, "right": self["list"].pageDown})
        self["list"].onSelectionChanged.append(self.showSelected)
        self.atStart(self.start)
        self.onClose.append(self.timer.stop)

    # ------------------------------------------------------------ cards
    def goTab(self, n):
        """The other cards open over this one, so TV never shows through while moving."""
        if n:
            self.openCB(self.tabClosed, (ImportScreen, TestsScreen, SettingsScreen)[n - 1], self)

    def tabClosed(self, n=0, name=None):
        if n:
            return self.goTab(n)
        p = self.current()
        self.reload(name or (p.name if p else None))
        for i, (_title, sub) in enumerate(tab_texts()):
            self["tabsub%d" % i].setText(fit(sub, 340, 19))

    # ------------------------------------------------------------ data
    def start(self):
        self.lookUpdate()
        self.reload(cfg.last.value)
        if self.profiles and time.time() - PINGS["time"] > 300:
            self.measurePing()

    def lookUpdate(self):
        """In a thread, once a day: an old box without certificates or without network is not an error here."""
        now = time.monotonic()
        if not cfg.updates.value or LOOKED and now - LOOKED[0] < 86400:
            return
        LOOKED[:] = [now]
        from . import updater

        def found(info):
            if self.state.gone or not info["newer"] or cfg.skipped.value == info["version"]:
                return
            if self.session.current_dialog is not self:  # another window is open: next time
                LOOKED[:] = []
                return
            self.openCB(lambda yes=None: self.updateChosen(info["version"], yes), MessageBox,
                        _("Version %s is available. Open the updates?") % info["version"], MessageBox.TYPE_YESNO)
        deferToThread(updater.check).addCallbacks(self.guard(found), lambda f: debug.log("updates: %s" % f.value))

    def updateChosen(self, version, yes):
        if yes:
            self.session.open(AboutScreen, True)
        elif yes is False:
            save(cfg.skipped, version)

    def reload(self, name=None):
        self.profiles = engine.profiles()
        if cfg.sort.value == "ping":
            self.profiles.sort(key=lambda p: 99999 if PINGS["ms"].get(p.name) is None else PINGS["ms"][p.name])
        self.profiles.sort(key=lambda p: not p.favourite)  # favourites on top, each part in its own order
        self.drawn = None
        self.poll()
        names = [p.name for p in self.profiles]
        if name in names:
            self["list"].moveToIndex(names.index(name))
        self.showSelected()

    def current(self):
        key = self["list"].key()
        for p in self.profiles:
            if p.name == key:
                return p
        return None

    def poll(self):
        if self.state.gone:
            return
        old = self.status["state"]
        self.status = self.monitor.poll()
        state = self.status["state"]
        if (state, self.status["name"]) != self.drawn:
            self.drawn = (state, self.status["name"])
            self.drawList()
            self["icon"].instance.setPixmap(pix("shield_" + state))
            if state in ("connected", "off", "failed") and (state != old or self.ip_asked is None):
                self.askIp()
        self.drawStatus()
        self.showSelected()
        self.timer.start(1000 if state in ("connecting", "retrying") else 3000, True)

    def askIp(self):
        self.ip = None
        if not cfg.show_ip.value:
            return
        ticket, state = time.time(), self.state
        self.ip_asked = ticket

        def got(info):
            if not state.gone and ticket == self.ip_asked:
                self.ip = info
                self.drawStatus()
                p = next((x for x in self.profiles if x.name == self.status["name"]), None)
                if p and info.get("vpn") == p.name and engine.carries_all() and countries.remember(p, info.get("country")):
                    now = self.current()
                    self.reload(now.name if now else None)
        deferToThread(netinfo.public_ip).addCallbacks(got, lambda f: None)

    def measurePing(self):
        items, state = ping_items(engine.profiles()), self.state
        vpn = engine.active().get("started")

        def got(ms):
            if ms and vpn != engine.active().get("started"):  # the VPN has changed in the meantime: these values are wrong
                self.pinging = False
                if not state.gone:
                    self.measurePing()
                return
            PINGS.update(time=time.time(), ms=ms)
            debug.log("ping: %s" % ms)
            if not state.gone:
                self.pinging = False
                p = self.current()
                self.reload(p.name if p else None)
        if items and not self.pinging:
            self.pinging = True
            self.drawn = None
            deferToThread(netinfo.ping_all, items).addCallbacks(got, lambda f: got({}))
            self.showSelected()

    # ------------------------------------------------------------ drawing
    def drawList(self):
        rows, codes = [], {p.name: countries.of_profile(p) for p in self.profiles}
        x = 184 if any(codes.values()) else 118  # room for the flags
        for p in self.profiles:
            state = self.status["state"] if p.name == self.status["name"] else "off"
            info = label_of(p) + DOT + p.server
            text, color = ("", C_MUTED) if state == "off" else (state_text(state), STATE_COLOR[state])
            ping, ping_color = ping_text(PINGS["ms"], p.name)
            rows.append([p.name, P(36, 22, 56, "shield_" + state),
                         T(x, 12, 738 - x, 46, fit(p.name, 738 - x, 32)),
                         T(x, 58, 738 - x, 34, fit(info, 738 - x, 22), 1, C_MUTED, C_LIGHT),
                         T(740, 12, 270, 46, fit(text, 270, 22), 1, color, C_WHITE, RIGHT),
                         T(740, 58, 270, 34, fit(ping, 270, 22), 1, ping_color, C_WHITE, RIGHT)] +
                        Flag(114, 32, codes[p.name]) + ([P(8, 8, 30, "star")] if p.favourite else []))
        if not rows:
            rows = [["#import", P(36, 22, 56, "import"), T(118, 12, 880, 46, _("Import your first VPN")),
                     T(118, 58, 880, 34, fit(_("From the phone, the PC, /tmp or USB: press OK"), 880, 22), 1,
                       C_MUTED, C_LIGHT)]]
        self["list"].fill(rows)

    def drawStatus(self):
        s = self.status
        state = s["state"]
        self["state"].setText(state_text(state))
        self["active"].setText(fit(s["name"] or _("The traffic goes through your normal line"), 560, 22))
        ip = self.ip or {}
        code = countries.valid(ip.get("country"))
        if code:
            self["flag"].instance.setPixmap(pix("flags/" + code.lower()))
            self["flag"].show()
        else:
            self["flag"].hide()
        waiting = "..." if cfg.show_ip.value and self.ip is None and state in ("connected", "off", "failed") else "-"
        rows = [(_("Public address"), ip.get("ip") or waiting), (_("Place"), ip.get("place") or waiting),
                (_("Provider"), ip.get("org") or waiting), (_("Local address"), netinfo.lan().get("ip") or "-"),
                (_("DNS"), ", ".join(engine.nameservers()[:2]) or "-")]
        if state == "connected":
            rows += [(_("VPN address"), s["address"] or "-"), (_("Connected for"), duration(time.time() - s["since"])),
                     (_("Received / sent"), "%s / %s" % (amount(s["rx"]), amount(s["tx"])))]
        for i in range(self.ROWS):
            k, v = rows[i] if i < len(rows) else ("", "")
            self["k%d" % i].setText(k)
            self["v%d" % i].setText(fit(v, 382, 22))

    def showSelected(self):
        p = self.current()
        s = self.status
        if not p:
            self["selname"].setText("-")
            self["selinfo"].setText("")
            self["key_green"].setText(_("Import"))
            self["hint"].setText(_("Press HELP at any time: the guide explains everything step by step."))
            return
        login = _("not needed") if not p.uses_login else _("missing") if p.needs_login() else p.username()
        self["selname"].setText(fit(p.name, 632, 30))
        self["selinfo"].setText("%s\n%s" % (fit(label_of(p) + DOT + p.server, 632, 21),
                                            fit(summary(p) or "%s: %s" % (_("Login"), login), 632, 21)))
        active = p.name == s["name"] and s["state"] != "failed"
        self["key_green"].setText(_("Disconnect") if active else _("Connect"))
        if self.busy:
            hint = _("Please wait...")
        elif self.pinging:
            hint = _("Measuring the ping of the servers...")
        elif WATCH and WATCH[0].pausing and s["state"] == "off":
            name, end = WATCH[0].pausing
            left = max(1, int((end - time.monotonic()) / 60 + 0.99))
            hint = _("Pause: %s comes back in %d minutes. OK on it: at once.") % (fit(name, 300, 23), left)
        elif block.on() and s["state"] in ("failed", "retrying", "off"):
            hint = _("The internet is stopped until the VPN comes back. To open it again: BLUE, first row.")
        elif WATCH and WATCH[0].lost and s["state"] in ("failed", "off"):
            hint = _("The VPN has dropped: it connects again by itself in a few seconds.")
        elif s["name"] and s["state"] in ("failed", "retrying"):
            hint = problem_text(s.get("problem"), s.get("detail"))
        elif active and s["state"] == "connected" and split.mode_of(p) == "only":
            hint = _("Only the sites of its list use this VPN. The address above is that of your normal line.")
        elif active and s["state"] == "connected":
            hint = _("OK: disconnect. You can close this window, the VPN stays on.")
        elif active:
            hint = _("Connecting: it usually takes less than 20 seconds.")
        elif p.needs_login():
            hint = _("OK: connect. Username and password will be asked.")
        else:
            hint = _("OK: connect. BLUE: other servers, sites, login, rename, delete. CH+ / CH-: the other cards.")
        self["hint"].setText(hint)

    # ------------------------------------------------------------ connect / disconnect
    def toggle(self):
        p = self.current()
        if self.busy:
            return
        if speed_running():
            return self.message(_("Please wait..."), timeout=4)
        if not p:
            self.goTab(1)
        elif p.name == self.status["name"] and self.status["state"] != "failed":
            self.run(engine.disconnect, self.finished, self.failed)
            self.showSelected()
        else:
            self.connect(p.name)

    def connect(self, name, others_ok=False):
        p = engine.Profile(name)
        if not p.wireguard and not engine.binary():
            self.openCB(lambda yes: yes and self.install(name), MessageBox, _("OpenVPN is not installed on this box.") + "\n" +
                        _("Install it now from the image feed?"), MessageBox.TYPE_YESNO)
        elif p.needs_login():
            self.askLogin([name], lambda: self.connect(name))
        elif p.needs_keypass():
            self.askKeypass(name, lambda: self.connect(name))
        elif not others_ok and others.needs_answer(p):
            self.openCB(lambda yes=None: yes and (others.accept(), self.connect(name, others_ok)), MessageBox,
                        _("This box has a VPN server, used to enter it from outside. With all the traffic in this VPN, who is outside may "
                          "not get in any more.\nConnect anyway?"), MessageBox.TYPE_YESNO, default=False)
        elif not others_ok and split.mode_of(p) != "only" and self.askOthers(name):
            pass  # the answer goes on from there
        else:
            save(cfg.last, name)
            self.run(engine.connect, self.finished, self.failed, name, cfg.dns.value, dns_servers())
            self.showSelected()

    def askOthers(self, name):
        """Another VPN takes all the traffic: both on, or only one? True when the question is on screen."""
        found = others.conflict()
        sharing = bool(found) and others.can_share() and not others.same_key(engine.Profile(name), found[1])
        if not found or os.path.exists(others.SHARED) and sharing:
            return False
        rows = []
        if sharing:
            rows.append((_("Use it only to enter this box from outside: both stay on"), "share"))
        if found[0]:
            rows.append((_("Stop it and remove it from the startup"), "stop"))
        if not rows:
            return False  # the engine tells why

        def chosen(choice=None):
            if choice and choice[1] == "share":
                others.share()
                self.connect(name, True)
            elif choice and choice[1] == "stop":
                self.stopOthers(name, found[1])
        self.openCB(chosen, ChoiceBox, title=_("Another VPN takes all the traffic of this box: %s") % found[1],
                    list=rows + [(_("Do nothing"), None)])
        return True

    def stopOthers(self, name, dev):
        def done(renamed):
            if renamed:
                self.message(_("%s is off. To use it again give its file the old name: now it is %s") % (dev, renamed), timeout=15)
            self.connect(name, True)
        if others.is_wireguard(dev):
            self.run(others.stop_wireguard, done, self.failed, dev)
        else:
            self.run(engine.stop_others, done, self.failed)
        self.showSelected()

    def finished(self, result):
        self.drawn = None
        self.poll()
        if WATCH:
            WATCH[0].check()

    def failed(self, e):
        self.finished(None)
        self.message(error_text(e), MessageBox.TYPE_ERROR)

    def install(self, name):
        def back(*args):
            if engine.binary():
                self.connect(name)
        # on some boxes the tun driver is inside the kernel and its package does not exist: not an error
        self.openCB(back, Console, title=_("Installing OpenVPN"), closeOnSuccess=False, cmdlist=[
            "opkg update; true", "opkg install openvpn; true", "opkg install kernel-module-tun; true"])

    # ------------------------------------------------------------ what can be done with the highlighted VPN
    def openMenu(self):
        p = self.current()
        if not p:
            return
        rows = [(_("Choose another server"), "server")] if servers.provider_of(p) else []
        if block.on() and self.status["state"] in ("failed", "retrying", "off"):
            rows.insert(0, (_("Disconnect and open the internet again"), "open"))
        if WATCH and WATCH[0].pausing:
            rows.insert(0, (_("End the pause and leave the VPN off"), "endpause"))
        elif WATCH and p.name == self.status["name"] and self.status["state"] == "connected":
            rows.insert(0, (_("Pause the VPN"), "pause"))
        if len(self.quick()) > 1:
            rows.append((_("Connect the fastest VPN"), "fastest"))
        rows += [(_("Remove from the favourites") if p.favourite else _("Add to the favourites"), "favourite"),
                 (_("Sites that use this VPN"), "sites"), (_("Channels that turn on this VPN"), "channels"),
                 (_("Channels without VPN"), "without")]
        if p.uses_login:
            rows.append((_("Username and password"), "login"))
        rows += [(_("Rename"), "rename"), (_("Delete"), "delete"), (_("Logs and report"), "log")]
        self.openCB(self.menuChosen, ChoiceBox, title=p.name, list=rows)

    def menuChosen(self, choice=None):
        p = self.current()
        if not choice or not p:
            return
        key = choice[1]
        if key == "log":
            self.session.open(LogScreen)
        elif key == "server":
            self.openCB(lambda name=None: self.reload(name or p.name), ServersScreen, p, self.status["state"] == "connected")
        elif key == "open":
            self.run(engine.disconnect, self.finished, self.failed)
        elif key == "pause":
            self.openCB(self.pause, ChoiceBox, title=_("Pause the VPN"), list=[(_("%d minutes") % n, n) for n in (15, 30, 60, 120)])
        elif key == "endpause":
            WATCH[0].pausing = None
            self.showSelected()
        elif key == "fastest":
            self.fastest()
        elif key == "favourite":
            p.set_favourite(not p.favourite)
            self.reload(p.name)
        elif key == "without":
            self.openCB(self.reloadSame, channels.ChannelsScreen, Nobody, WATCH[0] if WATCH else None)
        elif key == "sites":
            self.openCB(lambda changed=False: self.sitesDone(p.name, changed), SitesScreen, p,
                        p.name == self.status["name"] and self.status["state"] == "connected")
        elif key == "channels":
            self.openCB(self.reloadSame, channels.ChannelsScreen, p, WATCH[0] if WATCH else None)
        elif key == "login":
            self.askLogin([p.name], self.reloadSame)
        elif p.name == self.status["name"] and self.status["state"] != "failed":
            self.message(_("Disconnect this VPN first."), timeout=5)
        elif key == "rename":
            self.openCB(self.renamed, VirtualKeyBoard, title=_("New name"), text=p.name)
        elif key == "delete":
            self.openCB(self.deleted, MessageBox, _("Delete %s with its certificates and login?") % p.name,
                        MessageBox.TYPE_YESNO, default=False)

    def pause(self, choice=None):
        if choice and WATCH and not self.busy and not WATCH[0].working:
            WATCH[0].pause(choice[1]).addCallback(self.guard(lambda _r: self.state.gone or self.finished(None)))

    def quick(self):
        """The VPNs among which to look for the fastest: the favourites, or all if there are not at least two."""
        ready = [p for p in self.profiles if not p.needs_login() and not p.needs_keypass() and (p.wireguard or engine.binary())]
        best = [p.name for p in ready if p.favourite]
        return best if len(best) > 1 else [p.name for p in ready]

    def fastest(self):
        names = self.quick()
        if self.busy or not names:
            return
        if speed_running() or WATCH and WATCH[0].working:
            return self.message(_("Please wait..."), timeout=4)

        def done(result):
            name, ms = result
            PINGS["ms"].update(ms)
            save(cfg.last, name)
            self.reload(name)
            self.finished(None)
        self.run(reserve.fastest, done, self.failed, names, cfg.dns.value, dns_servers())
        self.showSelected()

    def sitesDone(self, name, changed):
        self.reload(name)
        if changed and name == self.status["name"] and self.status["state"] != "failed" and not self.busy:
            self.connect(name)  # the new list needs a new connection

    def reloadSame(self):
        p = self.current()
        self.reload(p.name if p else None)

    def renamed(self, name):
        p = self.current()
        if p and p.name == self.status["name"]:
            engine.disconnect()  # it had failed: nothing is running, only its state is left
        if not name or not p:
            return
        try:
            new = p.rename(name)
        except engine.VpnError as e:
            return self.message(error_text(e), MessageBox.TYPE_ERROR)
        channels.vpn_renamed(p.name, new)
        if cfg.last.value == p.name:
            save(cfg.last, new)
        if cfg.clock_vpn.value == p.name:
            save(cfg.clock_vpn, new)
        self.reload(new)

    def deleted(self, yes):
        p = self.current()
        if p and p.name == self.status["name"]:
            engine.disconnect()  # it had failed: nothing is running, only its state is left
        if yes and p:
            p.delete()
            channels.vpn_renamed(p.name)
            self.reload()

    # ------------------------------------------------------------ tests, also opened by their card
    def openSpeed(self, after=None):
        if speed_running():
            return self.message(_("Please wait..."), timeout=4)

        def back(*args):
            self.finished(None)
            self.askIp()
            if after:
                after()
        name = self.status["name"]
        if not name:
            p = self.current()
            ready = p and (p.wireguard or engine.binary()) and not (p.needs_login() or p.needs_keypass())
            name = p.name if ready else None
        self.openCB(back, SpeedScreen, name, (cfg.dns.value, dns_servers()))

    def openPing(self, after=None):
        def back(name=None):
            p = self.current()
            self.reload(name or (p.name if p else None))
            if after:
                after()
        if self.profiles:
            self.openCB(back, PingScreen, ping_items(self.profiles), self.status["state"] == "connected")

    def openDetails(self):
        self.session.open(DetailsScreen, state_text)

    def openPrivacy(self):
        self.session.open(PrivacyScreen)


# ================================================================ servers of the provider
class ServersScreen(BaseScreen):
    """First the countries, then their servers with the ping. Closes with the name of the new VPN."""
    page = "servers"
    MEASURED = 40

    def __init__(self, session, profile, on):
        self.skin = frame("OpenVpnManagerServers", (
            list_widget("list", 2, 94, 1796, 660) + box(36, 770, 1728, 116, "#1b1608", "#7a6315") +
            label("hint", 60, 778, 1680, 100, 25, "#ffe08a", "#1b1608", 'valign="center" ')))
        Screen.__init__(self, session)
        self.profile, self.on = profile, on
        self.provider = servers.provider_of(profile)
        self.setupBase("%s: %s" % (servers.PROVIDERS[self.provider][0], _("servers")), (_("Back"), "", "", ""))
        self["list"], self["hint"] = Rows(66, (28, 21)), Label("")
        self.every, self.shown_rows, self.free, self.country, self.ms = [], [], False, None, {}
        self.actions({"ok": self.enter, "green": self.measure, "blue": self.switchFree, "cancel": self.back, "red": self.back,
                      "up": self["list"].up, "down": self["list"].down,
                      "left": self["list"].pageUp, "right": self["list"].pageDown})
        self.atStart(self.begin)

    def begin(self):
        self["hint"].setText(_("Please wait..."))
        self.run(servers.load, self.loaded, lambda e: self["hint"].setText(error_text(e)), self.provider,
                 "wireguard" if self.profile.wireguard else "openvpn")

    def loaded(self, rows):
        self.every = servers.usable(rows, self.profile)
        self.free = any(r["free"] for r in self.every) and servers.is_free(self.every, self.profile)
        self.draw()

    def rows(self):
        return [r for r in self.every if r["free"] or not self.free]

    @staticmethod
    def names(found):
        """The countries in the order of their names in the language of the box."""
        def key(c):
            text = unicodedata.normalize("NFD", countries.name_of(countries.code_of(c), c))
            return "".join(x for x in text if not unicodedata.combining(x)).lower()
        return sorted(found, key=key)

    def draw(self, index=0):
        out, rows = [], self.rows()
        if self.country is None:
            count = {}
            for r in rows:
                count[r["country"]] = count.get(r["country"], 0) + 1
            for c in self.names(count):
                code = countries.code_of(c)
                out.append([c, T(108, 0, 900, 66, fit(countries.name_of(code, c), 900, 28)),
                            T(1360, 0, 400, 66, _("servers: %d") % count[c], 1, C_MUTED, C_LIGHT, RIGHT)] +
                           Flag(36, 15, code))
            hint = _("Choose a country. The new VPN uses the login or the key of %s.") % self.profile.name
        else:
            self.shown_rows = sorted((r for r in rows if r["country"] == self.country),
                                     key=lambda r: (99999 if self.ms.get(r["name"]) is None else self.ms[r["name"]], r["name"]))
            for i, r in enumerate(self.shown_rows):
                text, color = ping_text(self.ms, r["name"])
                out.append([i, T(108, 0, 640, 66, fit(r["name"], 640, 28)),
                            T(760, 0, 620, 66, fit(r["city"] or countries.name_of(countries.code_of(r["country"]), r["country"]), 620, 21), 1, C_MUTED, C_LIGHT),
                            T(1400, 0, 360, 66, fit(text, 360, 28), 0, color, C_WHITE, RIGHT)] +
                           Flag(36, 15, countries.code_of(r["country"])))
            hint = _("OK: creates the VPN with this server. The fastest is on top.") + ("\n" + _(
                "With the VPN on, the other servers are measured through the tunnel: disconnect for the real values.")
                if self.on else "")
        self["headright"].setText(countries.name_of(countries.code_of(self.country), self.country) if self.country else "")
        self["key_green"].setText("Ping" if self.country else "")
        self["key_blue"].setText("" if not any(r["free"] for r in self.every) else
                                 _("All the servers") if self.free else _("Only the free ones"))
        self["list"].fill(out, index)
        self["hint"].setText(hint if out else _("No server found."))

    def switchFree(self):
        if any(r["free"] for r in self.every) and not self.busy:
            self.free, self.country = not self.free, None
            self.draw()

    def measure(self):
        if self.busy or self.country is None:
            return
        self["hint"].setText(_("Measuring the ping of the servers..."))
        kind = " WireGuard" if self.profile.wireguard else ""
        country = self.country

        def got(ms):
            self.ms.update(ms)
            if self.country == country:
                self.draw()
        self.run(netinfo.ping_all, got, lambda e: self["hint"].setText(error_text(e)),
                 [(r["name"], r["ip"], self.profile.proto + kind) for r in self.shown_rows[:self.MEASURED]])

    def enter(self):
        key = self["list"].key()
        if key is None or not self.every:
            return
        if self.country is None:
            self.country = key
            self.draw()
            return self.measure()
        self.create(self.shown_rows[key])

    def create(self, row):
        try:
            name = servers.create(self.profile, self.provider, row)
        except (engine.VpnError, OSError) as e:
            return self.message(error_text(e), MessageBox.TYPE_ERROR)
        self.close(name)

    def back(self):
        if self.country is None:
            return self.close()
        old, self.country = self.country, None
        self.draw(self.names(set(r["country"] for r in self.rows())).index(old))


# ================================================================ tests card
class TestsScreen(BaseScreen):
    page = "tests"
    tab = 2

    def __init__(self, session, home):
        self.skin = frame("OpenVpnManagerTests", (
            tab_bar(2) + list_widget("list", 2, 196, 1040, 700) + divider(1042, 194) +
            label("helphead", 1080, 216, 680, 40, 28, "#ffcc00", extra='valign="center" ') +
            label("help", 1080, 268, 680, 480, 26, "#e6ddd4") + box(1080, 770, 680, 120) +
            label("hint", 1104, 774, 632, 112, 23, "#ddd6cf", "#121213", 'valign="center" ')))
        Screen.__init__(self, session)
        self.setupBase(PLUGIN_NAME, (_("Back"), _("Open"), "", ""))
        self.setupTabs(tab_texts())
        self.home = home
        self["list"] = Rows(116, (32, 22))
        self["helphead"], self["help"], self["hint"] = Label(""), Label(""), Label("")
        self.actions({"ok": self.enter, "green": self.enter, "cancel": self.leave, "red": self.leave,
                      "up": self["list"].up, "down": self["list"].down,
                      "left": self["list"].pageUp, "right": self["list"].pageDown})
        self["list"].onSelectionChanged.append(self.showExplanation)
        self.atStart(self.draw)

    def rows(self):
        data = netinfo.load(netinfo.SPEED_FILE)
        speeds = DOT.join("%s: %s Mbps" % (title, speed(data[k]["dl"])) for k, title in
                          (("line", _("Without VPN")), ("vpn", _("With VPN"))) if (data.get(k) or {}).get("dl"))
        return [("speed", _("Speed test"), speeds or "Download, upload, ping",
                 _("Speed test: GREEN measures download, upload and ping. BLUE compares the line without VPN and with the "
                   "VPN, then puts everything back as it was.")),
                ("details", _("Connection details"), _("Public address") + ", " + _("TUNNEL").lower() + ", DNS",
                 _("Connection details: public and local address, tunnel, encryption, certificates, DNS and traffic, updated "
                   "every 2 seconds.")),
                ("privacy", _("Privacy test"), "IP, DNS, IPv6",
                 _("Privacy test: checks the address seen by the sites, the path of the traffic, the DNS servers and IPv6. The "
                   "first time do it once without VPN: this is how the plugin learns to recognize your provider.")),
                ("ping", _("Ping of the servers"), _("Ready: %d") % len(engine.profiles()),
                 _("Ping: when possible it is measured with a real OpenVPN packet. No number means that the server does not "
                   "answer to tests, but it may work.")),
                ("log", _("Logs and report"), "OpenVPN, WireGuard",
                 _("Shows the logs. BLUE prepares a report without addresses and names, to publish on the forum."))]

    def draw(self):
        self["tabsub2"].setText(fit(tab_texts()[2][1], 340, 19))
        state = self.home.status
        self["hint"].setText(fit("%s%s" % (state_text(state["state"]), DOT + state["name"] if state["name"] else ""),
                                 632, 23))
        self["list"].fill([[k, P(36, 30, 56, "test_" + k), T(118, 16, 900, 48, fit(title, 900, 32)),
                            T(118, 64, 900, 36, fit(info, 900, 22), 1, C_MUTED, C_LIGHT)]
                           for k, title, info, _help in self.rows()])
        self.showExplanation()

    def showExplanation(self):
        for key, title, _info, text in self.rows():
            if key == self["list"].key():
                self["helphead"].setText(fit(title, 680, 28))
                self["help"].setText(text)

    def enter(self):
        key = self["list"].key()
        if key == "speed":
            self.home.openSpeed(self.draw)
        elif key == "ping":
            self.home.openPing(self.draw)
        elif key == "log":
            self.session.open(LogScreen)
        elif key:
            (self.home.openDetails if key == "details" else self.home.openPrivacy)()


# ================================================================ ping
class PingScreen(BaseScreen):
    page = "tests"

    def __init__(self, session, items, on):
        """items: [(name, server, protocol)]; closes with the name chosen by OK."""
        self.skin = frame("OpenVpnManagerPing", (
            list_widget("list", 2, 94, 1796, 660) + box(36, 770, 1728, 116, "#1b1608", "#7a6315") +
            label("hint", 60, 778, 1680, 100, 25, "#ffe08a", "#1b1608", 'valign="center" ')))
        Screen.__init__(self, session)
        self.setupBase(_("Ping of the servers"), (_("Back"), _("Repeat"), "", ""))
        self["list"], self["hint"] = Rows(66, (28, 21)), Label("")
        self.servers, self.on = items, on
        self.actions({"ok": lambda: self.close(self["list"].key()), "green": self.measure, "cancel": self.close,
                      "red": self.close, "up": self["list"].up, "down": self["list"].down,
                      "left": self["list"].pageUp, "right": self["list"].pageDown})
        self.atStart(self.measure)

    def measure(self):
        if self.busy:
            return
        self["hint"].setText(_("Measuring the ping of the servers..."))
        self.draw({})
        self.run(netinfo.ping_all, self.got, lambda e: self["hint"].setText(error_text(e)), self.servers)

    def got(self, ms):
        PINGS.update(time=time.time(), ms=ms)
        debug.log("ping: %s" % ms)
        self.draw(ms)
        self["hint"].setText(_("The fastest server is on top. OK: go to that VPN.") + ("\n" + _(
            "With the VPN on, the other servers are measured through the tunnel: disconnect for the real values.")
            if self.on and len(self.servers) > 1 else ""))

    def draw(self, ms):
        items = sorted(self.servers, key=lambda i: 99999 if ms.get(i[0]) is None else ms[i[0]])
        rows = []
        for name, server, proto in items:
            text, color = ping_text(ms, name) if ms else ("...", C_MUTED)
            row = [name, T(36, 0, 620, 66, fit(name, 620, 28)),
                   T(670, 0, 520, 66, fit(proto + DOT + server, 520, 21), 1, C_MUTED, C_LIGHT),
                   T(1540, 0, 220, 66, fit(text, 220, 28), 0, color, C_WHITE, RIGHT)]
            if ms.get(name) is not None:
                step = max(1, min(10, int(ms[name] / 20) + 1))  # a full bar is 200 ms
                row.append(PixEntry(pos=(S(1210), S(26)), size=(S(300), S(14)), png=pix("bar_%02d" % step), flags=BT_SCALE))
            rows.append(row)
        self["list"].fill(rows, 0)


# ================================================================ import
class ImportScreen(LoginMixin, BaseScreen):
    page = "import"
    tab = 1

    def __init__(self, session, home=None):
        self.skin = frame("OpenVpnManagerImport", (
            tab_bar(1) + list_widget("list", 2, 196, 1140, 672) + divider(1142, 194) +
            label("helphead", 1180, 210, 584, 34, 22, "#ffcc00") +
            label("help", 1180, 250, 584, 500, 25, "#e6ddd4") +
            box(1180, 770, 584, 120, "#1b1608", "#7a6315") +
            label("hint", 1204, 774, 536, 112, 23, "#ffe08a", "#1b1608", 'valign="center" ')))
        Screen.__init__(self, session)
        self.setupBase(PLUGIN_NAME, (_("Back"), _("Import"), _("Mark all"), _("Choose folder")))
        self.setupTabs(tab_texts())
        self["list"] = Rows(84, (28, 20))
        self["helphead"] = Label(_("HOW TO DO IT"))
        self["help"] = Label("")
        self.steps = "\n\n".join([
            _("1. Copy the files of the provider to /tmp or USB: .ovpn with its certificates, WireGuard .conf, or the zip."),
            _("2. OK marks the ones you want."), _("3. GREEN imports them."),
            _("To import the login too, add a text file named login.txt: username on the first line, password on the second."),
            _("Then you can delete the originals: the copy stays inside the box.")])
        self["help"].setText(self.steps)
        self["hint"] = Label("")
        self.found, self.marked, self.first = [], set(), None
        self.actions({"ok": self.mark, "green": self.doImport, "yellow": self.markAll, "blue": self.browse,
                      "cancel": self.leave, "red": self.leave,
                      "up": self["list"].up, "down": self["list"].down,
                      "left": self["list"].pageUp, "right": self["list"].pageDown})
        self.atStart(self.search)

    def leave(self, tab=0):
        self.close(tab, self.first)

    def search(self, path=None):
        self["hint"].setText(_("Searching..."))
        if path is None:
            self.run(engine.scan, self.results, self.failed)
        elif os.path.isfile(path):
            self.run(engine.inspect, self.results, self.failed, path)
        else:
            self.run(engine.scan, self.results, self.failed, (path,))

    def failed(self, e):
        self["hint"].setText(error_text(e))

    def results(self, found):
        self.found, self.marked = found, set()
        self.draw(1 if found else 0)
        self["help"].setText(self.steps if found or engine.profiles() else _(
            "You need a VPN service: the plugin does not contain one.\n\n1. On the PC open the website of your VPN and log in. "
            "A free one is protonvpn.com.\n\n2. Download the WireGuard file (.conf) or the OpenVPN one (.ovpn).\n\n3. Come back here "
            "and send it with the first row, or copy it to a USB stick.\n\nUsername and password of the box (root) are not used here."))
        self["hint"].setText(_("Configurations found: %d") % len(found) if found else
                             _("Nothing found. Send the files from the phone with OK, or BLUE: choose their folder."))

    def draw(self, index=None):
        have = set(p.name for p in engine.profiles())
        rows = [["#phone", P(18, 16, 50, "import"), T(80, 8, 1030, 40, _("From the phone or the PC")),
                 T(80, 48, 1030, 28, fit(_("Without USB and FTP: send the files and paste username and password"), 1030, 20), 1,
                   C_MUTED, C_LIGHT)]]
        for i, f in enumerate(self.found):
            info = ("WireGuard" if f.wireguard else "OpenVPN") + DOT + f.proto + DOT + f.server + DOT + f.place
            rows.append([i, P(30, 29, 26, "check_on" if i in self.marked else "check_off"),
                         T(80, 8, 740, 40, fit(f.title, 740, 28)),
                         T(80, 48, 1030, 28, fit(info, 1030, 20), 1, C_MUTED, C_LIGHT),
                         T(830, 8, 280, 40, fit(_("already present"), 280, 20) if f.title in have else "", 1, C_ORANGE,
                           C_WHITE, RIGHT)])
        self["list"].fill(rows, index)

    def mark(self):
        i = self["list"].key()
        if i == "#phone":
            self.openCB(self.phoned, PhoneScreen, error_text)
        elif i is not None:
            self.marked ^= {i}
            self.draw()
            self["list"].down()

    def markAll(self):
        every = set(range(len(self.found)))
        self.marked = set() if self.marked == every else every
        self.draw()

    def browse(self):
        self.openCB(lambda path=None: path and self.search(path), BrowserScreen)

    def phoned(self, names=None):
        if names:
            self.first = names[-1]
            self.imported((names, []))
        else:
            self.draw()

    def doImport(self):
        if self["list"].key() == "#phone" and not self.marked and not self.busy:
            return self.mark()
        if self.busy or not self.found:
            return
        chosen = sorted(self.marked) or [self["list"].key()]
        self["hint"].setText(_("Please wait..."))
        self.run(self.importAll, self.imported, self.failed, [self.found[i] for i in chosen])

    @staticmethod
    def importAll(items):
        done, errors = [], []
        for f in items:
            try:
                done.append(engine.import_found(f).name)
            except Exception as e:
                errors.append((f.title, e))
        return done, errors

    def imported(self, result):
        done, errors = result
        self.marked = set()
        self.draw()
        if done:
            self.first = done[0]
        text = _("Imported: %d") % len(done)
        self["hint"].setText(text)
        need = [n for n in done if engine.Profile(n).needs_login()]
        if errors:
            text += "\n\n" + "\n".join("%s: %s" % (t, error_text(e)) for t, e in errors[:4])
            self.openCB(lambda *a: need and self.askLogin(need, self.loginSaved), MessageBox, text,
                        MessageBox.TYPE_ERROR if not done else MessageBox.TYPE_INFO)
        elif need:
            self.openCB(lambda yes: self.askLogin(need, self.loginSaved) if yes else self.leave(), MessageBox,
                        text + "\n\n" + _("This VPN needs username and password. Type them now?"),
                        MessageBox.TYPE_YESNO)
        else:
            self.leave()

    def loginSaved(self):
        self.leave()


class BrowserScreen(BaseScreen):
    """Chooses a folder (GREEN) or a single file (OK)."""
    page = "import"

    def __init__(self, session, path="/media/", ok_text=None):
        self.skin = frame("OpenVpnManagerBrowser", list_widget("list", 2, 94, 1796, 806))
        Screen.__init__(self, session)
        self.setupBase(_("Choose folder"), (_("Back"), ok_text or _("Search here"), "", ""))
        self["list"] = Rows(60, (28,))
        self.path = path
        self.actions({"ok": self.enter, "green": lambda: self.close(self.path), "cancel": self.close, "red": self.close,
                      "up": self["list"].up, "down": self["list"].down,
                      "left": self["list"].pageUp, "right": self["list"].pageDown})
        self.atStart(self.draw)

    def draw(self, select=None):
        self["headright"].setText(self.path)
        try:
            names = sorted((n for n in os.listdir(self.path) if not n.startswith(".")), key=lambda s: s.lower())
        except OSError:
            names = []
        dirs = [n for n in names if os.path.isdir(os.path.join(self.path, n))]
        files = [n for n in names if n.lower().endswith((".ovpn", ".conf", ".zip")) and n not in dirs]
        rows = [] if self.path == "/" else [["..", T(36, 0, 1700, 60, "..", 0, C_YELLOW)]]
        rows += [[n + "/", T(36, 0, 1700, 60, n + "/", 0, C_YELLOW)] for n in dirs]
        rows += [[n, T(36, 0, 1700, 60, n)] for n in files]
        keys = [r[0] for r in rows]
        self["list"].fill(rows, keys.index(select) if select in keys else 0)

    def enter(self):
        key = self["list"].key()
        if key == "..":
            old = os.path.basename(self.path.rstrip("/")) + "/"
            self.path = os.path.join(os.path.dirname(self.path.rstrip("/")), "")
            self.draw(old)
        elif key and key.endswith("/"):
            self.path = os.path.join(self.path, key)
            self.draw()
        elif key:
            self.close(os.path.join(self.path, key))


# ================================================================ settings
class SettingsScreen(BaseScreen):
    page = "settings"
    tab = 3

    def __init__(self, session, home=None):
        self.skin = frame("OpenVpnManagerSettings", (
            tab_bar(3) + list_widget("list", 2, 196, 1100, 700) + divider(1102, 194) +
            label("help", 1140, 216, 620, 500, 26, "#e6ddd4")))
        Screen.__init__(self, session)
        self.setupBase(PLUGIN_NAME, (_("Back"), _("Change"), "", ""))
        self.setupTabs(tab_texts())
        self.home = home
        self["list"] = Rows(50, (26, 19))
        self["help"] = Label("")
        self.actions({"ok": lambda: self.change(0), "green": lambda: self.change(0), "cancel": self.leave, "red": self.leave,
                      "left": lambda: self.change(-1), "right": lambda: self.change(1),
                      "up": lambda: self.move(-1), "down": lambda: self.move(1)})
        self["list"].onSelectionChanged.append(self.showRowHelp)
        self.atStart(lambda: self.draw(1))

    def rows(self):
        yes = {True: _("Yes"), False: _("No")}
        dns = {"vpn": _("From the VPN"), "custom": _("Custom"), "keep": _("Do not change")}
        out = [("#c", _("CONNECTION"), "", ""),
               ("autostart", _("Connect at startup"), yes[cfg.autostart.value],
                _("Connect at startup: when the box starts, the last VPN used connects by itself.")),
               ("dns", _("DNS servers"), dns[cfg.dns.value],
                _("DNS servers: \"From the VPN\" is the safest choice. \"Custom\" uses the two addresses you type. \"Do "
                  "not change\" keeps those of your network, and your internet provider can see which sites you open."))]
        if cfg.dns.value == "custom":
            out += [(k, "    DNS %s" % k[-1], getattr(cfg, k).value,
                     _("Changes to the DNS apply from the next connection.")) for k in ("dns1", "dns2")]
        order = {"name": _("Name"), "ping": "Ping"}
        out += [("restart_stream", _("Restart the streaming"), yes[cfg.restart_stream.value],
                 _("Restart the streaming: when the VPN connects or disconnects, an internet channel being watched starts "
                   "again by itself, with the new address.")),
                ("block", _("Stop the internet if the VPN drops"), yes[cfg.block.value],
                 _("Stop the internet if the VPN drops: nothing goes out on your normal line until the VPN comes back or you disconnect "
                   "it. The home network keeps working. It also turns off IPv6 while the VPN is on.\n\nWith \"Only these sites\" it is not "
                   "needed: those sites already stop by themselves.")),
                ("ipv6", _("IPv6 in the VPN"), yes[cfg.ipv6.value],
                 _("IPv6 in the VPN: only for WireGuard. With \"No\" the VPN uses IPv6 only if your line has it, so nothing goes out "
                   "unprotected. Choose \"Yes\" to have it also when your line does not. It applies from the next connection.")),
                ("standby", _("Turn off the VPN in standby"), yes[cfg.standby.value], standby_text()),
                ("reserve", _("Reserve server"), yes[cfg.reserve.value],
                 _("Reserve server: if the VPN drops and does not come back within a minute, another server of the same country is "
                   "connected. During the change, for a few seconds, the traffic uses your normal line.")),
                ("notices", _("Notices on screen"), yes[cfg.notices.value],
                 _("Notices on screen: while you watch TV, tells you if the VPN drops and when it comes back.")),
                ] + self.clockRows() + [
                ("#o", _("OTHER"), "", ""),
                ("updates", _("Look for new versions"), yes[cfg.updates.value],
                 _("Look for new versions: once a day, when you open the plugin. If there is one, it asks before installing anything.")),
                ("big", _("Larger text"), yes[cfg.big.value], _("Larger text: the small writings are easier to read from far away. Long names "
                                                                "may be cut.")),
                ("sort", _("Order of the list"), order[cfg.sort.value],
                 _("Order of the list: by name, or by ping with the fastest server first.")),
                ("show_ip", _("Show public address"), yes[cfg.show_ip.value],
                 _("Show public address: asks ipinfo.io (or ip-api.com) which address the internet sees. Turn it off if "
                   "you do not want this request.")),
                ("port", _("Port of the phone page"), cfg.port.value or _("Automatic"),
                 _("Port of the phone page: the number after the address, used only while the window \"From the phone or the PC\" is open. Leave it "
                   "empty for automatic (8765, or the next free one). If the port you choose is busy, an automatic one is used: the address on "
                   "TV is always the right one.")),
                ("ext_menu", _("Show in the extensions menu"), yes[cfg.ext_menu.value],
                 _("Opens OpenVpnManager from the extensions menu (long BLUE key on many boxes). Restart the GUI to apply.")),
                ("#b", _("BACKUP"), "", ""),
                ("backup", _("Save everything on USB"), "",
                 _("Saves VPNs, logins, sites, channels and settings in one file, for a new image or another box.\n\nThe file "
                   "contains your passwords and keys: keep it for yourself and never publish it.")),
                ("restore", _("Put a backup back"), "",
                 _("Looks for a backup on USB, hard disk and /tmp. VPNs with the same name are replaced, the others stay.")),
                ("#l", _("LOG"), "", ""),
                ("debug", _("Debug log"), yes[cfg.debug.value],
                 _("Debug log: writes everything the plugin and OpenVPN do. Turn it on only to look for a problem. Usernames "
                   "and passwords are never written.")),
                ("log_folder", _("Log folder"), cfg.log_folder.value,
                 _("Log folder: where logs and reports are saved. If the drive is missing, /tmp is used.")),
                ("viewlog", _("View logs"), "",
                 _("Shows the logs. BLUE prepares a report without addresses and names, to publish on the forum.")),
                ("#i", _("Information and updates").upper(), "", ""),
                ("about", _("Information and updates"), "v" + __version__,
                 _("INFO: version, updates and how to support the project.")),
                ("guide", _("Guide"), "", _("Press HELP at any time: the guide explains everything step by step."))]
        return out

    def draw(self, index=None):
        out = []
        for key, name, value, _help in self.rows():
            if key.startswith("#"):
                out.append([key, T(36, 4, 1000, 40, name, 1, C_YELLOW, C_YELLOW, BOTTOM)])
            else:
                out.append([key, T(36, 0, 620, 50, fit(name, 620, 26), 0, C_TEXT, C_WHITE),
                            T(660, 0, 410, 50, fit(value, 410, 26), 0, C_INFO, C_WHITE, RIGHT)])
        self["list"].fill(out, index)
        self.showRowHelp()

    def move(self, step):
        rows, i = self["list"].list, self["list"].getSelectedIndex() + step
        while 0 <= i < len(rows) and rows[i][0].startswith("#"):
            i += step
        if 0 <= i < len(rows):
            self["list"].moveToIndex(i)

    def showRowHelp(self):
        for key, _name, _value, text in self.rows():
            if key == self["list"].key():
                self["help"].setText(text)

    def clockRows(self):
        about = _("The VPN turns on and off by itself at these hours. LEFT / RIGHT: 15 minutes, OK: list of the hours. If you turn it off "
                  "by hand it stays off until the next time; if it was already on, it stays on at the end.")
        out = [("#t", _("HOURS"), "", ""),
               ("clock", _("VPN at set hours"), {True: _("Yes"), False: _("No")}[cfg.clock.value], about)]
        if cfg.clock.value:
            days = {"all": _("Every day"), "work": _("Monday to Friday"), "weekend": _("Saturday and Sunday")}
            out += [("clock_vpn", "    VPN", cfg.clock_vpn.value or _("the last one used"), about),
                    ("clock_on", "    " + _("Turns on at"), cfg.clock_on.value, about),
                    ("clock_off", "    " + _("Turns off at"), cfg.clock_off.value, about),
                    ("clock_days", "    " + _("Days"), days.get(cfg.clock_days.value, ""), about)]
        return out

    def changeClock(self, key, step):
        if key == "clock_days":
            save(cfg.clock_days, clock.DAYS[(clock.DAYS.index(cfg.clock_days.value) + (step or 1)) % 3])
        elif key == "clock_vpn":
            names = [""] + [p.name for p in engine.profiles()]
            now = names.index(cfg.clock_vpn.value) if cfg.clock_vpn.value in names else 0
            if step:
                save(cfg.clock_vpn, names[(now + step) % len(names)])
            else:
                return self.openCB(lambda c=None: c and self.clockChosen(key, c[1]), ChoiceBox, title="VPN", selection=now,
                                   list=[(n or _("the last one used"), n) for n in names])
        else:
            element = getattr(cfg, key)
            now = clock.minutes(element.value)
            if step:
                save(element, clock.text_of((now // 15 + step) * 15))
            else:
                return self.openCB(lambda c=None: c and self.clockChosen(key, c[1]), ChoiceBox, selection=now // 30, list=[
                    (clock.text_of(n * 30), clock.text_of(n * 30)) for n in range(48)],
                    title=_("Turns on at") if key == "clock_on" else _("Turns off at"))
        self.draw()

    def clockChosen(self, key, value):
        save(getattr(cfg, key), value)
        self.draw()

    def change(self, step=1):
        key = self["list"].key()
        if key and key.startswith("clock_"):
            return self.changeClock(key, step)
        step = step or 1
        if key in ("autostart", "show_ip", "ext_menu", "notices", "restart_stream", "reserve", "block", "standby", "debug", "clock", "big", "updates", "ipv6"):
            element = getattr(cfg, key)
            save(element, not element.value)
            if key == "big":
                ui.BIG[0] = cfg.big.value
                return self.close(3)  # drawn again with the new size
            if key == "ipv6":
                wireguard.IPV6[0] = cfg.ipv6.value
            if key == "block" and WATCH:
                WATCH[0].guardLine(engine.Monitor().poll())
            if key == "show_ip" and self.home:
                self.home.askIp()
            if key == "debug":
                debug.setup(cfg.debug.value, cfg.log_folder.value)
                debug.log("debug log on, OpenVpnManager %s, Python %s, OpenVPN %s, %s" % (
                    __version__, sys.version.split()[0], engine.version(), netinfo.image()))
        elif key == "dns":
            modes = ["vpn", "custom", "keep"]
            save(cfg.dns, modes[(modes.index(cfg.dns.value) + step) % 3])
        elif key == "sort":
            save(cfg.sort, "ping" if cfg.sort.value == "name" else "name")
        elif key == "log_folder":
            return self.openCB(self.folderChosen, BrowserScreen, "/media/", _("Use this folder"))
        elif key == "backup":
            return self.openCB(self.saveBackup, BrowserScreen, "/media/", _("Use this folder"))
        elif key == "restore":
            return self.findBackup()
        elif key == "viewlog":
            return self.session.open(LogScreen)
        elif key == "about":
            return self.session.open(AboutScreen)
        elif key == "guide":
            return self.session.open(GuideScreen)
        elif key == "port":
            return self.openCB(self.portTyped, VirtualKeyBoard, title=_("Port: from 1024 to 65535, empty for automatic"), text=cfg.port.value)
        elif key in ("dns1", "dns2"):
            return self.openCB(lambda text: self.dnsTyped(key, text), VirtualKeyBoard, title="DNS %s" % key[-1],
                               text=getattr(cfg, key).value)
        self.draw()

    # ------------------------------------------------------------ backup
    SAVED = ("last", "autostart", "dns", "dns1", "dns2", "show_ip", "ext_menu", "sort", "notices", "restart_stream", "reserve", "block",
             "standby", "ipv6", "port", "big", "updates", "clock", "clock_vpn", "clock_on", "clock_off", "clock_days")

    def saveBackup(self, path=None):
        if not path or not os.path.isdir(path) or self.busy:
            return
        if not os.access(path, os.W_OK):
            return self.message(_("This folder is read-only: choose another one."), MessageBox.TYPE_ERROR, 6)
        self["help"].setText(_("Please wait..."))
        self.run(backup.make, lambda p: self.told(_("Backup saved in %s\nIt contains your passwords and keys: keep it for yourself.") % p),
                 self.backupFailed, path, dict((k, getattr(cfg, k).value) for k in self.SAVED))

    def told(self, text):
        self.showRowHelp()
        self.message(text)

    def backupFailed(self, e):
        self.showRowHelp()
        self.message(error_text(e), MessageBox.TYPE_ERROR)

    def findBackup(self):
        if not self.busy:
            self["help"].setText(_("Please wait..."))
            self.run(backup.find, self.backupsFound, self.backupFailed, (debug.folder(),))

    def backupsFound(self, found):
        self.showRowHelp()
        if not found:
            return self.message(_("No backup found on USB, hard disk or /tmp."), timeout=8)
        self.openCB(lambda c=None: c and self.run(backup.restore, self.restored, self.backupFailed, c[1]), ChoiceBox,
                    title=_("Put a backup back"), list=[(p, p) for p in found[:14]])

    def restored(self, result):
        count, settings = result
        for k in self.SAVED:
            element = getattr(cfg, k)
            if k in settings and type(settings[k]) is type(element.value) and (k != "dns" or settings[k] in ("vpn", "custom", "keep")) \
                    and (k != "sort" or settings[k] in ("name", "ping")) and (k != "clock_days" or settings[k] in clock.DAYS):
                element.value = settings[k]
                element.save()
        configfile.save()
        wireguard.IPV6[0] = cfg.ipv6.value
        phone.CHOSEN[0] = cfg.port.value
        self.draw()
        self.message(_("VPNs put back: %d") % count)

    def folderChosen(self, path=None):
        if not path or not os.path.isdir(path):
            return
        if not os.access(path, os.W_OK):
            return self.message(_("This folder is read-only: choose another one."), MessageBox.TYPE_ERROR, 6)
        save(cfg.log_folder, path.rstrip("/") or "/")
        debug.setup(cfg.debug.value, cfg.log_folder.value)
        self.draw()

    def portTyped(self, text=None):
        if text is None:
            return
        text = text.strip()
        if text and not phone.valid_port(text):
            return self.message(_("Port: from 1024 to 65535, empty for automatic"), MessageBox.TYPE_ERROR, 6)
        save(cfg.port, text)
        phone.CHOSEN[0] = text
        self.draw()

    def dnsTyped(self, key, text):
        if text is None:
            return
        if engine.valid_ip(text):
            save(getattr(cfg, key), text.strip())
            self.draw()
        else:
            self.message(_("This is not a valid address: %s") % text, MessageBox.TYPE_ERROR, 6)


# ================================================================ log, about
class LogScreen(BaseScreen):
    page = "problems"

    def __init__(self, session):
        self.skin = frame("OpenVpnManagerLog", list_widget("list", 2, 98, 1796, 792))
        Screen.__init__(self, session)
        self.setupBase(_("Logs and report"), (_("Back"), _("Refresh"), _("Debug log"), _("Prepare report")))
        self["list"] = Rows(44, (28,))
        self.debug = False
        self.actions({"ok": self.close, "cancel": self.close, "red": self.close, "green": self.draw,
                      "yellow": self.switch, "blue": self.report,
                      "up": self["list"].up, "down": self["list"].down,
                      "left": self["list"].pageUp, "right": self["list"].pageDown})
        self.atStart(self.draw)

    def switch(self):
        self.debug = not self.debug
        self["key_yellow"].setText(_("Connection log") if self.debug else _("Debug log"))
        self.draw()

    def draw(self):
        self["headright"].setText(debug.path() if self.debug else engine._run("openvpn.log"))
        lines = (debug.tail(debug.path()) if self.debug else engine.log_text()).split("\n")[-400:]
        if not "".join(lines):
            lines = [_("The log is empty. Turn on the debug log in the settings.") if self.debug else
                     _("The log is empty: connect a VPN first.")]
        rows = []
        for i, line in enumerate(lines):
            color = C_RED if any(w in line for w in ("ERROR", "error", "FAILED", "failed", "Cannot")) else \
                C_GREEN if "Initialization Sequence Completed" in line else C_INFO
            # the time is enough, the date only takes room; long lines go on in the next row
            line = re.sub(r"^\d{4}-\d\d-\d\d (\d\d:\d\d:\d\d)(?:[.,]\d+| us=\d+)?", r"\1 ", line)
            for n, part in enumerate(textwrap.wrap(line, 108, break_on_hyphens=False) or [""]):
                x = 124 if n else 24
                rows.append([i, T(x, 0, 1764 - x, 44, part, 0, color, C_WHITE, LEFT)])
        self["list"].fill(rows, len(rows) - 1)

    def report(self):
        words, confs = [], []
        for p in engine.profiles():
            words += [p.name, p.server, p.username()] + split.load(p)[1]
            skip = False
            for line in engine.read_text(os.path.join(p.dir, p.conf)).split("\n"):
                line = re.sub(r"^(\w*(?:Key|Address|DNS|Endpoint))\s*=.*", r"\1 = ...", line)
                if line.startswith("</"):
                    skip = False
                if not skip:
                    confs.append(line)
                if line.startswith("<") and line[1:2] != "/" and line != "<connection>":
                    skip = True
                    confs.append("...")
            confs.append("")
        line = netinfo.load(netinfo.LINE_FILE)
        words.append(line.get("org"))
        info = ["OpenVpnManager %s %s" % (__version__, __build__), "Python %s" % sys.version.split()[0], netinfo.image(),
                "box: %s" % box_model(),
                "OpenVPN %s" % (".".join(map(str, engine.version())) if engine.binary() else "not installed"),
                "WireGuard: tool %s, module %s" % (bool(wireguard.tool()), os.path.isdir("/sys/module/wireguard")), "tun: %s" % engine.tun_ready(),
                "kernel: %s" % " ".join(os.uname()[2::2]), "memory: %s" % memory(),
                "DNS: %s, %s" % (cfg.dns.value, ", ".join(engine.nameservers())),
                "routes: %s" % netinfo.routes(), "autostart: %s" % cfg.autostart.value]
        path = debug.report([("BOX", "\n".join(info)), ("CONFIGURATIONS", "\n".join(confs)),
                             ("PRIVACY TEST", privacy_text()), ("OPENVPN", without_parameters(engine.log_text())), ("DEBUG", debug.tail(debug.path()) or "(the debug log is empty: it is needed only if something does not work)")], words)
        self.message(_("Report saved in %s\nAddresses, names and logins are hidden, but read it before you publish it.")
                     % path)


class AboutScreen(BaseScreen):
    page = "start"

    def __init__(self, session, look=False):
        self.skin = frame("OpenVpnManagerAbout", (
            '<ePixmap position="200,120" size="160,160" pixmap="%s/logo.png" alphatest="blend" scale="1" zPosition="2" />' % IMG +
            label("name", 400, 130, 1200, 60, 44, extra='valign="center" ') +
            label("about", 400, 192, 1200, 112, 24, "#b0a8a0") +
            box(200, 310, 1400, 110) +
            label("upd", 230, 320, 1340, 90, 26, "#ddd6cf", "#121213", 'valign="center" ') +
            label("coffee", 200, 440, 1400, 50, 32, "#ffcc00", extra='halign="center" valign="center" ') +
            '<ePixmap position="500,510" size="300,300" pixmap="%s/qr_paypal.png" scale="1" zPosition="2" />' % IMG +
            '<ePixmap position="1000,510" size="300,300" pixmap="%s/qr_kofi.png" scale="1" zPosition="2" />' % IMG +
            label("l1", 500, 822, 300, 50, 26, "#e6ddd4", extra='halign="center" valign="center" ') +
            label("l2", 1000, 822, 300, 50, 26, "#e6ddd4", extra='halign="center" valign="center" ')))
        Screen.__init__(self, session)
        self.setupBase(_("Information and updates"), (_("Back"), _("Check for updates"), "", ""))
        self["name"] = Label(("%s %s  %s" % (PLUGIN_NAME, __version__, __build__)).strip())
        self["about"] = Label("by Lululla" + DOT + "github.com/Belfagor2005\n" +
                              "OpenVPN %s" % (".".join(map(str, engine.version())) if engine.binary() else "-") +
                              DOT + "WireGuard" +
                              "\n" + _("Independent plugin, not affiliated with OpenVPN Inc."))
        self["coffee"] = Label(_("Do you like this plugin? Offer me a coffee!"))
        self["l1"], self["l2"] = Label("PayPal"), Label("Ko-fi")
        self["upd"] = Label(_("GREEN: looks for a new version on GitHub."))
        self.new = None
        self.actions({"ok": self.close, "cancel": self.close, "red": self.close, "green": self.check,
                      "yellow": self.install})
        if look:
            self.atStart(self.check)

    def check(self):
        from . import updater
        if not self.busy:
            self["upd"].setText(_("Please wait..."))
            self.run(updater.check, self.checked, self.updateFailed)

    def checked(self, info):
        self.new = info["version"] if info["newer"] else None
        self["key_yellow"].setText(_("Install") if self.new else "")
        self["upd"].setText(_("Version %s is available. YELLOW installs it.") % self.new if self.new else
                            _("You have the latest version."))

    def updateFailed(self, e):
        self["upd"].setText(_("Update not possible: %s") % e)

    def install(self):
        from . import updater
        if self.new and not self.busy:
            self["upd"].setText(_("Please wait..."))
            self.run(updater.install, self.installed, self.updateFailed, self.new)

    def installed(self, version):
        self.new = None
        self["key_yellow"].setText("")
        self["upd"].setText("%s %s" % (PLUGIN_NAME, version))
        self.openCB(self.restart, MessageBox, _("Update installed. Restart the GUI now?"), MessageBox.TYPE_YESNO)

    def restart(self, yes):
        if yes:
            from Screens.Standby import TryQuitMainloop
            self.session.open(TryQuitMainloop, 3)


# ================================================================ entry points
def main(session, **kwargs):
    session.open(VpnHome)


WATCH = []


def standby_text():
    return _("Turn off the VPN in standby: it goes off when the box goes to standby and comes back when you turn the box on. During "
             "recordings it stays on, and it is ready a minute before a timer. In standby the box uses your normal line.")


class Watcher(object):
    """Follows the VPN while you watch TV: notices, streaming restart, debug log."""

    def __init__(self, session):
        self.session, self.monitor = session, engine.Monitor()
        self.state, self.dropped = self.monitor.poll()["state"], False
        self.fixing = self.working = False
        self.bad_since, self.moves = 0, []
        self.unwanted = 0  # see guardLine
        self.keeping, self.kept = False, 0  # other VPNs, see others.py
        self.holding, self.lost, self.tries = "", 0, 0  # see comeBack
        self.pausing = None  # (VPN, end of the pause)
        self.in_time, self.timed, self.born = None, "", time.monotonic()  # see hours
        self.slept, self.since = None, 0  # VPN turned off by the standby: see asleep
        self.auto, self.tried = {}, None  # VPN turned on by a channel; the last one tried
        self.why, self.errors, self.retry = "", 0, 0  # why the VPN of a channel is off; attempts gone wrong, time of the next one
        self.safe = False  # after two bad starts nothing connects by itself: see engine.is_safe_start
        self.zap = Timer(self.channel)
        self.leaving = 0
        try:
            session.nav.event.append(self.serviceEvent)
        except AttributeError:
            pass  # the timer is enough
        self.timer = Timer(self.tick)
        self.timer.start(5000)

    def tick(self):
        try:
            engine.finished()
            engine.guard_dns()
            engine.trim_log()
            if self.safe:
                if not engine.active().get("name"):
                    return
                self.safe = False  # connected by hand
            if self.paused() or self.asleep():
                return
            self.hours()
            self.check()
            self.channel()
            if learn.expired():
                deferToThread(learn.stop, True)
        except Exception:
            debug.error("watcher")

    # ------------------------------------------------------------ pause, hours
    def forget(self):
        """The VPN goes off because somebody wants it: it has not dropped."""
        self.dropped, self.holding, self.lost = False, "", 0

    def pause(self, minutes):
        name = engine.active().get("name")
        self.pausing = (name, time.monotonic() + minutes * 60)
        self.forget()
        self.state = "off"
        debug.log("pause of %s: %d minutes" % (name, minutes))
        return self.work(engine.disconnect, False).addCallback(lambda _r: cfg.restart_stream.value and self.restartStream())

    def paused(self):
        """True: nothing else to look after."""
        if not self.pausing or self.working:
            return self.pausing is not None
        name, end = self.pausing
        if engine.active().get("name") or not engine.is_profile(name):  # turned on by hand in the meantime
            self.pausing = None
            return False
        if time.monotonic() < end:
            return True
        self.pausing, self.holding = None, name
        debug.log("the pause is over: %s on" % name)
        self.work(engine.connect, name, cfg.dns.value, dns_servers())
        return True

    def hours(self):
        """Only the moments when the hours begin and end count: in between, who turns the VPN on or off by hand is right."""
        if not cfg.clock.value:
            self.in_time, self.timed = False, ""
            return
        now = time.localtime(time.time())
        if now.tm_year < 2024 or time.monotonic() - self.born < 20 or self.working or speed_running():
            return  # the clock of the box is not ready, or the connection at startup is
        inside = clock.is_open(now, cfg.clock_on.value, cfg.clock_off.value, cfg.clock_days.value)
        if self.in_time is None and inside and os.path.exists(engine._run("manual_off")):
            self.in_time = True  # the GUI was restarted after the VPN had been turned off by hand
        if inside == bool(self.in_time):
            self.in_time = inside
            return
        self.in_time = inside
        on, name = engine.active().get("name"), cfg.clock_vpn.value or cfg.last.value
        if inside:
            p = engine.Profile(name) if name and engine.is_profile(name) else None
            if on == name or not p or p.needs_login() or p.needs_keypass():
                return
            debug.log("hours: %s on" % name)
            self.timed = name
            if self.auto:  # a channel with its own rule is on air: this VPN comes after it
                self.auto["before"] = name
                return
            self.holding = name
            self.work(engine.connect, name, cfg.dns.value, dns_servers())
        elif self.timed:
            name, self.timed = self.timed, ""
            if self.auto and self.auto["before"] == name:
                self.auto["before"] = None  # a channel has its own VPN now
            elif on == name:
                debug.log("hours: %s off" % name)
                self.forget()
                self.work(engine.disconnect, False)

    # ------------------------------------------------------------ standby
    def recording(self):
        """A recording is running, or a timer starts in less than a minute."""
        nav = self.session.nav
        try:
            soon = nav.RecordTimer.getNextRecordingTime()
            return bool(nav.getRecordings()) or nav.RecordTimer.isRecording() or 0 <= soon - time.time() < 60
        except (AttributeError, TypeError):
            return False

    def asleep(self):
        """With the box in standby the VPN is off, except for the recordings. True: nothing else to look after."""
        from Screens import Standby
        now = time.time()
        if self.working:
            return self.slept is not None
        want = cfg.standby.value and Standby.inStandby is not None and not self.recording()
        if not want:
            self.since = 0
            if self.slept is None:
                return False
            name, self.slept = self.slept, None
            if engine.is_profile(name) and not engine.active().get("name"):
                debug.log("standby is over: %s on" % name)
                self.holding = name  # if it goes wrong, comeBack tries again
                self.work(engine.connect, name, cfg.dns.value, dns_servers())
                return True
            return False
        if self.slept is not None:
            return True
        self.since = self.since or now
        name = engine.active().get("name")
        if not name or 0 <= now - self.since < 8:  # not for a standby of a moment
            return False
        debug.log("standby: %s off" % name)
        self.slept, self.state = name, "off"
        self.forget()
        self.work(engine.disconnect, False)
        return True

    # ------------------------------------------------------------ channels with their own VPN
    def serviceEvent(self, _event):
        self.zap.start(1200, True)

    def channel(self):
        rules = channels.load()
        if self.safe or (not rules and not self.auto) or self.working or speed_running():
            return
        ref = self.session.nav.getCurrentlyPlayingServiceReference()
        if not ref:
            return
        want, now = channels.vpn_for(ref, rules), engine.active().get("name") if engine.running() else None
        if want == channels.OUT:
            self.leaving, self.why = 0, ""
            if self.auto.get("vpn") == want:
                if now:  # turned on by hand on this channel
                    self.auto, self.tried = {}, want
            elif now and self.tried != want:
                debug.log("channel without VPN: %s off" % now)
                self.auto = {"vpn": want, "before": self.auto["before"] if self.auto else now}
                self.forget()
                self.work(engine.disconnect, False)
            return
        if want:
            self.leaving = 0
            if now == want:
                self.tried, self.why, self.errors = want, "", 0
                return
            # who turns the VPN off by hand on these channels is right
            if self.auto.get("vpn") == want and os.path.exists(engine._run("manual_off")):
                self.tried = want
            if self.tried == want:
                self.reason(_("You turned it off by hand: it starts again when you come back to the channel."))
                return
            if time.time() < self.retry:
                return
            self.startFor(want, now)
            return
        self.tried, self.why, self.errors, self.retry = None, "", 0, 0
        if not self.auto:
            return
        by_hand = now is None and os.path.exists(engine._run("manual_off"))
        if by_hand or now not in (self.auto["vpn"], None):
            self.auto = {}
            return
        self.leaving = self.leaving or time.time()
        if time.time() - self.leaving < 8:  # only passing by
            self.zap.start(4000, True)
            return
        before, self.auto, self.leaving = self.auto["before"], {}, 0
        debug.log("channel left: back to %s" % (before or "the normal line"))
        if before and engine.is_profile(before):
            self.work(engine.connect, before, cfg.dns.value, dns_servers())
        else:
            self.work(engine.disconnect, False)

    def startFor(self, want, now):
        p = engine.Profile(want) if engine.is_profile(want) else None
        why = _("This VPN is no longer here.") if p is None else \
            _("Username and password are missing: connect it once by hand.") if p.needs_login() or p.needs_keypass() else \
            problem_text("no_openvpn") if not p.wireguard and not engine.binary() else ""
        self.errors += 1
        self.retry = time.time() + min(300, 20 * self.errors)  # if it goes wrong, tries again more and more slowly
        if why:
            self.reason(why)
            return
        self.why = ""
        self.auto = {"vpn": want, "before": self.auto["before"] if self.auto else now}
        debug.log("channel: %s on, attempt %d" % (want, self.errors))
        self.work(engine.connect, want, cfg.dns.value, dns_servers()).addCallback(lambda _r: self.zap.start(2500, True))

    def reason(self, text):
        if text != self.why:
            self.why = text
            debug.log("channel: the VPN is off: %s" % text)

    def again(self):
        """From the screen of the channels: a new rule works at once."""
        self.tried, self.errors, self.retry = None, 0, 0
        self.channel()

    def onAir(self, name):
        """For the screen of the channels: (key of the rule of the channel on air, state, text) of a VPN."""
        ref = self.session.nav.getCurrentlyPlayingServiceReference()
        rules = channels.load()
        rule = channels.rule_for(ref, rules)
        if not rule or rule["vpn"] != name:
            return None, "off", ""
        key = rule["key"]
        s = self.monitor.poll()
        if name == channels.OUT:
            return key, s["state"], ""
        if s["name"] == name and s["state"] != "off":
            return key, s["state"], problem_text(s.get("problem"), s.get("detail")) if s["state"] in ("failed", "retrying") else ""
        return key, "connecting" if self.working else "off", self.why

    def work(self, fn, *args):
        def end(result):
            self.working = False
            if hasattr(result, "value"):
                self.why = error_text(result.value)
                debug.error("watcher", repr(result.value))
                return None
            return result
        self.working = True
        return deferToThread(fn, *args).addBoth(end)

    # ------------------------------------------------------------ another server when a VPN does not come back
    def rescue(self, s):
        if s["state"] not in ("retrying", "failed") or not self.dropped or not cfg.reserve.value:
            self.bad_since = 0
            return
        now = time.time()
        self.bad_since = self.bad_since or now
        self.moves = [t for t in self.moves if 0 <= now - t < 1800]
        if now - self.bad_since < 60 or self.working or len(self.moves) > 2 or speed_running() or \
                s.get("problem") not in (None, "server", "handshake", "resolve", "wgengine"):
            return
        self.moves.append(now)
        self.bad_since = 0
        old = s["name"]

        def moved(new):
            if new and new != old:
                if cfg.last.value == old:
                    save(cfg.last, new)
                if self.auto.get("vpn") == old:
                    self.auto["vpn"] = new
                self.notice(_("The VPN %s did not come back: now %s is used.") % (old, new))
        self.work(reserve.move, old, cfg.dns.value, dns_servers()).addCallback(moved)

    def guardLine(self, s):
        """The block follows the setting and the VPN. A VPN only for some sites does not need it."""
        now = time.time()
        if self.working or speed_running():
            return
        name = s["name"] or self.holding
        want = cfg.block.value and name and engine.active().get("split") != "only"
        if want or not cfg.block.value:
            self.unwanted = 0
        if want and s["state"] == "connected" and not block.on() and engine.is_profile(s["name"]):
            self.work(block.start, engine.Profile(s["name"]).server)
        elif not want and block.on():
            # for a moment there is no VPN also while one takes the place of another
            self.unwanted = self.unwanted or now
            if not cfg.block.value or s["name"] or not 0 <= now - self.unwanted < 15:
                self.work(block.stop)
        if not self.working:
            inside = s["state"] == "connected" and engine.active().get("split") != "only"
            if inside and not block.on6() and block.wanted6():
                self.work(block.start6)
            elif not inside and block.on6():  # also when OpenVPN tries again: its server may have only IPv6
                self.work(block.stop6)

    def comeBack(self, s):
        """A VPN that has dropped is started again. OpenVPN tries by itself as long as it runs, but when its process or the
        interface of WireGuard is gone, or everything is stopped and the name of the server cannot be asked, only a new start helps."""
        if self.working or speed_running():
            return
        now, by_hand = time.time(), os.path.exists(engine._run("manual_off"))
        if s["state"] == "connected" or by_hand or (s["name"] and s["name"] != self.holding):
            self.holding = ""
        name = s["name"] or self.holding
        if s["state"] not in ("retrying", "failed", "off") or not name or by_hand or \
                not (self.dropped or self.holding or block.on()) or \
                s.get("problem") in ("auth", "cert", "keypass", "options", "cipher"):
            self.lost = 0
            if s["state"] == "connected":
                self.tries = 0
            return
        self.lost = self.lost or now
        wait = 90 if s["state"] == "retrying" else 10 if not self.tries else 300 if self.tries > 10 else 90 if cfg.reserve.value else 45
        if 0 <= now - self.lost < wait or not engine.is_profile(name):
            return
        self.lost, self.holding = now, name
        self.tries += 1
        debug.log("%s has dropped: connecting again, attempt %d" % (name, self.tries))
        self.work(engine.connect, name, cfg.dns.value, dns_servers(), True)

    def check(self):
        if not self.fixing and engine.active().get("split"):
            self.fixing = True
            deferToThread(split.ensure).addBoth(self.fixed)
        s = self.monitor.poll()
        if s["state"] in ("connected", "retrying") and not self.keeping and not self.working and \
                (self.state != s["state"] or not 0 <= time.monotonic() - self.kept < 60):
            self.keeping, self.kept = True, time.monotonic()
            deferToThread(engine.keep_others).addBoth(self.keptOthers)
        self.guardLine(s)
        self.rescue(s)
        self.comeBack(s)
        old, new = self.state, s["state"]
        if old == new:
            return
        self.state = new
        if new == "connected" and cfg.reserve.value:
            deferToThread(reserve.prepare, s["name"]).addErrback(lambda f: debug.log("reserve server: %s" % f.value))
        debug.log("state: %s -> %s %s %s" % (old, new, s["name"] or "", s.get("detail") or s.get("problem") or ""))
        if old == "connected" and new in ("retrying", "failed"):
            self.dropped = True
            self.notice((_("The VPN %s was interrupted: the sites of its list are stopped until it comes back.")
                         if engine.active().get("split") == "only" else
                         _("The VPN %s was interrupted: the internet is stopped until it comes back.") if block.on() else
                         _("The VPN %s was interrupted: the traffic may go out without protection.")) % s["name"])
        elif new == "connected" and self.dropped:
            self.dropped = False
            self.notice(_("The VPN %s is connected again.") % s["name"])
        elif new == "off" and not self.working:
            self.dropped = False
        if (cfg.restart_stream.value or self.auto) and "connected" in (old, new) and new in ("connected", "off"):
            self.restartStream()

    def keptOthers(self, _result):
        self.keeping = False

    def fixed(self, _result):
        self.fixing = False

    def notice(self, text):
        if cfg.notices.value:
            from Tools import Notifications
            Notifications.AddPopup(text=PLUGIN_NAME + "\n" + text, type=MessageBox.TYPE_INFO, timeout=12,
                                   id="OpenVpnManagerNotice")

    def restartStream(self):
        ref = self.session.nav.getCurrentlyPlayingServiceReference()
        if ref and "://" in ref.getPath():
            debug.log("streaming restarted")
            self.session.nav.stopService()
            self.session.nav.playService(ref)


_START = []


def notStarted(failure, name):
    """The connection at startup went wrong: the watcher tries again, more and more slowly."""
    debug.error("autostart", str(failure.value))
    if WATCH and getattr(failure.value, "code", "") in ("network", "resolve", "wgengine", "busy"):
        WATCH[0].holding = name


def sessionstart(reason, session=None, **kwargs):
    """Once the GUI is up: restores the DNS left by a power cut and, if wanted, connects the last VPN."""
    if reason != 0 or session is None or _START:
        return

    def go():
        for old in ("hd", "fhd", "wqhd"):  # images of version 1.x, no longer used
            shutil.rmtree(os.path.join(IMG, old), ignore_errors=True)
        if not engine.running() and engine.is_safe_start():
            debug.error("start", "the box went down twice soon after a connection: this time nothing connects by itself")
            engine.restore_dns()
            if WATCH:
                WATCH[0].safe = True
                WATCH[0].notice(_("The box was restarted twice soon after a connection. To be safe, this time the VPN does not connect "
                                  "by itself: open the plugin and press OK on a VPN."))
            return
        name = cfg.last.value if cfg.autostart.value else ""
        d = deferToThread(engine.autostart, name, cfg.dns.value, dns_servers())
        d.addErrback(notStarted, name)
    try:
        WATCH.append(Watcher(session))
    except Exception:
        debug.error("watcher")
    _START.append(Timer(go))
    _START[0].start(5000, True)


def closing(reason, **kwargs):
    """The GUI is closing in the normal way."""
    if reason == 1:
        engine.CLOSING.set()
        engine.finished(True)


def Plugins(**kwargs):
    desc = _("OpenVPN and WireGuard, made simple")
    out = [PluginDescriptor(name=PLUGIN_NAME, description=desc, icon="images/plugin.png",
                            where=PluginDescriptor.WHERE_PLUGINMENU, fnc=main),
           PluginDescriptor(where=PluginDescriptor.WHERE_SESSIONSTART, fnc=sessionstart),
           PluginDescriptor(where=PluginDescriptor.WHERE_AUTOSTART, fnc=closing)]
    if cfg.ext_menu.value:
        out.append(PluginDescriptor(name=PLUGIN_NAME, description=desc,
                                    where=PluginDescriptor.WHERE_EXTENSIONSMENU, fnc=main))
    return out
