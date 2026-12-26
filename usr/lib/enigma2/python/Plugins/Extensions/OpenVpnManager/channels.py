# -*- coding: utf-8 -*-
"""OpenVpnManager - internet channels that turn a VPN on by themselves."""
import json
import os
import re
from urllib.parse import unquote, urlsplit

from Components.Label import Label
from Screens.ChoiceBox import ChoiceBox
from Screens.MessageBox import MessageBox
from Screens.Screen import Screen

from . import _, debug, engine
from .ui import BaseScreen, Rows, T, Timer, box, divider, fit, frame, label, list_widget, C_GREEN, C_INFO, C_LIGHT, C_MUTED, \
    C_ORANGE, C_WHITE, C_YELLOW, RIGHT

FILE = "/etc/enigma2/openvpnmanager/channels.json"
BOUQUETS = "/etc/enigma2/"
OUT = "-"  # in place of the name of a VPN: channels that turn it off
_READ = {}  # file: (time and size, name, addresses, bouquets inside)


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


def _address(path):
    """The address of an internet channel, always written in the same way; empty for satellite and files."""
    for _i in range(3):
        path = unquote(path)
    return path.split("#")[0].strip() if "://" in path else ""


def _read(name):
    """(name, addresses, bouquets inside) of a bouquet file, read again only when it changes."""
    path = os.path.join(BOUQUETS, os.path.basename(name))
    try:
        st = os.stat(path)
        stamp = (st.st_mtime, st.st_size)
        if name not in _READ or _READ[name][0] != stamp:
            title, found, inside = "", set(), []
            with open(path, encoding="utf-8", errors="replace") as f:
                for line in f:
                    if line.startswith("#NAME"):
                        title = line[5:].strip()
                    elif line.startswith("#SERVICE"):
                        part = line[8:].lstrip(": ").strip().split(":", 10)
                        if len(part) < 11:
                            continue
                        m = re.search(r'FROM BOUQUET "([^"]+)"', part[10])
                        if m:
                            inside.append(m.group(1))
                        else:
                            address = _address(part[10].split(":")[0])
                            if address:
                                found.add(address)
            _READ[name] = (stamp, title, found, inside)
    except OSError:
        return "", set(), []
    return _READ[name][1:]


def addresses(name, seen=()):
    """The internet channels of a bouquet and of the bouquets inside it."""
    _title, found, inside = _read(name)
    more = [addresses(n, seen + (name,)) for n in inside if n != name and n not in seen and len(seen) < 4]
    return found.union(*more) if more else found


def bouquets():
    """[(file, name, how many internet channels)], in the order of the box; only those with internet channels."""
    out = []
    for root in ("bouquets.tv", "bouquets.radio"):
        for n in _read(root)[2]:
            count = len(addresses(n))
            if count and n not in [x[0] for x in out]:
                out.append((n, _read(n)[0] or n, count))
    return out


def rule_for(ref, rules):
    """The rule of a channel: its own wins, then the one of its bouquet, then the one of its server."""
    mine = keys(ref)
    if not mine:
        return None
    for r in rules:
        if r["key"] == mine[0]:
            return r
    address = _address(ref.getPath())
    for r in rules:
        if r["key"].startswith("bouquet:") and address in addresses(r["key"][8:]):
            return r
    return next((r for r in rules if r["key"] in mine[1:]), None)


def vpn_for(ref, rules):
    """Name of the VPN of a channel."""
    r = rule_for(ref, rules)
    return r["vpn"] if r else None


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
        self.out = profile.name == OUT
        self.setupBase(_("Channels without VPN") if self.out else _("Channels") + ": " + profile.name, (_("Back"), _("Add"), "", ""))
        self["list"], self["hint"] = Rows(62, (28, 21)), Label("")
        self["help"] = Label(_("While you watch one of these channels the VPN is off, for the whole box. When you leave the channel the "
                               "VPN comes back.") + "\n\n" + _("A whole bouquet is fine too: the channels you add to it later are "
                                                               "included.") if self.out else
                             _("When you open one of these channels the VPN turns on by itself. When you leave it, everything goes "
                               "back as it was.") + "\n\n" +
                             _("If the VPN was already on before the channel, it stays on.") + "\n\n" + _("Only for internet channels: satellite does not need a VPN.") + "\n\n" +
                             _("A whole bouquet is fine too: the channels you add to it later are included."))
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
                if r["key"].startswith("bouquet:"):
                    what = _("bouquet: %d channels") % len(addresses(r["key"][8:]))
                text, color = what, C_MUTED
                if r["key"] == on and self.out:
                    text, color = (_("VPN off"), C_GREEN) if state == "off" else (_("VPN on"), C_ORANGE)
                elif r["key"] == on:
                    text, color = {"connected": (_("VPN on"), C_GREEN), "connecting": (_("Connecting..."), C_YELLOW)}.get(
                        state, (_("VPN off"), C_ORANGE))
                rows.append([r["key"], T(36, 0, 760, 62, fit(r["name"], 760, 28), 0, C_GREEN if r["key"] == on and
                                         state == "connected" else C_INFO, C_WHITE),
                             T(800, 0, 310, 62, fit(text, 310, 21), 1, color, C_LIGHT, RIGHT)])
        self["list"].fill(rows, index)
        if on and state == "connected" and not self.out:
            hint = _("You are watching this channel with the VPN on.")
        elif on and why:
            hint = why
        self["hint"].setText(hint or (_("OK on a row removes it.") if rows else
                                      _("GREEN adds the channel you are watching or a whole bouquet.")))

    def add(self):
        ref = self.session.nav.getCurrentlyPlayingServiceReference()
        found = keys(ref)
        if not found:
            return self.pick()
        name = self.channel_name(ref)
        rows = [(_("This channel: %s") % name, (found[0], name))]
        if len(found) > 1:
            rows.append((_("All the channels of %s") % found[1][5:], (found[1], found[1][5:])))
        rows.append((_("A whole bouquet"), None))
        self.openCB(self.chosen, ChoiceBox, title=_("Add the channel"), list=rows)

    def pick(self):
        """All the bouquets with internet channels; long lists are read without stopping the GUI."""
        if not self.busy:
            self["hint"].setText(_("Please wait..."))
            self.run(bouquets, self.picked, lambda e: self.picked([]))

    def picked(self, found):
        self.draw(index=None)
        if not found:
            return self.message(_("No bouquet with internet channels."), timeout=6)
        self.openCB(self.chosen, ChoiceBox, title=_("Choose the bouquet"),
                    list=[("%s  (%d)" % (name, count), ("bouquet:" + n, name)) for n, name, count in found])

    @staticmethod
    def channel_name(ref):
        try:
            from ServiceReference import ServiceReference
            name = ServiceReference(ref).getServiceName()
        except Exception:
            name = ""
        return name.replace("\xc2\x86", "").replace("\xc2\x87", "").strip() or _("channel")

    def chosen(self, choice=None):
        if choice and choice[1] is None:
            self.pick()
        elif choice:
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
