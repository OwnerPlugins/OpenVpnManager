# -*- coding: utf-8 -*-
"""OpenVpnManager - the VPNs of this box that are not ours, for example the one used to enter it from outside.

One that carries only its own network stays on together with ours: its server is reached on the normal line, as before.
One that takes all the traffic cannot. What decides is what the system really does with the packets, not the kind of VPN.
No Enigma2 imports here.
"""
import ipaddress
import os
import re
import shutil
import socket
import subprocess

from . import engine, netinfo, split, wireguard
from .debug import log

ACCEPTED = "/etc/enigma2/openvpnmanager/outside"  # "connect anyway", said once
SHARED = "/etc/enigma2/openvpnmanager/shared"  # "use the other one only to enter from outside", said once
HALVES = (("0.0.0.0", "128.0.0.0"), ("128.0.0.0", "128.0.0.0"))
_TUN = {}  # process of our OpenVPN: its interface
_KNOWN = {}  # name of a server: its last addresses


def _file():
    return engine._run("others.routes")


# ---------------------------------------------------------------- what there is
def _tun_of(pid):
    """The interface opened by a process: written in /proc, and in the log only for the first hours."""
    if pid not in _TUN:
        folder, found = "/proc/%s/fdinfo/" % pid, None
        try:
            for f in os.listdir(folder):
                found = found or re.search(r"^iff:\s*(\S+)", engine.read_text(folder + f, 2000), re.M)
        except OSError:
            pass
        name = found.group(1) if found else (re.findall(r"(?:TUN/TAP|DCO) device (\S+) opened", engine.log_text()) or [""])[-1]
        if not name:
            return ""
        _TUN.clear()
        _TUN[pid] = name
    return _TUN[pid]


def mine():
    """Our interfaces; None if ours is on but cannot be told from the others."""
    pid = engine.our_pid()
    if not pid:
        return [wireguard.IFACE]
    name = _tun_of(pid)
    return [wireguard.IFACE, name] if name else None


def tunnels():
    """The interfaces of the other VPNs."""
    own = mine()
    if own is None:
        return []  # better to say nothing than to take ours for another one
    try:
        return [d for d in sorted(os.listdir("/sys/class/net")) if d not in own and (
            netinfo.is_tunnel(d) or d.startswith(("tailscale", "zt")) or
            "DEVTYPE=wireguard" in engine.read_text("/sys/class/net/%s/uevent" % d))]
    except OSError:
        return []


def _configs():
    """The text of the configurations of the other OpenVPN processes."""
    out = []
    for pid in engine.other_pids():
        args = [a for a in engine._cmdline(pid)[1:] if a]
        text, folder, files = [], "", []
        for i, a in enumerate(args):
            if a.startswith("--"):
                values = []
                for v in args[i + 1:]:
                    if v.startswith("--"):
                        break
                    values.append(v)
                text.append(" ".join([a[2:]] + values))
                if a == "--config" and values:
                    files.append(values[0])
                elif a == "--cd" and values:
                    folder = values[0]
        if len(args) == 1 and not args[0].startswith("-"):
            files.append(args[0])
        for f in files:
            for base in (folder, "/proc/%s/cwd" % pid, "/etc/openvpn"):
                path = os.path.join(base, f)
                if os.path.isfile(path):
                    text.append(engine.read_text(path, engine.MAX_FILE))
                    break
        out.append("\n".join(text))
    return out


