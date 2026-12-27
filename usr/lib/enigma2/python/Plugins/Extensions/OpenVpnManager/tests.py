# -*- coding: utf-8 -*-
"""OpenVpnManager - speed test with and without VPN, connection details, privacy test."""
import os
import time

from Components.Label import Label
from Components.Pixmap import Pixmap
from Components.ProgressBar import ProgressBar
from Screens.ChoiceBox import ChoiceBox
from Screens.MessageBox import MessageBox
from Screens.Screen import Screen

from . import _, debug, engine, netinfo, speed_engine, split
from .sites import active_sites
from .ui import BaseScreen, Rows, T, P, Timer, frame, list_widget, divider, box, label, picture, pix, fit, IMG, DOT, \
    RIGHT, BOTTOM, C_TEXT, C_MUTED, C_LIGHT, C_YELLOW, C_GREEN, C_ORANGE

SCALE = (0, 1, 5, 10, 25, 50, 100, 250, 500, 1000)  # same steps as the gauge image
STEPS = 40


def amount(n):
    for unit in ("B", "KB", "MB"):
        if n < 1024:
            return "%d %s" % (n, unit) if unit == "B" else "%.1f %s" % (n, unit)
        n /= 1024.0
    return "%.2f GB" % n


def duration(seconds):
    seconds = max(0, int(seconds))
    days, rest = divmod(seconds, 86400)
    clock = "%d:%02d:%02d" % (rest // 3600, rest % 3600 // 60, rest % 60)
    return _("%d d") % days + " " + clock if days else clock


def gauge_step(mbps):
    for i in range(1, len(SCALE)):
        if mbps <= SCALE[i]:
            part = (mbps - SCALE[i - 1]) / float(SCALE[i] - SCALE[i - 1])
            return int(round((i - 1 + part) / (len(SCALE) - 1) * STEPS))
    return STEPS


def speed(mbps):
    if mbps is None:
        return "-"
    return "%.2f" % mbps if mbps < 10 else "%.1f" % mbps if mbps < 100 else "%.0f" % mbps


# ================================================================ speed test
_JOBS = []


def speed_running():
    """A test is still working, maybe after its window was closed: it is about to put the VPN back."""
    return bool(_JOBS)


class SpeedJob(object):
    """The test, in its thread. It knows nothing about the window, which may be closed at any moment."""

    def __init__(self, server, vpn, dns, pings):
        self.server, self.vpn, self.dns, self.pings = server, vpn, dns, pings
        self.cancelled = False
        self.saved = []  # columns of the table already measured by this test
        self.seen = {}  # public address of the two tests of a comparison: {vpn on: address}
        self.live = {"dl": 0.0, "ul": 0.0, "active": None, "ping": None, "jitter": None, "server": "", "status": "", "mode": "",
                     "progress": 0, "dl_end": None, "ul_end": None}

    def work(self, compare):
        _JOBS.append(self)
        try:
            return self.compare() if compare else self.single()
        finally:
            _JOBS.remove(self)

    def stopped(self):
        return self.cancelled

    def measure(self, server, start=0, share=100, title=""):
        """One complete test, saved in the column of the connection in use."""
        s = self.live
        active = engine.active().get("name") if engine.carries_all() else None

        def step(text, p):
            s["status"], s["progress"] = title + text, start + share * p
        s.update(dl=0.0, ul=0.0, dl_end=None, ul_end=None, ping=None, jitter=None)
        out = {"dl": None, "ul": None, "ping": None, "jitter": None, "name": active,
               "server": speed_engine.server_label(server), "date": time.strftime("%d/%m %H:%M")}
        s["server"] = out["server"]
        s["mode"] = _("With VPN") if active else _("Without VPN")
        step(_("Measuring the ping..."), 0.05)
        p = speed_engine.measure_ping(server, 10, self.stopped)
        if p.ok:
            out["ping"], out["jitter"] = s["ping"], s["jitter"] = p.ping, p.jitter
        for kind, fn, text, base in (("dl", speed_engine.measure_download, _("Testing the download..."), 0.1),
                                     ("ul", speed_engine.measure_upload, _("Testing the upload..."), 0.55)):
            if self.cancelled:
                return None
            s["active"] = kind
            r = fn(server, stop=self.stopped, live=lambda v, k=kind: s.__setitem__(k, v),
                   progress=lambda f, t=text, b=base: step(t, b + 0.45 * f))
            debug.log("speed %s, vpn %s: %s" % (kind, active, r))
            out[kind] = r.mbps if r.ok else None
            s[kind] = out[kind] or 0.0
            s[kind + "_end"] = -1 if out[kind] is None else out[kind]
            s["active"] = None
        if self.cancelled:
            return None
        seen = netinfo.public_ip()  # the proof of where each test went out
        out["place"], self.seen[bool(active)] = seen.get("place", ""), seen.get("ip")
        out["same"] = bool(active and seen.get("ip") and self.seen.get(False) == seen["ip"])
        debug.log("speed, vpn %s: interface %s, seen from %s" % (active, netinfo.outgoing(), seen.get("country", "")))
        data = netinfo.load(netinfo.SPEED_FILE)
        data["vpn" if active else "line"] = out
        netinfo.save(netinfo.SPEED_FILE, data)
        self.saved.append("vpn" if active else "line")
        return out

    def pick(self, compare=False):
        if self.server:
            return self.server
        self.live["status"] = _("Looking for the closest server...")
        if not compare:  # the server of the other column, if it was measured today: the two tests can be compared
            other = netinfo.load(netinfo.SPEED_FILE).get("line" if engine.carries_all() else "vpn") or {}
            if str(other.get("date")).startswith(time.strftime("%d/%m ")):
                for server in speed_engine.SERVERS:
                    if speed_engine.server_label(server) == other.get("server") and speed_engine.measure_ping(
                            server, 3, self.stopped).ok:
                        return server
        best, self.pings = speed_engine.pick_server(stop=self.stopped)
        if not best and not self.cancelled:
            raise ValueError(_("No test server answers: check the internet connection."))
        return best

    def single(self):
        server = self.pick()
        return None if self.cancelled else self.measure(server)

    def switch(self, on):
        """Turns the VPN on or off and waits until the change is effective."""
        if not on:
            self.live["status"] = _("Disconnecting the VPN...")
            engine.disconnect()
            end = time.time() + 12
            while netinfo.is_tunnel(netinfo.outgoing()) and time.time() < end and not self.cancelled:
                time.sleep(0.3)
            time.sleep(1.5)
            return
        self.live["status"] = _("Connecting the VPN...")
        engine.connect(self.vpn, *self.dns)
        monitor, end = engine.Monitor(), time.time() + 45
        while time.time() < end:
            state = monitor.poll()["state"]
            if state == "connected":
                time.sleep(1.5)
                return
            if state == "failed" or self.cancelled:
                break
            time.sleep(0.3)
        if not self.cancelled:
            raise ValueError(_("The VPN did not connect: the comparison was not completed."))

    def compare(self):
        was = engine.active().get("name") if engine.running() else None
        try:
            if was:
                self.switch(False)
            dev = netinfo.outgoing()
            debug.log("comparison, line without VPN: the traffic uses %s" % dev)
            if netinfo.is_tunnel(dev) and not self.cancelled:
                raise ValueError(_("The traffic still goes through a VPN (%s): the line cannot be measured.") % dev)
            server = self.pick(True)
            result = None if self.cancelled else self.measure(server, 0, 50, _("Without VPN") + DOT)
            if self.cancelled:
                return None
            self.switch(True)
            return None if self.cancelled else (self.measure(server, 50, 50, _("With VPN") + DOT) or result)
        finally:
            now = engine.active().get("name") if engine.running() else None
            if was and now != was:
                engine.connect(was, *self.dns)
            elif not was and now:
                engine.disconnect()


class SpeedScreen(BaseScreen):
    page = "tests"
    TABLE = ("dl", "ul", "ping", "jitter", "place", "server", "date")

    def __init__(self, session, vpn=None, dns=("vpn", ())):
        """vpn: name of the profile used by the comparison; dns: mode and servers of the settings."""
        content = label("server", 40, 96, 1080, 40, 26, "#f2efec", extra='halign="center" valign="center" ')
        for i, kind in enumerate(("dl", "ul")):
            x = 60 + i * 540
            content += (
                '<ePixmap position="%d,150" size="480,352" pixmap="%s/gauge_bg.png" alphatest="blend" scale="1" zPosition="2" />'
                '<widget name="%s_gauge" position="%d,150" size="480,352" alphatest="blend" scale="1" zPosition="3" />'
                % (x, IMG, kind, x) +
                label(kind + "_value", x + 90, 276, 300, 84, 68, "#ffffff", extra='halign="center" valign="center" ') +
                label(kind + "_unit", x + 90, 362, 300, 34, 22, "#b0a8a0", extra='halign="center" valign="center" ') +
                label(kind + "_label", x, 500, 480, 44, 30, "#29b6f6" if kind == "dl" else "#c77dff",
                      extra='halign="center" valign="center" '))
        content += (
            label("ping", 60, 560, 480, 44, 28, extra='halign="center" valign="center" ') +
            label("jitter", 600, 560, 480, 44, 28, extra='halign="center" valign="center" ') +
            '<widget name="progress" position="160,626" size="820,10" zPosition="3" foregroundColor="#5fd38a" '
            'backgroundColor="#45403c" />' +
            label("status", 40, 650, 1080, 44, 26, "#ffe08a", extra='halign="center" valign="center" ') +
            label("verdict", 60, 710, 1040, 170, 26, "#e6ddd4", extra='halign="center" ') + divider(1142) +
            label("tabhead", 1180, 100, 584, 34, 22, "#ffcc00") + box(1180, 146, 584, 470))
        for c, x, w in (("k", 1200, 180), ("a", 1380, 180), ("b", 1564, 180)):
            align = "" if c == "k" else 'halign="right" '
            content += label("t%s_head" % c, x, 160, w, 60, 20, "#b0a8a0", "#121213", align + 'valign="center" ')
            for i, key in enumerate(self.TABLE):
                content += label("t%s_%s" % (c, key), x, 222 + i * 55, w, 54, 24 if i < 4 else 17,
                                 "#b0a8a0" if c == "k" else "#f2efec", "#121213", align + 'valign="center" ')
        content += (box(1180, 640, 584, 242, "#1b1608", "#7a6315") +
                    label("hint", 1204, 650, 536, 222, 24, "#ffe08a", "#1b1608", 'valign="center" '))
        self.skin = frame("OpenVpnManagerSpeed", content)
        Screen.__init__(self, session)
        self.setupBase(_("Speed test"), (_("Back"), _("Start"), _("Server"), _("Compare")))
        self.vpn, self.dns = vpn, dns
        for kind, title in (("dl", _("DOWNLOAD")), ("ul", _("UPLOAD"))):
            self[kind + "_gauge"] = Pixmap()
            self[kind + "_value"], self[kind + "_unit"], self[kind + "_label"] = Label("-"), Label("Mbps"), Label(title)
        for n in ("server", "ping", "jitter", "status", "verdict", "hint"):
            self[n] = Label("")
        self["progress"] = ProgressBar()
        self["tabhead"] = Label(_("COMPARISON"))
        heads = {"dl": "Download", "ul": "Upload", "ping": "Ping", "jitter": "Jitter", "server": _("Server"), "place": _("Place"),
                 "date": _("Date")}
        self["tk_head"], self["ta_head"], self["tb_head"] = Label("Mbps / ms"), Label(_("Without VPN")), \
            Label(_("With VPN"))
        for key in self.TABLE:
            self["tk_" + key], self["ta_" + key], self["tb_" + key] = Label(heads[key]), Label(""), Label("")
        self.server, self.pings = None, {}
        self.running = False
        self.fresh()
        self.frames = {}
        self.timer = Timer(self.guard(self.animate))
        self.actions({"ok": self.startStop, "green": self.startStop, "yellow": self.chooseServer,
                      "blue": self.askCompare, "cancel": self.leave, "red": self.leave})
        self.atStart(self.ready)
        self.onClose.append(self.timer.stop)

    def fresh(self):
        # the thread writes into job.live, the timer of the GUI reads it
        self.job = SpeedJob(self.server, self.vpn, self.dns, self.pings)
        self.drawn = {"dl": 0.0, "ul": 0.0}
        self.pending = set()  # columns being measured: their old numbers are not shown

    def ready(self):
        self["progress"].setRange((0, 100))
        self["progress"].setValue(0)
        for kind in ("dl", "ul"):
            self.drawGauge(kind, 0)
        self["status"].setText(_("Press GREEN to start the test"))
        self["server"].setText(_("Server: %s") % _("automatic, the closest one"))
        self["ping"].setText("Ping: -")
        self["jitter"].setText("Jitter: -")
        self.drawTable()

    # ------------------------------------------------------------ drawing
    def drawGauge(self, kind, mbps):
        n = gauge_step(mbps)
        if self.frames.get(kind) != n:
            self.frames[kind] = n
            self[kind + "_gauge"].instance.setPixmap(pix("gauge_%s_%02d" % (kind, n)))

    def animate(self):
        s = self.job.live
        if self.pending.intersection(self.job.saved):
            self.pending.difference_update(self.job.saved)
            self.drawTable()
        for kind in ("dl", "ul"):
            target = s[kind]
            self.drawn[kind] += (target - self.drawn[kind]) * 0.35
            if abs(target - self.drawn[kind]) < 0.05:
                self.drawn[kind] = target
            self.drawGauge(kind, self.drawn[kind])
            if s[kind + "_end"] is not None:
                self[kind + "_value"].setText(speed(s[kind + "_end"]) if s[kind + "_end"] >= 0 else "-")
            elif s["active"] == kind:
                self[kind + "_value"].setText(speed(self.drawn[kind]))
            else:
                self[kind + "_value"].setText("-")
        if s["server"]:
            self["server"].setText(fit(s["mode"].upper() + DOT + _("Server: %s") % s["server"], 1080, 26))
        self["ping"].setText("Ping: -" if s["ping"] is None else "Ping: %.0f ms" % s["ping"])
        self["jitter"].setText("Jitter: -" if s["jitter"] is None else "Jitter: %.1f ms" % s["jitter"])
        self["status"].setText(s["status"])
        self["progress"].setValue(int(s["progress"]))

    def drawTable(self):
        data = netinfo.load(netinfo.SPEED_FILE)
        for c, key in (("a", "line"), ("b", "vpn")):
            if key in self.pending:
                for f in self.TABLE:
                    self["t%s_%s" % (c, f)].setText("...")
                continue
            r = data.get(key) or {}
            for f in ("dl", "ul"):
                self["t%s_%s" % (c, f)].setText(speed(r.get(f)))
            for f in ("ping", "jitter"):
                self["t%s_%s" % (c, f)].setText("-" if r.get(f) is None else "%.0f" % r[f])
            self["t%s_server" % c].setText(fit((r.get("server") or "-").split(" (")[0], 178, 17))
            self["t%s_place" % c].setText(fit(" ".join(reversed((r.get("place") or "-").rsplit(", ", 1))), 178, 17))
            self["t%s_date" % c].setText(r.get("date") or "-")
        a, b = data.get("line") or {}, data.get("vpn") or {}
        if self.pending:
            text = _("Please wait...")
        elif a.get("dl") and b.get("dl") and a.get("server") != b.get("server"):
            text = _("The two tests used different servers, so they cannot be compared. BLUE repeats both on the same server.")
        elif b.get("same"):
            text = _("Both tests came out from the same public address: the traffic does not go through this VPN.")
        elif a.get("dl") and b.get("dl"):
            text = _("With the VPN you keep %d%% of the download speed of your line.") % min(100, round(
                100.0 * b["dl"] / a["dl"]))
            if b.get("name"):
                text = b["name"] + "\n" + text
        else:
            text = _("BLUE: measures the line without VPN and then with the VPN, and shows the difference.")
        self["hint"].setText(text)

    def verdict(self, r):
        dl = r.get("dl")
        if dl is None:
            return _("The test did not work: try another server (YELLOW).")
        lines = [_("Excellent: enough for 4K streaming.") if dl >= 25 else
                 _("Good: enough for Full HD, 4K may stop.") if dl >= 10 else
                 _("Enough for HD, Full HD may stop.") if dl >= 5 else _("Slow: only SD streaming.")]
        if (r.get("jitter") or 0) > 30:
            lines.append(_("The delay changes a lot: live channels may freeze."))
        elif (r.get("ping") or 0) > 100:
            lines.append(_("High ping: changing channel may be slow."))
        return "\n".join(lines)

    # ------------------------------------------------------------ keys
    def startStop(self):
        if self.running:
            self.job.cancelled = True
            self.job.live["status"] = _("Stopping...")
        else:
            self.begin(False)

    def begin(self, compare):
        self.running = True
        self.fresh()
        self.pending = {"line", "vpn"} if compare else {"vpn" if engine.carries_all() else "line"}
        self.drawTable()
        self["verdict"].setText("")
        for k, t in (("green", _("Stop")), ("yellow", ""), ("blue", "")):
            self["key_" + k].setText(t)
        self.timer.start(100)
        self.run(self.job.work, self.done, self.broken, compare)

    def ended(self):
        self.running = False
        self.pending = set()  # a stopped test leaves the old numbers
        self.pings = self.job.pings
        self.timer.stop()
        self.animate()
        for k, t in (("green", _("Start")), ("yellow", _("Server")), ("blue", _("Compare"))):
            self["key_" + k].setText(t)
        self.drawTable()

    def done(self, result):
        self.job.live["status"] = _("Test stopped") if self.job.cancelled else _("Test completed")
        self.job.live["progress"] = 0 if self.job.cancelled else 100
        self.ended()
        if result and not self.job.cancelled:
            self["verdict"].setText(self.verdict(result))

    def broken(self, e):
        debug.error("speed test", repr(e))
        self.job.live["status"] = _("Test stopped")
        self.ended()
        self["verdict"].setText("%s" % e)

    def chooseServer(self):
        if self.running:
            return
        rows = [(_("automatic, the closest one"), None)]
        for s in speed_engine.SERVERS:
            name = speed_engine.server_label(s)
            r = self.pings.get(name)
            rows.append((name + (DOT + ("%.0f ms" % r.ping if r.ok else _("does not answer")) if r else ""), s))

        def chosen(c):
            if c:
                self.server = c[1]
                self["server"].setText(_("Server: %s") % c[0])
        self.openCB(chosen, ChoiceBox, title=_("Server of the speed test"), list=rows)

    def askCompare(self):
        if self.running:
            return
        if not self.vpn:
            return self.message(_("First choose a VPN that is ready to connect."), timeout=6)
        if split.mode_of(engine.Profile(self.vpn)) == "only":
            return self.message(_("This VPN carries only the sites of its list: the speed test always measures your normal line."),
                                timeout=8)
        self.openCB(lambda yes: yes and self.begin(True), MessageBox,
                    _("The speed is measured twice: without VPN and with %s.\n"
                      "During the first test the traffic uses your normal line, outside the VPN. Continue?") % self.vpn,
                    MessageBox.TYPE_YESNO)

    def leave(self):
        self.job.cancelled = True  # the thread stops by itself and puts the VPN back as it was
        self.close()


# ================================================================ details
class DetailsScreen(BaseScreen):
    page = "tests"

    def __init__(self, session, state_text):
        self.skin = frame("OpenVpnManagerDetails", (
            list_widget("left", 2, 88, 896, 812) + divider(899) + list_widget("right", 902, 88, 896, 812)))
        Screen.__init__(self, session)
        self.setupBase(_("Connection details"), (_("Back"), _("Refresh"), _("Privacy test"), _("Save to file")))
        self.state_text = state_text
        self["left"], self["right"] = Rows(40, (23, 18)), Rows(40, (23, 18))
        self.monitor, self.old, self.public = engine.Monitor(), None, None
        self.rows = ([], [])
        self.timer = Timer(self.guard(self.draw))
        self.actions({"ok": self.close, "cancel": self.close, "red": self.close, "green": self.refresh,
                      "yellow": lambda: self.session.open(PrivacyScreen), "blue": self.saveFile})
        self.atStart(self.begin)
        self.onClose.append(self.timer.stop)

    def begin(self):
        for n in ("left", "right"):
            self[n].selectionEnabled(0)
        self.refresh()
        self.timer.start(2000)

    def refresh(self):
        if self.busy:
            return
        self.public = None
        self.draw()

        def got(info):
            self.public = info
            self.draw()
        self.run(netinfo.public_ip, got, lambda e: got({}))

    def collect(self):
        s = self.monitor.poll()
        on = s["state"] == "connected"
        t = netinfo.tunnel() if s["name"] else {}
        lan = netinfo.lan()
        p = self.public
        now = (time.time(), s["rx"], s["tx"])
        rate = "-"
        if on and self.old and now[0] > self.old[0] and now[1] >= self.old[1]:
            dt = now[0] - self.old[0]
            rate = "%s/s / %s/s" % (amount((now[1] - self.old[1]) / dt), amount((now[2] - self.old[2]) / dt))
        self.old = now if on else None
        out = [("#", _("VPN CONNECTION")), (_("State"), self.state_text(s["state"]))]
        if s["name"]:
            try:
                profile = engine.Profile(s["name"])
                host, proto = profile.server, profile.proto
            except (engine.VpnError, OSError):
                host = proto = ""
            traffic = "" if not on else _("through the VPN") if t.get("all_traffic") else _("outside the VPN")
            out += [(_("Name"), s["name"]), (_("Server"), host), (_("Server address"), t.get("server_ip")),
                    (_("Protocol"), proto), (_("Connected for"), duration(time.time() - s["since"]) if on else ""),
                    (_("Received / sent"), "%s / %s" % (amount(s["rx"]), amount(s["tx"])) if on else ""),
                    (_("Speed now"), rate if on else ""),
                    ("#", _("TUNNEL")), (_("Internet traffic"), traffic), (_("VPN address"), t.get("ip")),
                    (_("Subnet mask"), t.get("mask")), (_("Gateway"), t.get("gateway")),
                    (_("Interface"), t.get("dev")), ("MTU", t.get("mtu")), (_("Encryption"), t.get("cipher")),
                    (_("Program"), t.get("engine")) if t.get("engine") else ("TLS", " ".join(x for x in (t.get("tls"), t.get("tls_cipher")) if x)),
                    (_("Server certificate"), ", ".join(x for x in (t.get("server_cn"), t.get("certificate")) if x)),
                    (_("DNS of the VPN"), t.get("dns"))]
        wait = "..." if p is None else None

        def pub(key):
            return wait or p.get(key)
        ver = engine.version() if engine.binary() else None
        right = [("#", _("SEEN FROM THE INTERNET")), (_("Public address"), pub("ip")), (_("Name"), pub("host")),
                 (_("Place"), pub("place")), (_("Region"), pub("region")),
                 (_("Provider"), wait or " ".join(x for x in (p.get("asn"), p.get("org")) if x)),
                 (_("Time zone"), pub("timezone")),
                 ("#", _("HOME NETWORK")), (_("Local address"), lan.get("ip")), (_("Subnet mask"), lan.get("mask")),
                 (_("Gateway"), lan.get("gateway")), (_("Interface"), lan.get("name")), ("MAC", lan.get("mac")),
                 (_("Link"), lan.get("speed")), (_("DNS in use"), ", ".join(engine.nameservers())),
                 ("IPv6", _("active outside the VPN") if netinfo.ipv6_outside() else _("inside the VPN") if netinfo.outgoing6() else _("not active")),
                 ("#", _("BOX")), (_("Image"), netinfo.image()),
                 ("OpenVPN", ".".join(map(str, ver)) if ver else _("not installed"))]
        return out, right

    def draw(self):
        self.rows = self.collect()
        for n, rows in zip(("left", "right"), self.rows):
            out = []
            for i, (k, v) in enumerate(rows):
                if k == "#":
                    out.append([i, T(30, 0, 840, 36, v, 1, C_YELLOW, C_YELLOW, BOTTOM)])
                    continue
                color = C_ORANGE if v in (_("outside the VPN"), _("active outside the VPN")) else \
                    C_GREEN if v in (_("Connected"), _("through the VPN")) else C_TEXT
                out.append([i, T(30, 0, 300, 40, fit(k, 300, 23), 0, C_MUTED, C_MUTED),
                            T(330, 0, 540, 40, fit(v or "-", 540, 23), 0, color, color, RIGHT)])
            self[n].fill(out)

    def saveFile(self):
        text = "\n".join(("\n== %s ==" % v) if k == "#" else "%s: %s" % (k, v or "-") for side in self.rows
                         for k, v in side)
        path = os.path.join(debug.folder(), "openvpnmanager_details.txt")
        with open(path, "w") as f:
            f.write("OpenVpnManager %s\n%s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), text))
        self.message(_("Saved in %s\nIt contains your real addresses: do not publish it.") % path)


# ================================================================ privacy
class PrivacyScreen(BaseScreen):
    page = "tests"

    def __init__(self, session):
        self.skin = frame("OpenVpnManagerPrivacy", (
            list_widget("list", 2, 94, 1100, 806) + divider(1102) + picture("icon", 1140, 112, 56) +
            label("result", 1216, 104, 548, 76, 28, extra='valign="center" ') +
            label("dnshead", 1140, 206, 624, 34, 22, "#ffcc00") + label("dns", 1140, 250, 624, 470, 22, "#ddd6cf") +
            box(1140, 746, 624, 136, "#1b1608", "#7a6315") +
            label("hint", 1164, 756, 576, 116, 22, "#ffe08a", "#1b1608", 'valign="center" ')))
        Screen.__init__(self, session)
        self.setupBase(_("Privacy test"), (_("Back"), _("Repeat"), "", ""))
        self["list"] = Rows(130, (28, 21))
        self["icon"] = Pixmap()
        self["result"], self["dns"] = Label(""), Label("")
        self["dnshead"] = Label(_("DNS SERVERS THAT ANSWER FOR YOU"))
        self["hint"] = Label(_("The DNS test uses the public service bash.ws, the address comes from ipinfo.io."))
        self.actions({"ok": self.start, "green": self.start, "cancel": self.close, "red": self.close,
                      "up": self["list"].up, "down": self["list"].down,
                      "left": self["list"].pageUp, "right": self["list"].pageDown})
        self.atStart(self.start)

    def start(self):
        if self.busy:
            return
        self["list"].selectionEnabled(0)
        self["result"].setText(_("Please wait..."))
        self["icon"].instance.setPixmap(pix("shield_connecting"))
        if engine.running() and not engine.carries_all():
            self["dnshead"].setText("")
            self["hint"].setText(_("Only the sites of the list use this VPN: here you see which way each one takes."))
            return self.run(split.check, self.showSites, self.failed, active_sites()[1][:60])
        self.run(netinfo.privacy, self.show_result, self.failed)

    def failed(self, e):
        debug.error("privacy test", repr(e))
        self["result"].setText(_("Test stopped"))
        self["icon"].instance.setPixmap(pix("shield_failed"))

    @staticmethod
    def explain(key, ok):
        """(title, explanation) of a check."""
        unknown = _("Cannot tell: disconnect the VPN once, repeat the test, then connect and test again.")
        return {
            "vpn": (_("VPN connected"), _("The tunnel is active.") if ok else
                    _("The VPN is off: sites and provider see your normal line.")),
            "ip": (_("Hidden address"), _("Sites see the address of the VPN and not yours.") if ok else
                   unknown if ok is None else _("Sites see the address of your line.")),
            "route": (_("Traffic in the tunnel"), _("All the internet traffic goes through the VPN.") if ok else
                      _("The internet traffic does not go through the VPN.")),
            "dns": (_("Protected DNS"), _("Your internet provider does not see the names of the sites you open.")
                    if ok else unknown if ok is None else
                    _("Your internet provider can see the names of the sites you open. Settings > DNS servers.")),
            "ipv6": ("IPv6", _("No IPv6 address outside the VPN.") if ok else
                     _("An IPv6 address is active outside the VPN: turn IPv6 off in the network settings.")),
        }[key]

    def showSites(self, found):
        rows, good = [], True
        for site, address, dev in found:
            inside = netinfo.is_tunnel(dev)
            good &= inside
            rows.append([site, P(30, 34, 56, "shield_connected" if inside else "shield_failed"),
                         T(110, 12, 600, 42, fit(site, 600, 28)),
                         T(720, 12, 350, 42, fit(address, 350, 21), 1, C_MUTED, C_LIGHT, RIGHT),
                         T(110, 56, 960, 30, _("It goes through the VPN.") if inside else _("no address") if not address else
                           _("It uses your normal line."), 1, C_MUTED, C_LIGHT)])
        self["list"].selectionEnabled(1)
        self["list"].fill(rows, 0)
        self["icon"].instance.setPixmap(pix("shield_connected" if good else "shield_failed"))
        self["result"].setText(_("All the sites use the VPN") if good else _("Some sites do not use the VPN"))
        self["dns"].setText("")

    def show_result(self, r):
        rows = []
        for key, ok, detail in r["checks"]:
            title, text = self.explain(key, ok)
            icon = "shield_connected" if ok else "shield_connecting" if ok is None else "shield_failed"
            lines = self.two(text, 940)
            row = [key, P(30, 34, 56, icon), T(110, 12, 600, 42, title),
                   T(720, 12, 350, 42, fit(detail, 350, 21), 1, C_MUTED, C_LIGHT, RIGHT)]
            row += [T(110, 56 + 30 * i, 960, 30, t, 1, C_MUTED, C_LIGHT) for i, t in enumerate(lines)]
            rows.append(row)
        self["list"].fill(rows, 0)
        states = [ok for _k, ok, _d in r["checks"]]
        good = all(states)
        bad = False in states
        self["icon"].instance.setPixmap(pix("shield_failed" if bad else "shield_connected" if good else
                                            "shield_connecting"))
        self["result"].setText(_("Everything is protected") if good else _("Some data is visible") if bad else
                               _("No problem found, but a check is missing"))
        self["dns"].setText("\n\n".join("%s\n%s" % (s["ip"], fit(", ".join(x for x in (s["org"], s["country"]) if x), 624,
                                                               22)) for s in r["servers"][:6]) or
                            _("The DNS test did not answer."))

    @staticmethod
    def two(text, width):
        """The explanation on two rows at most."""
        rows, row = [], ""
        for word in (text.split(" ") if " " in text else list(text)):
            sep = " " if " " in text and row else ""
            if row and fit(row + sep + word, width, 21) != row + sep + word:
                rows.append(row)
                row, sep = "", ""
            row += sep + word
        rows.append(row)
        return rows if len(rows) < 3 else [rows[0], fit(" ".join(rows[1:]), width, 21)]
