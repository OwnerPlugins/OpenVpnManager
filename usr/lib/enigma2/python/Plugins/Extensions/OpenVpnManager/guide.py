# -*- coding: utf-8 -*-
"""OpenVpnManager - the guide: HELP opens it at the page of the current screen."""
from Components.Label import Label
from Screens.Screen import Screen

from . import _
from .learn import MINUTES
from .ui import BaseScreen, Rows, T, frame, label, list_widget, divider, C_TEXT, C_WHITE


def pages():
    """[(key, title, [paragraphs])]"""
    return [
        ("start", _("Getting started"), [
            _("A VPN sends the internet traffic of this box through an encrypted tunnel to the server you choose. "
              "OpenVpnManager works with OpenVPN (.ovpn or .conf) and WireGuard (.conf) configurations, the files given by "
              "your VPN provider or your router."),
            _("1. Copy your files to /tmp or to a USB stick: .ovpn with its certificates, WireGuard .conf, or the zip of "
              "the provider."),
            _("2. Open the Import card (key 2, or CH+): the files are found by themselves. Mark the ones you want and press "
              "GREEN."),
            _("3. If asked, type the username and password. With many providers they are NOT those of the website: "
              "look for \"OpenVPN\" or \"manual setup\" in your account."),
            _("4. Choose the VPN and press OK. When the shield is green you are connected."),
        ]),
        ("home", _("Main screen"), [
            _("Left: your VPNs. Right: the connection, with the address the internet sees and its country."),
            _("OK / GREEN: connect or disconnect the highlighted VPN. If another one is active it is closed first."),
            _("The cards on top: CH+ / CH- or the keys 1 - 4. My VPNs, Import, Tests, Settings."),
            _("Key 0: measures the ping and connects the fastest VPN, among the favourites if you have at least two. BLUE marks a favourite: "
              "it stays on top of the list, with a star."),
            _("Pause: BLUE on the connected VPN. After the minutes you choose it comes back by itself."),
            _("YELLOW: ping of the servers. BLUE: other servers, sites, login, rename and delete the highlighted VPN, logs."),
            _("EXIT: closes this window, the VPN stays connected."),
            _("INFO: version, updates and how to support the project."),
            _("Colours of the shield: green connected, yellow connecting, red error, grey off."),
        ]),
        ("import", _("Importing"), [
            _("The search covers /tmp, USB, hard disk, /media/hdd/vpn and /etc/openvpn. BLUE: choose another folder."),
            _("From the phone or the PC: the first row of the Import card. Scan the code on TV with the phone, or write the address in the "
              "browser of the PC. Choose the files, paste username and password and send. The page works only in your home network "
              "and only while its window is open on TV."),
            _("OK marks a file, YELLOW marks them all, GREEN imports. With nothing marked, GREEN imports the "
              "highlighted one."),
            _("WireGuard needs only its .conf file: no username and password, the key is inside."),
            _("Certificates and keys must be in the same folder as the .ovpn file, or in the same zip."),
            _("To import the login too, add a text file named login.txt: username on the first line, password on the "
              "second."),
            _("Everything is copied inside the box, readable by the system only: then you can remove the USB stick "
              "and delete the originals."),
            _("For your safety, commands inside the configurations are removed: a file from the internet cannot run "
              "programs on the box."),
        ]),
        ("servers", _("Other servers"), [
            _("A file of the provider is good for one server. To have others: BLUE on the VPN, then Choose another server."),
            _("Choose the country, then the server: the fastest is on top. A new VPN is added, with the same login or key, "
              "and the old one stays."),
            _("It works with CyberGhost, Proton, NordVPN, Surfshark, Mullvad and IVPN. For the others, download another file "
              "from the website and import it."),
            _("NordVPN: import the WireGuard file of your account, or open Import, From the phone or the PC, and paste an access token: "
              "the plugin adds the closest server by itself."),
            _("With a free Proton account only the free servers are shown: its key does not open the others."),
            _("The lists come from the public project gluetun-servers on GitHub and are updated once a week."),
        ]),
        ("sites", _("Sites"), [
            _("You can choose what goes through a VPN: everything, only some sites, or everything except some sites."),
            _("BLUE on the VPN, then Sites that use this VPN. GREEN adds the sites, OK on the first row changes the choice."),
            _("Longer lists: write them in a text file, one site per line, and copy it to /tmp or USB. YELLOW saves your list in the "
              "same way, to share it."),
            _("With only some sites, channels and everything else keep the full speed of your line. If the VPN drops, those "
              "sites stop: they never use your normal line."),
            _("BLUE checks which way each site takes. A streaming service often uses several sites: if a video does not start, one "
              "is missing from the list."),
            _("Apps that do not use the DNS of the box ignore the list."),
        ]),
        ("find", _("Find the sites"), [
            _("A video on the internet uses several sites, and only a part of their names is known. The plugin finds them for you: for "
              "%d minutes it writes down every site asked by the box.") % MINUTES,
            _("1. If the video only works with the VPN, connect it first, for all the traffic."),
            _("2. BLUE on the VPN, Sites that use this VPN, GREEN, Find them from a video, Yes."),
            _("3. Close the plugin and start the video now. If it was already open, close it and open it again: the sites are asked only "
              "at the start. Half a minute is enough."),
            _("4. Go back to the same window and press GREEN. The last sites asked are on top: OK marks the right ones, GREEN adds them."),
            _("Which ones? The name of the service, and those with words like video, cdn, live or stream. Example, a YouTube video: "
              "youtube.com, googlevideo.com and ytimg.com."),
            _("Which ones not? Picons, EPG, weather, updates of the box: they were only asked in the same minutes."),
            _("5. Leave the window: the VPN connects again with the new list. Try the video. If it does not start one site is missing: do "
              "the search again."),
            _("6. When it works, YELLOW saves the list in a text file: share it, so the others do not have to search."),
            _("It does not work with satellite channels and with films on the disk: they do not use the internet."),
        ]),
        ("channels", _("Channels"), [
            _("An internet channel can turn a VPN on by itself: open the channel, then BLUE on the VPN, Channels that turn on this VPN, "
              "and GREEN."),
            _("You can choose only that channel or all those of the same server. When you leave the channel, the VPN goes off or the one "
              "you had before comes back."),
            _("A whole bouquet is fine too: the channels you add to it later are included."),
            _("The opposite: BLUE, Channels without VPN. While you watch one of these channels the VPN is off, for the whole box, then it "
              "comes back."),
        ]),
        ("settings", _("Settings"), [
            _("Connect at startup: when the box starts, the last VPN used connects by itself."),
            _("DNS servers: \"From the VPN\" is the safest choice. \"Custom\" uses the two addresses you type. \"Do "
              "not change\" keeps those of your network, and your internet provider can see which sites you open."),
            _("Show public address: asks ipinfo.io (or ip-api.com) which address the internet sees. Turn it off if "
              "you do not want this request."),
            _("Changes to the DNS apply from the next connection."),
            _("Restart the streaming: when the VPN connects or disconnects, an internet channel being watched starts "
              "again by itself, with the new address."),
            _("Stop the internet if the VPN drops: nothing goes out on your normal line until the VPN comes back. The home network keeps "
              "working. To open the internet again: BLUE, first row, or disconnect the VPN."),
            _("VPN at set hours") + ": " + _("The VPN turns on and off by itself at these hours. LEFT / RIGHT: 15 minutes, OK: list of the hours. If you turn it off "
              "by hand it stays off until the next time; if it was already on, it stays on at the end."),
            _("Turn off the VPN in standby: it goes off when the box goes to standby and comes back when you turn the box on. During "
              "recordings it stays on, and it is ready a minute before a timer. In standby the box uses your normal line."),
            _("Notices on screen: while you watch TV, tells you if the VPN drops and when it comes back."),
            _("Debug log: writes everything the plugin and OpenVPN do. Turn it on only to look for a problem. Usernames "
              "and passwords are never written."),
            _("Log folder: where logs and reports are saved. If the drive is missing, /tmp is used."),
        ]),
        ("backup", _("Backup"), [
            _("Settings, Save everything on USB: VPNs, logins, sites, channels and settings go in one file. After a new image, install the "
              "plugin and choose Put a backup back."),
            _("The file contains your passwords and keys: keep it for yourself and never publish it."),
        ]),
        ("tests", _("Tests and details"), [
            _("Speed test: GREEN measures download, upload and ping. BLUE compares the line without VPN and with the "
              "VPN, then puts everything back as it was."),
            _("Connection details: public and local address, tunnel, encryption, certificates, DNS and traffic, updated "
              "every 2 seconds."),
            _("Privacy test: checks the address seen by the sites, the path of the traffic, the DNS servers and IPv6. The "
              "first time do it once without VPN: this is how the plugin learns to recognize your provider."),
            _("Ping: when possible it is measured with a real OpenVPN packet. No number means that the server does not "
              "answer to tests, but it may work."),
        ]),
        ("remote", _("Remote access"), [
            _("Another VPN, used only to enter this box from outside, stays on together with the one of the plugin. If it takes all the "
              "traffic the two cannot be on together. Make the first test from home."),
            _("It works with OpenVPN and with WireGuard, in every mode of the sites. The server of the other VPN is always reached on your "
              "normal line: it can start later, start again, or stay on when the VPN of the plugin has dropped and the internet is stopped."),
            _("If the other VPN takes all the traffic, the plugin asks what to do. The first choice is for who enters from outside: both stay "
              "on, the other one carries only its own network and the internet goes into the VPN of the plugin."),
            _("If this box is itself a VPN server, the answers to who is outside may get lost in the VPN of the plugin: it asks for "
              "confirmation, once. With \"Only these sites\" there is no problem."),
            _("To test it use the phone on mobile data, not on the Wi-Fi of your home."),
        ]),
        ("problems", _("Problems"), [
            _("Login rejected: check username and password (BLUE), capital letters included, and that the "
              "subscription is active."),
            _("Server not reachable: try another server, or a TCP configuration instead of UDP."),
            _("WireGuard does not answer: the key may have expired or the server may have changed. Download a new file from "
              "your provider. Some networks block it: try OpenVPN with TCP."),
            _("Server name not found: the box has no internet or its DNS does not answer. Disconnect and check the "
              "network."),
            _("Certificate not valid: check the date and time of the box, then download the files again from the "
              "provider."),
            _("IPv6: with WireGuard it goes into the VPN when your configuration has an IPv6 address and all the traffic uses the VPN. A server "
              "with only an IPv6 address needs IPv6 on your line too."),
            _("IPv6 in the VPN: only for WireGuard. With \"No\" the VPN uses IPv6 only if your line has it, so nothing goes out "
              "unprotected. Choose \"Yes\" to have it also when your line does not. It applies from the next connection."),
            _("Connected but slow: choose a closer server. Encryption is heavy for older boxes."),
            _("Channels or cards do not work with the VPN on: the provider of the service may block VPN addresses. "
              "Disconnect and try again."),
            _("Tests > Logs and report: BLUE prepares a file without addresses and names, to ask for help on the forum."),
        ]),
    ]


