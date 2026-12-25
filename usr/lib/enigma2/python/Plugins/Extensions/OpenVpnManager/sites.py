# -*- coding: utf-8 -*-
"""OpenVpnManager - screen of the sites that use a VPN, or that do not."""
import os

from Components.Label import Label
from Screens.ChoiceBox import ChoiceBox
from Screens.MessageBox import MessageBox
from Screens.Screen import Screen
from Screens.VirtualKeyBoard import VirtualKeyBoard

from . import _, debug, engine, netinfo, split, splitdns
from .ui import BaseScreen, Rows, T, box, divider, fit, frame, label, list_widget, C_GREEN, C_INFO, C_LIGHT, C_MUTED, \
    C_ORANGE, C_TEXT, C_WHITE, C_YELLOW, RIGHT


def mode_name(mode):
    return {"all": _("All the traffic"), "only": _("Only these sites"), "except": _("All except these sites")}[mode]


def summary(profile):
    """For the main screen; empty when the VPN carries everything."""
    mode, sites = split.load(profile)
    if mode == "all" or not sites:
        return ""
    return "%s: %d" % (mode_name(mode), len(sites))


class SitesScreen(BaseScreen):
    """Closes with True when the list was changed."""
    page = "sites"

    def __init__(self, session, profile, on):
        self.skin = frame("OpenVpnManagerSites", (
            list_widget("list", 2, 94, 1140, 806) + divider(1142) +
            label("help", 1180, 112, 584, 560, 26, "#e6ddd4") + box(1180, 700, 584, 180, "#1b1608", "#7a6315") +
            label("hint", 1204, 710, 536, 160, 23, "#ffe08a", "#1b1608", 'valign="center" ')))
        Screen.__init__(self, session)
        self.profile, self.on = profile, on
        self.mode, self.sites = split.load(profile)
        self.before = (self.mode, list(self.sites))
        self.found = {}  # site: (address, interface)
        self.setupBase(_("Sites") + ": " + profile.name, (_("Back"), _("Add"), _("Load a file"), _("Check") if on else ""))
        self["list"], self["help"], self["hint"] = Rows(62, (28, 21)), Label(""), Label("")
        self.actions({"ok": self.enter, "green": self.add, "yellow": self.files, "blue": self.check, "cancel": self.leave,
                      "red": self.leave, "up": self["list"].up, "down": self["list"].down,
                      "left": self["list"].pageUp, "right": self["list"].pageDown})
        self.atStart(self.draw)

    def draw(self, index=0, hint=""):
        rows = [["#mode", T(36, 0, 560, 62, _("This VPN is used for"), 0, C_TEXT, C_WHITE),
                 T(600, 0, 510, 62, fit(mode_name(self.mode), 510, 28), 0, C_YELLOW, C_WHITE, RIGHT)]]
        for s in self.sites:
            text, color = "", C_MUTED
            if s in self.found:
                address, dev = self.found[s]
                inside = netinfo.is_tunnel(dev)
                text = _("no address") if not address else "VPN" if inside else _("normal line")
                color = C_ORANGE if not address else C_GREEN if inside == (self.mode == "only") else C_ORANGE
            rows.append([s, T(76, 0, 720, 62, fit(s, 720, 28), 0, C_INFO, C_WHITE),
                         T(800, 0, 310, 62, fit(text, 310, 21), 1, color, C_LIGHT, RIGHT)])
        self["list"].fill(rows, min(index, len(rows) - 1))
        self["help"].setText({
            "all": _("Everything goes through the VPN. Press OK to choose only some sites, or all except some."),
            "only": _("Only the sites of the list go through the VPN: channels, EPG and everything else use your normal line, at "
                      "full speed.\n\nIf the VPN drops, these sites stop and do not use your normal line."),
            "except": _("Everything goes through the VPN, except the sites of the list, which use your normal line."),
        }[self.mode] + "\n\n" + _("A site also includes everything under it: site.com is good for www.site.com and "
                                  "video.site.com."))
        if not hint:
            if not self.sites:
                hint = _("GREEN adds a site. YELLOW loads them from a text file, one per line, in /tmp or USB.")
            elif self.mode == "all":
                hint = _("The list is not used now: choose the first row and press OK.")
            else:
                hint = _("OK on a site removes it.") + "\n" + _("The changes apply when you leave this window.")
        self["hint"].setText(hint)

    def enter(self):
        key = self["list"].key()
        if key == "#mode":
            self.mode = split.MODES[(split.MODES.index(self.mode) + 1) % 3]
            self.found = {}
            self.save()
        elif key:
            self.openCB(lambda yes: yes and self.remove(key), MessageBox, _("Remove %s from the list?") % key,
                        MessageBox.TYPE_YESNO)

    def save(self, index=0, hint=""):
        try:
            split.store(self.profile, self.mode, self.sites)
        except OSError as e:
            debug.error("sites", repr(e))
            hint = _("Unexpected error:\n%s") % e
        self.draw(index, hint)

    def remove(self, site):
        if site in self.sites:
            i = self.sites.index(site)
            self.sites.remove(site)
            self.save(i + 1)

    def add(self):
        self.openCB(self.typed, VirtualKeyBoard, title=_("Site, for example site.com"), text="")

    def typed(self, text=None):
        if not text:
            return
        new = splitdns.parse(text)
        if not new:
            return self.message(_("This is not a valid address: %s") % text, MessageBox.TYPE_ERROR, 6)
        self.include(new)

    def include(self, new):
        new = [s for s in new if s not in self.sites][:max(0, splitdns.MAX_SITES - len(self.sites))]
        if new and not self.sites and self.mode == "all":
            self.mode = "only"  # who adds the first site wants the list to work
        self.sites += new
        self.save(len(self.sites), _("Sites added: %d") % len(new))

    def files(self):
        if not self.busy:
            self["hint"].setText(_("Please wait..."))
            self.run(split.text_files, self.filesFound, self.failed)

    def failed(self, e):
        debug.error("sites", repr(e))
        self.draw(0, _("Unexpected error:\n%s") % e)

    def filesFound(self, found):
        if not found:
            return self.draw(0, _("No list found. Write the sites in a text file, one per line, and copy it to /tmp or USB."))
        self.draw()
        self.openCB(lambda c=None: c and self.include(c[1]), ChoiceBox, title=_("Load a file"),
                    list=[("%s (%d)" % (path, len(sites)), sites) for path, sites in found[:14]])

    def check(self):
        if not self.on or self.busy or not self.sites:
            return
        if (self.mode, self.sites) != self.before:
            return self.message(_("The changes apply when you leave this window."), timeout=6)
        self["hint"].setText(_("Please wait..."))
        self.run(split.check, self.checked, self.failed, self.sites[:60])

    def checked(self, rows):
        self.found = {s: (a, d) for s, a, d in rows}
        debug.log("check of the sites: %s" % rows)
        self.draw(0, _("Green: the site takes the right way."))

    def leave(self):
        self.close((self.mode, self.sites) != self.before)


def active_sites():
    """(mode, sites) of the VPN that is on."""
    name = engine.active().get("name")
    return split.load(engine.Profile(name)) if name and os.path.isdir(os.path.join(engine.PROFILES, name)) else ("all", [])