def _wg_peers():
    """[(interface, address of the server or "(none)")] of the other WireGuard interfaces."""
    if not wireguard.tool():
        return []
    try:
        out = subprocess.run([wireguard.tool(), "show", "all", "endpoints"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             timeout=5).stdout.decode("ascii", "replace")
    except (OSError, subprocess.SubprocessError):
        return []
    rows = [line.split("\t") for line in out.split("\n")]
    return [(r[0], r[2].rsplit(":", 1)[0]) for r in rows if len(r) > 2 and r[0] != wireguard.IFACE and
            os.path.isdir("/sys/class/net/" + r[0])]


# ---------------------------------------------------------------- can ours be on too?
def takes_all():
    """The interface of another VPN that carries all the traffic; empty if there is none."""
    there = tunnels()
    for dev, dest, _gw, mask in netinfo.routes():
        if dev in there and (dest, mask) in (("0.0.0.0", "0.0.0.0"),) + HALVES:
            return dev
    # the routes of "ip rule" (wg-quick, Tailscale) are seen only by asking the way of a packet
    return next((d for d in (netinfo.outgoing("1.1.1.1"), netinfo.outgoing("193.0.6.139")) if d in there), "")


def _option(name, text):
    return re.search(r"(?mi)^\s*%s\b" % name, text)


def conflict():
    """(can it be stopped by the plugin?, its name) of another VPN that takes all the traffic, or None."""
    dev = takes_all()
    texts = _configs()
    if dev:
        return bool(texts) or is_wireguard(dev), dev
    # still connecting: its configuration tells what it wants
    if any(_option("redirect-gateway", t) or re.search(r"(?mi)^\s*route\s+0\.0\.0\.0\b", t) for t in texts):
        return True, "OpenVPN"
    return None


def can_share():
    """Can its big routes be taken away, leaving it its own network? Not those hidden behind an "ip rule"."""
    dev = takes_all()
    if not dev:
        return True  # still connecting: when it is ready it finds our routes, and keeps only its network
    big = [(d, dest, mask) for d, dest, _gw, mask in netinfo.routes() if d == dev]
    return bool(wireguard.default_route()[0]) and (dev, "0.0.0.0", "0.0.0.0") not in big and any(
        (dest, mask) in HALVES for _d, dest, mask in big)


# ---------------------------------------------------------------- another WireGuard
WG_FOLDER = "/etc/wireguard/"


def is_wireguard(dev):
    return "DEVTYPE=wireguard" in engine.read_text("/sys/class/net/%s/uevent" % dev) or dev in [d for d, _end in _wg_peers()]


def same_key(profile, dev):
    """The same configuration started twice: the server answers now to one and now to the other, and neither works."""
    if not profile.wireguard or not is_wireguard(dev) or not wireguard.tool():
        return False
    try:
        key = subprocess.run([wireguard.tool(), "show", dev, "private-key"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             timeout=5).stdout.decode("ascii", "replace").strip()
        return bool(key) and key == wireguard.parse(engine.read_text(os.path.join(profile.dir, profile.conf))).get("PrivateKey")
    except (OSError, subprocess.SubprocessError, engine.VpnError):
        return False


def stop_wireguard(dev):
    """Turns it off as who started it would do. Its file gets another name, so it does not come back at the next boot: nothing
    is deleted. Returns the new name of the file, or an empty text."""
    path, quick = WG_FOLDER + dev + ".conf", shutil.which("wg-quick", path="/usr/bin:/usr/sbin:/bin:/sbin")
    if quick and os.path.isfile(path):
        try:
            subprocess.run([quick, "down", dev], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
        except (OSError, subprocess.SubprocessError):
            pass
    if os.path.isdir("/sys/class/net/" + dev):
        wireguard.ip("link", "del", "dev", dev)
    if os.path.isdir("/sys/class/net/" + dev):
        raise engine.VpnError("busy", dev)
    log("other VPN: %s turned off" % dev)
    if not os.path.isfile(path):
        return ""
    new, n = path + ".off", 1
    while os.path.exists(new):
        n += 1
        new = "%s.off%d" % (path, n)
    os.rename(path, new)
    log("other VPN: %s is now %s" % (path, new))
    return new


def share():
    engine.write_private(SHARED, "")


def _take():
    """The routes with which the other VPN takes the whole internet are put aside until ours is off."""
    there = tunnels()
    for dev, dest, gw, mask in netinfo.routes():
        if dev in there and (dest, mask) in HALVES:
            route = [dest + "/1"] + (["via", gw] if gw != "0.0.0.0" else []) + ["dev", dev]
            if wireguard.ip("route", "del", *route, quiet=True):
                line = "route add " + " ".join(route) + "\n"
                if line not in engine.read_text(_file(), 100000):
                    with open(_file(), "a") as f:
                        f.write(line)
                log("other VPN: %s only for its own network now" % dev)


def is_server():
    """Does the box wait for connections from outside? The answers to those would leave through our tunnel, and get lost."""
    for t in _configs():
        if not _option("remote", t) or _option("(?:mode\\s+)?server(?:-bridge)?", t):
            return True
    return any(end == "(none)" for _dev, end in _wg_peers())


def needs_answer(profile):
    return split.mode_of(profile) != "only" and not os.path.exists(ACCEPTED) and is_server()


def accept():
    engine.write_private(ACCEPTED, "")


def check(profile):
    """Before every connection, also those that start by themselves."""
    if split.mode_of(profile) != "only":
        found = conflict()
        if found:
            log("other VPN: %s takes all the traffic" % found[1])
        if found and not (os.path.exists(SHARED) and can_share() and not same_key(profile, found[1])):
            raise engine.VpnError("busy", found[1])
    if needs_answer(profile):
        raise engine.VpnError("outside")


# ---------------------------------------------------------------- living together
def _servers():
    """The public addresses of the servers of the other VPNs."""
    out = [end for _dev, end in _wg_peers() if engine.valid_ip(end)]
    for t in _configs():
        for host in list(dict.fromkeys(re.findall(r"(?mi)^\s*remote\s+(\S+)", t)))[:20]:
            if engine.valid_ip(host):
                out.append(host)
                continue
            try:
                _KNOWN[host] = sorted(set(x[4][0] for x in socket.getaddrinfo(host, None, socket.AF_INET)))
            except (OSError, UnicodeError):
                pass  # the last addresses are still good
            out += _KNOWN.get(host, [])
    return [a for a in dict.fromkeys(out) if _public(a)]


def _public(address):
    return ipaddress.ip_address(address).is_global


def _add(*route):
    if wireguard.ip("route", "add", *route, quiet=True):
        with open(_file(), "a") as f:
            f.write("route del " + " ".join(route) + "\n")
        return True
    return False


def keep(taking=False):
    """Before ours goes up and then every minute: they may start later, or change address."""
    there = tunnels()
    if not there and not engine.other_pids():
        return
    engine.private_dir(engine.RUN_DIR)
    if taking and os.path.exists(SHARED):
        _take()
    done = engine.read_text(_file(), 100000)
    gateway, dev = wireguard.default_route()
    for a in _servers() if gateway else ():
        # another address of the router or another router: the old route is of no use
        route = (a + "/32", "via", gateway, "dev", dev, "metric", "402")
        if " ".join(route) not in done and _add(*route):
            log("other VPN: its server stays on the normal line")
    own = [d for d in mine() or () if os.path.isdir("/sys/class/net/" + d)]
    if own and engine.carries_all():
        # the same private network on both sides: the DNS of our VPN must be the one of ours
        for a in engine.nameservers():
            if engine.valid_ip(a) and netinfo.outgoing(a) in there and _add(a + "/32", "dev", own[-1]):
                log("other VPN: the DNS %s goes into ours" % a)


def forget():
    for line in engine.read_text(_file(), 100000).split("\n"):
        if line:
            wireguard.ip(*line.split(), quiet=True)
    try:
        os.remove(_file())
    except OSError:
        pass
