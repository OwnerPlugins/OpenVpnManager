# -*- coding: utf-8 -*-
"""OpenVpnManager - internet channels that turn a VPN on by themselves."""
import json
import os
from urllib.parse import unquote, urlsplit

from Components.Label import Label
from Screens.ChoiceBox import ChoiceBox
from Screens.MessageBox import MessageBox
from Screens.Screen import Screen

from . import _, debug, engine
from .ui import BaseScreen, Rows, T, Timer, box, divider, fit, frame, label, list_widget, C_GREEN, C_INFO, C_LIGHT, C_MUTED, \
    C_ORANGE, C_WHITE, C_YELLOW, RIGHT

FILE = "/etc/enigma2/openvpnmanager/channels.json"


def load():
    """[{"key", "name", "vpn"}]"""
    try:
        return [r for r in json.loads(engine.read_text(FILE) or "[]") if r.get("key") and r.get("vpn")]
    except (ValueError, AttributeError):
        return []


def store(rules):
    engine.private_dir(os.path.dirname(FILE))
    engine.write_private(FILE, json.dumps(rules))


def keys(ref):
    """The keys of a channel: the channel itself, then its server. Empty for satellite and files."""
    path = ref.getPath() if ref else ""
    if "://" not in unquote(path):
        return []
    try:
        host = (urlsplit(unquote(path)).hostname or "").lower()
    except ValueError:
        host = ""
    out = ["ref:" + ":".join(ref.toString().split(":")[:11])]
    if host and host != "localhost" and not host.startswith("127."):
        out.append("host:" + host)
    return out


def vpn_for(ref, rules):
    """Name of the VPN of a channel; its own rule wins over the one of the server."""
    for k in keys(ref):
        for r in rules:
            if r["key"] == k:
                return r["vpn"]
    return None


def vpn_renamed(old, new=None):
    """new None: the VPN was deleted."""
    rules = load()
    if any(r["vpn"] == old for r in rules):
        store([dict(r, vpn=new if r["vpn"] == old else r["vpn"]) for r in rules if new or r["vpn"] != old])


class ChannelsScreen(BaseScreen):
    page = "channels"

    def __init__(self, session, profile, watch=None):
        self.skin = frame("OpenVpnManagerChannels", (
            list_widget("list", 2, 94, 1140, 806) + divider(1142) +
            label("help", 1180, 112, 584, 560, 26, "#e6ddd4") + box(1180, 700, 584, 180, "#1b1608", "#7a6315") +
            label("hint", 1204, 710, 536, 160, 23, "#ffe08a", "#1b1608", 'valign="center" ')))
        Screen.__init__(self, session)
        self.profile, self.watch, self.shown_air = profile, watch, None
        self.setupBase(_("Channels") + ": " + profile.name, (_("Back"), _("Add the channel"), "", ""))
        self["list"], self["hint"] = Rows(62, (28, 21)), Label("")
        self["help"] = Label(_("When you open one of these channels the VPN turns on by itself. When you leave it, everything goes "
                               "back as it was.") + "\n\n" +
                             _("If the VPN was already on before the channel, it stays on.") + "\n\n" + _("Only for internet channels: satellite does not need a VPN."))
        self.actions({"ok": self.ask, "green": self.add, "cancel": self.close, "red": self.close,
                      "up": self["list"].up, "down": self["list"].down,
                      "left": self["list"].pageUp, "right": self["list"].pageDown})
        self.timer = Timer(self.look)
        self.onClose.append(self.timer.stop)
        self.atStart(self.begin)

    def begin(self):
        self.draw()
        self.timer.start(1000)

    def air(self):
        return self.watch.onAir(self.profile.name) if self.watch else (None, "off", "")

    def look(self):
        """Every second: has something changed?"""
        if not self.state.gone and self.air() != self.shown_air:
            self.draw(index=None)

    def draw(self, hint="", index=0):
        self.shown_air = on, state, why = self.air()
        rows = []
        for r in load():
            if r["vpn"] == self.profile.name:
                what = _("all its channels") if r["key"].startswith("host:") else _("channel")
                text, color = what, C_MUTED
                if r["key"] == on:
                    text, color = {"connected": (_("VPN on"), C_GREEN), "connecting": (_("Connecting..."), C_YELLOW)}.get(
                        state, (_("VPN off"), C_ORANGE))
                rows.append([r["key"], T(36, 0, 760, 62, fit(r["name"], 760, 28), 0, C_GREEN if r["key"] == on and
                                         state == "connected" else C_INFO, C_WHITE),
                             T(800, 0, 310, 62, fit(text, 310, 21), 1, color, C_LIGHT, RIGHT)])
        self["list"].fill(rows, index)
        if on and state == "connected":
            hint = _("You are watching this channel with the VPN on.")
        elif on and why:
            hint = why
        self["hint"].setText(hint or (_("OK on a row removes it.") if rows else
                                      _("Open the internet channel, come back here and press GREEN.")))

    def add(self):
        ref = self.session.nav.getCurrentlyPlayingServiceReference()
        found = keys(ref)
        if not found:
            return self.message(_("The channel you are watching is not an internet channel."), timeout=6)
        name = self.channel_name(ref)
        rows = [(_("This channel: %s") % name, (found[0], name))]
        if len(found) > 1:
            rows.append((_("All the channels of %s") % found[1][5:], (found[1], found[1][5:])))
        self.openCB(self.chosen, ChoiceBox, title=_("Add the channel"), list=rows)

    @staticmethod
    def channel_name(ref):
        try:
            from ServiceReference import ServiceReference
            name = ServiceReference(ref).getServiceName()
        except Exception:
            name = ""
        return name.replace("\xc2\x86", "").replace("\xc2\x87", "").strip() or _("channel")

    def chosen(self, choice=None):
        if choice:
            key, name = choice[1]
            self.save([r for r in load() if r["key"] != key] + [{"key": key, "name": name, "vpn": self.profile.name}])
            if self.watch:
                self.watch.again()
            self.draw(_("Added: %s") % name)

    def save(self, rules):
        try:
            store(rules)
        except OSError as e:
            debug.error("channels", repr(e))

    def ask(self):
        key = self["list"].key()
        name = next((r["name"] for r in load() if r["key"] == key), None)
        if name:
            self.openCB(lambda yes: yes and self.remove(key), MessageBox, _("Remove %s from the list?") % name,
                        MessageBox.TYPE_YESNO)

    def remove(self, key):
        self.save([r for r in load() if r["key"] != key])
        self.draw()
