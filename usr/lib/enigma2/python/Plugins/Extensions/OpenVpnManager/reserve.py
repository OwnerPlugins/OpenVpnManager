# -*- coding: utf-8 -*-
"""OpenVpnManager - another server of the same country when a VPN does not come back. No Enigma2 imports here."""
import random

from . import block, countries, engine, netinfo, servers
from .debug import log

TRIED = 8


def prepare(name):
    """In a thread, while the VPN works: the list of its provider, because later the internet may not answer."""
    p = engine.Profile(name)
    provider = servers.provider_of(p)
    if provider:
        servers.load(provider, "wireguard" if p.wireguard else "openvpn")


def choices(p):
    """[(key, address, protocol, server of the list or None)] of the same country."""
    code, out = countries.of_profile(p), []
    if not code:
        return out
    for x in engine.profiles():
        if x.name != p.name and x.server != p.server and countries.of_profile(x) == code and \
                not x.needs_login() and not x.needs_keypass() and (x.wireguard or engine.binary()):
            out.append((x.name, x.server, x.proto + (" WireGuard" if x.wireguard else ""), None))
    provider = servers.provider_of(p)
    if provider:
        try:
            rows = servers.usable(servers.load(provider, "wireguard" if p.wireguard else "openvpn"), p)
        except engine.VpnError:
            rows = []
        free = any(r["free"] for r in rows) and servers.is_free(rows, p)
        rows = [r for r in rows if countries.code_of(r["country"]) == code and (r["free"] or not free) and
                p.server not in (r["ip"], r["host"])]
        for r in random.sample(rows, min(TRIED, len(rows))):
            out.append(("#" + r["name"], r["ip"], p.proto + (" WireGuard" if p.wireguard else ""), r))
    return out


def move(name, dns, custom):
    """In a thread. Connects another server and returns the name of its VPN; the same name if nothing better was found."""
    p = engine.Profile(name)
    found = choices(p)
    if not found:
        return name
    if block.on():
        engine.restore_dns()
        known = block.allow([host for _k, host, _p, _r in found])  # measured outside the tunnel, the rest stays stopped
        found = [(k, known.get(host, host), proto, r) for k, host, proto, r in found]
    else:
        engine.disconnect(manual=False)  # the ping must not go through a tunnel that does not work
    ms = netinfo.ping_all([(k, host, proto) for k, host, proto, _r in found])
    good = sorted((t, k) for k, t in ms.items() if t is not None)
    if not good:
        log("reserve server: none of %d answers, back to the first one" % len(found))
        engine.connect(name, dns, custom, True)
        return name
    row = next(r for k, _h, _p, r in found if k == good[0][1])
    new = servers.create(p, servers.provider_of(p), row) if row else good[0][1]
    log("reserve server: %s instead of %s" % (new, name))
    engine.connect(new, dns, custom, True)
    return new


def fastest(names, dns, custom):
    """In a thread. Connects the VPN with the lowest ping. Returns (its name, {name: ping})."""
    before = engine.active().get("name")
    found = [(p.name, p.server, p.proto + (" WireGuard" if p.wireguard else "")) for p in map(engine.Profile, names)]
    if block.on():
        engine.restore_dns()
        known = block.allow([host for _k, host, _p in found])
        found = [(k, known.get(host, host), proto) for k, host, proto in found]
    else:
        engine.disconnect(manual=False)
    ms = netinfo.ping_all(found)
    good = sorted((t, k) for k, t in ms.items() if t is not None)
    log("the fastest of %d: %s" % (len(found), good[:1]))
    if not good:
        if before and engine.is_profile(before):
            engine.connect(before, dns, custom, True)
        raise engine.VpnError("server")
    engine.connect(good[0][1], dns, custom, block.on())
    return good[0][1], ms
