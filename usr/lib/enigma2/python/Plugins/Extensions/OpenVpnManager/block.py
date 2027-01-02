# -*- coding: utf-8 -*-
"""OpenVpnManager - stops the internet when a VPN drops, so nothing goes out without protection.

Two routes with a high metric lead nowhere: as long as the tunnel is there its own routes win; the moment it disappears these
are already in place. The home network and the way to the VPN server stay open. No iptables. No Enigma2 imports here.
"""
import os
import re
import socket

from . import engine, wireguard
from .debug import log

METRIC = "500"


def _file():
    return engine._run("block.routes")


def on():
    return os.path.exists(_file())


def _add(family, *route):
    done = wireguard.ip(*(family + ("route", "add") + route), quiet=True)
    if done:
        with open(_file(), "a") as f:
            f.write(" ".join(family + ("route", "del") + route) + "\n")
    return done


def in_tunnel(address):
    from . import netinfo
    return netinfo.is_tunnel(netinfo.outgoing(address))


def allow(hosts):
    """The servers of the VPN are reached outside the tunnel, or it could never come back. Returns {name: address}."""
    gateway, dev = wireguard.default_route()
    names, first = [], {}
    if gateway and on() and not all(engine.valid_ip(h) for h in hosts):
        # only for these questions the DNS servers of the normal line are open
        # (not the ones of a working VPN: they answer only inside the tunnel)
        names = [n + "/32" for n in engine.nameservers() if engine.valid_ip(n) and not n.startswith("127.") and not in_tunnel(n)]
        for n in names:
            wireguard.ip("route", "add", n, "via", gateway, "dev", dev, "metric", "401", quiet=True)
    try:
        for h in hosts:
            _open(h, gateway, dev, first)
    finally:
        for n in names:
            wireguard.ip("route", "del", n, "via", gateway, "dev", dev, "metric", "401", quiet=True)
    return first


def _open(h, gateway, dev, first):
    if h:
        try:
            found = [h] if engine.valid_ip(h) else [] if wireguard.valid6(h) else sorted(set(
                x[4][0] for x in socket.getaddrinfo(h, None, socket.AF_INET)))
        except (OSError, UnicodeError):
            found = []
        if not found:
            _open6(h, first)
            return
        first[h] = found[0]
        for a in found if gateway else ():
            _add((), a + "/32", "via", gateway, "dev", dev, "metric", "400")


def _open6(h, first):
    """A server that has only an IPv6 address."""
    try:
        a = h if wireguard.valid6(h) else socket.getaddrinfo(h, None, socket.AF_INET6)[0][4][0]
    except (OSError, IndexError, UnicodeError):
        return
    gateway, dev = wireguard.default_route6()
    if gateway:
        first[h] = a
        _add(("-6",), a + "/128", "via", gateway, "dev", dev, "metric", "400")


def pin(text, addresses):
    """The names of the servers become addresses: while everything is stopped the names cannot be asked again."""
    for name, address in addresses.items():
        for key, new in ((r"remote\s+", address), (r"Endpoint\s*=\s*", wireguard.bracket(address))):
            text = re.sub(r"(?mi)^(\s*%s)%s(?=[\s:]|$)" % (key, re.escape(name)), r"\g<1>" + new, text)
    return text


def start(server):
    """In a thread, when the VPN is connected. Meanwhile it may be turned off: one change at a time."""
    with engine.one_change():
        name = engine.active().get("name")
        if not on() and name and engine.running() and engine.Profile(name).server == server:
            _start(server)


def _start(server):
    engine.write_private(_file(), "")
    allow([server])
    for half in ("0.0.0.0/1", "128.0.0.0/1"):
        # "unreachable" answers at once; into "lo" the programs would wait, and the television with them
        if not _add((), "unreachable", half, "metric", METRIC):
            _add((), half, "dev", "lo", "metric", METRIC)
    for half in ("::/1", "8000::/1"):  # the ones of the tunnel, when it carries IPv6, have a better metric
        if not _add(("-6",), "unreachable", half, "metric", "4096"):
            _add(("-6",), half, "dev", "lo", "metric", "4096")
    log("block: on")


# ---------------------------------------------------------------- a VPN without IPv6, in a house that has it
def _file6():
    return engine._run("ipv6.routes")


def on6():
    return os.path.exists(_file6())


def wanted6():
    """Without this the sites with IPv6 would be opened outside the VPN. If the tunnel carries IPv6, its own routes come first."""
    return bool(wireguard.default_route6()[0])


def start6():
    with engine.one_change():
        if on6() or not engine.active().get("name") or not engine.running():
            return
        undo = []
        server = re.findall(r"link remote: \[AF_INET6\](\S+):\d+", engine.log_text(2000000)) if engine.active().get("kind") != "wireguard" else []
        gateway, dev = wireguard.default_route6()
        todo = [(server[-1] + "/128", "via", gateway, "dev", dev, "metric", "399")] if server and gateway else []
        for route in todo + [("unreachable", half, "metric", "4095") for half in ("::/1", "8000::/1")]:
            undo.append(" ".join(("-6", "route", "del") + route))
            engine.write_private(_file6(), "\n".join(undo))  # before: whatever happens, it can be undone
            wireguard.ip("-6", "route", "add", *route, quiet=True)
        log("IPv6 outside the VPN: closed")


def stop6():
    if on6():
        _undo(_file6())
        log("IPv6 outside the VPN: as before")


def _undo(path):
    for line in engine.read_text(path, 100000).split("\n"):
        if line:
            wireguard.ip(*line.split(), quiet=True)
    try:
        os.remove(path)
    except OSError:
        pass


def stop():
    if not on():
        return
    _undo(_file())
    log("block: off")
