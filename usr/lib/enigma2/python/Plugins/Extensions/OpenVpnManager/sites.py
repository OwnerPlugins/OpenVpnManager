# -*- coding: utf-8 -*-
"""OpenVpnManager - screen of the sites that use a VPN, or that do not."""
import os

from Components.Label import Label
from Screens.ChoiceBox import ChoiceBox
from Screens.MessageBox import MessageBox
from Screens.Screen import Screen
from Screens.VirtualKeyBoard import VirtualKeyBoard

from . import _, debug, engine, learn, netinfo, split, splitdns
from .ui import BaseScreen, Rows, P, T, box, divider, fit, frame, label, list_widget, C_GREEN, C_INFO, C_LIGHT, C_MUTED, \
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
        self.setupBase(_("Sites") + ": " + profile.name, (_("Back"), _("Add"), _("Save the list"), _("Check") if on else ""))
        self["list"], self["help"], self["hint"] = Rows(62, (28, 21)), Label(""), Label("")
        self.actions({"ok": self.enter, "green": self.add, "yellow": self.askName, "blue": self.check, "cancel": self.leave,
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
                                  "video.site.com.") + "\n\n" +
                             _("You do not know the sites of a video? GREEN, then Find them from a video. HELP explains every step."))
        on = learn.state()
        self["key_green"].setText(_("Sites found") if on else _("Add"))
        if not hint:
            if on:
                hint = _("The search is on: %d names so far. Start the video, then come back here and press GREEN.") % \
                    len(learn.names())
            elif not self.sites:
                hint = _("GREEN adds the sites: you type them, load them from a file or find them from a video.")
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
        if learn.state():
            return self.openCB(self.learned, FoundScreen, self.sites)
        self.openCB(self.addChosen, ChoiceBox, title=_("Add"), list=[
            (_("Type a site"), "type"), (_("Find them from a video"), "learn"), (_("Load a file"), "file")])

    def addChosen(self, choice=None):
        if choice:
            {"type": self.typeSite, "learn": self.askLearn, "file": self.files}[choice[1]]()

    def askLearn(self):
        self.openCB(lambda yes: yes and self.startLearn(), MessageBox,
                    _("For %d minutes the plugin writes down the sites asked by the box.\n\n"
                      "1. Press Yes and close the plugin\n2. Start the video, half a minute is enough\n"
                      "3. Come back to this window and press GREEN\n\n"
                      "If the video only works with the VPN, connect it first for all the traffic.\n\nStart now?") % learn.MINUTES, MessageBox.TYPE_YESNO)

    def startLearn(self):
        if not self.busy:
            self["hint"].setText(_("Please wait..."))
            self.run(learn.start, lambda _r: self.draw(), self.failed)

    def learned(self, new=None):
        if new:
            self.include(new)
        else:
            self.draw()

    # ------------------------------------------------------------ a list to share
    def askName(self):
        if not self.sites:
            return self.message(_("The list is empty."), timeout=5)
        self.openCB(self.saveList, VirtualKeyBoard, title=_("Name of the list, for example the name of the service"),
                    text=self.sites[0].split(".")[0])

    def saveList(self, name=None):
        if not name:
            return
        try:
            path = split.save_file(debug.folder(), name, self.sites)
        except OSError as e:
            return self.failed(e)
        self.draw(0, _("Saved in %s: you can share it. The others load it with GREEN.") % path)

    def typeSite(self):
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
            self.run(split.text_files, self.filesFound, self.failed, (debug.folder(),))

    def failed(self, e):
        debug.error("sites", repr(e))
        self.draw(0, _("The list of sites cannot work on this box:") + " " + e.detail if getattr(e, "code", "") == "split" else
                  _("Unexpected error:\n%s") % e)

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


class FoundScreen(BaseScreen):
    """The names asked by the box while the video was starting. Closes with the chosen sites."""
    page = "find"

    def __init__(self, session, have):
        self.skin = frame("OpenVpnManagerFound", (
            list_widget("list", 2, 94, 1140, 806) + divider(1142) +
            label("help", 1180, 112, 584, 560, 26, "#e6ddd4") + box(1180, 700, 584, 180, "#1b1608", "#7a6315") +
            label("hint", 1204, 710, 536, 160, 23, "#ffe08a", "#1b1608", 'valign="center" ')))
        Screen.__init__(self, session)
        self.have, self.marked, self.found = set(have), set(), []
        self.setupBase(_("Sites found"), (_("Back"), _("Add"), _("Refresh"), _("Stop")))
        self["list"], self["hint"] = Rows(76, (28, 20)), Label("")
        self["help"] = Label(
            _("OK marks a site, GREEN adds the marked ones to the list.") + "\n\n" +
            _("Mark the sites that belong to the video: the name of the service, and those with words like video, cdn, live or "
              "stream. The others are picons, EPG and updates of the box.") + "\n\n" +
            _("Example, a YouTube video: youtube.com, googlevideo.com and ytimg.com.") + "\n\n" +
            _("HELP explains every step."))
        self.actions({"ok": self.mark, "green": self.take, "yellow": self.look, "blue": self.stop, "cancel": self.close,
                      "red": self.close, "up": self["list"].up, "down": self["list"].down,
                      "left": self["list"].pageUp, "right": self["list"].pageDown})
        self.atStart(self.look)

    def look(self):
        self.found = [c for c in learn.candidates(learn.names()) if not splitdns.listed(c[0], self.have)]
        debug.log("sites of a video: %d names, %d sites, search %s" % (len(learn.names()), len(self.found),
                                                                       "on" if learn.state().get("base") else "over"))
        self.found.reverse()  # the last ones asked are those of the video
        self.draw(0)

    def draw(self, index=None):
        rows = []
        for site, names, times in self.found:
            shown = ", ".join(names[:4]) + (", ..." if len(names) > 4 else "")
            rows.append([site, P(30, 25, 26, "check_on" if site in self.marked else "check_off"),
                         T(80, 4, 860, 40, fit(site, 860, 28), 0, C_TEXT, C_WHITE),
                         T(80, 42, 1030, 28, fit(shown, 1030, 20), 1, C_MUTED, C_LIGHT),
                         T(950, 4, 160, 40, "x %d" % times, 1, C_MUTED, C_LIGHT, RIGHT)])
        self["list"].fill(rows, index)
        self["hint"].setText(_("Sites found: %d. The last ones are on top.") % len(rows) if rows else
                             _("Nothing yet. Close the plugin, start the video, then come back here."))

    def mark(self):
        site = self["list"].key()
        if site:
            self.marked ^= {site}
            self.draw()
            self["list"].down()

    def take(self):
        chosen = [c[0] for c in self.found if c[0] in self.marked]
        if chosen and not self.busy:
            self.run(learn.stop, lambda _r: self.close(chosen), lambda e: self.close(chosen))

    def stop(self):
        if not self.busy:
            self.run(learn.stop, lambda _r: self.close(), lambda e: self.close())


def active_sites():
    """(mode, sites) of the VPN that is on."""
    name = engine.active().get("name")
    return split.load(engine.Profile(name)) if name and os.path.isdir(os.path.join(engine.PROFILES, name)) else ("all", [])