def markdown():
    out = ["# OpenVpnManager", ""]
    for _key, title, rows in pages():
        out += ["## " + title, ""]
        for r in rows:
            out += [r, ""]
    return "\n".join(out)


def text_rows(text, room):
    """Rows needed by a paragraph (a careful estimate: Chinese characters count double)."""
    return max(1, -(-sum(1.95 if ord(c) >= 0x2e80 else 1 for c in text) // room))


def sheets(rows, room=74, height=19):
    """The paragraphs of a topic divided into sheets that fit the window."""
    out, used = [[]], 0
    for text in rows:
        need = text_rows(text, room) + (1 if out[-1] else 0)
        if out[-1] and used + need > height:
            out.append([])
            used, need = 0, need - 1
        out[-1].append(text)
        used += need
    return ["\n\n".join(x) for x in out]


class GuideScreen(BaseScreen):
    """Plain Labels and sheets: ScrollLabel stayed empty on openATV 8."""

    def __init__(self, session, page="start"):
        self.skin = frame("OpenVpnManagerGuide", (
            list_widget("list", 2, 94, 520, 806) + divider(522) +
            label("text", 560, 106, 1200, 740, 28, "#e6ddd4") +
            label("sheet", 560, 852, 1200, 40, 22, "#b0a8a0", extra='halign="right" valign="center" ')))
        Screen.__init__(self, session)
        self.setupBase(_("Guide"), (_("Back"), "", "", ""))
        self["headright"].setText(_("UP / DOWN: topic   LEFT / RIGHT: scroll"))
        self.topics = pages()
        self.first = [p[0] for p in self.topics].index(page)
        self.sheets, self.sheet, self.topic = [""], 0, None
        self["list"] = Rows(72, (28,))
        self["text"], self["sheet"] = Label(""), Label("")
        self.actions({"ok": self.close, "cancel": self.close, "red": self.close,
                      "up": lambda: self.move(-1), "down": lambda: self.move(1),
                      "left": lambda: self.turn(-1), "right": lambda: self.turn(1),
                      "info": self.close, "displayHelp": self.close})
        self.atStart(self.draw)

    def draw(self):
        self["list"].fill([[k, T(36, 0, 470, 72, t, 0, C_TEXT, C_WHITE)] for k, t, _rows in self.topics], self.first)
        self.show_topic(self.first)

    def move(self, step):
        n = self.topic + step
        if 0 <= n < len(self.topics):
            self["list"].moveToIndex(n)
            self.show_topic(n)

    def show_topic(self, n):
        self.topic = n
        self.sheets, self.sheet = sheets(self.topics[n][2]), 0
        self.turn(0)

    def turn(self, step):
        self.sheet = max(0, min(len(self.sheets) - 1, self.sheet + step))
        self["text"].setText(self.sheets[self.sheet])
        self["sheet"].setText("<  %d / %d  >" % (self.sheet + 1, len(self.sheets)) if len(self.sheets) > 1 else "")
