# -*- coding: utf-8 -*-
"""OpenVpnManager - finds the sites of a video: for some minutes the names asked by the box are written down.

If the service of the list of sites is on, it is told to write them; otherwise it is started only for this, without any
effect on the traffic. The names stay in the memory of the box and are deleted at the end. No Enigma2 imports here.
"""
import json
import os
import shutil
import socket
import time

from . import engine, split, splitdns
from .debug import log

MINUTES = 10
PROOF = ".openvpnmanager.test"  # a name that does not exist: shows that the questions of the box arrive here
# many different services share these: here the whole name is needed, the last part alone would take too much
SHARED = frozenset("""akamaized.net akamaihd.net akamai.net akamaiedge.net edgekey.net edgesuite.net akadns.net cloudfront.net
amazonaws.com fastly.net fastlylb.net cloudflare.com cloudflare.net cloudflarestorage.com googleapis.com gstatic.com google.com
googleusercontent.com azureedge.net azurefd.net windows.net azurewebsites.net llnwd.net lldns.net cdn77.org
b-cdn.net bunnycdn.com hwcdn.net footprint.net edgecastcdn.net systemcdn.net github.io githubusercontent.com herokuapp.com
microsoft.com live.com apple.com icloud.com brightcove.com brightcove.net jwpcdn.com jwplatform.com""".split())
SECOND = frozenset("co com org net gov edu ac gob gouv go or ne".split())  # co.uk, com.au


def _file():
    return engine._run("learn.json")


def state():
    """{"base": folder, "since": time} while it is on; base is empty when only the names are left; otherwise {}."""
    try:
        return json.loads(engine.read_text(_file()) or "{}")
    except ValueError:
        return {}


def start():
    """In a thread."""
    stop()
    base = engine.private_dir(engine.RUN_DIR)
    if not (split.pid() and engine.active().get("split")):
        home = [s for s in engine.nameservers() if engine.valid_ip(s) and s != splitdns.LISTEN]
        if not home:
            home = [engine.wireguard.default_route()[0]]
        if not home[0]:
            raise engine.VpnError("network")
        base = engine.private_dir(os.path.join(engine.RUN_DIR, "learn"))
        engine.write_private(os.path.join(base, "split.log"), "")
        engine.write_private(os.path.join(base, "split.json"), json.dumps({
            "id": time.time(), "mode": "learn", "sites": [], "home": home, "gateway": "", "dev": "", "resolv": ""}))
        engine.write_private(os.path.join(base, "split.learn"), "")
        try:
            split.launch(base)
        except engine.VpnError:
            shutil.rmtree(base, ignore_errors=True)
            raise
        engine.write_private(os.path.join(base, "resolv.old"), engine.read_text(engine.RESOLV))
        if os.path.exists(engine.RESOLV + ".openvpnmanager"):  # a VPN has already written its own
            with open(engine.RESOLV, "w") as f:
                f.write(splitdns.resolv_text(home))
        else:
            engine.write_dns([splitdns.LISTEN] + home[:2])
    else:
        for n in ("split.names", "split.learn"):
            engine.write_private(os.path.join(base, n), "")
    engine.write_private(_file(), json.dumps({"base": base, "since": time.time()}))
    found = arrives(base)
    if not found and base == engine.RUN_DIR:
        split.restart()
        found = arrives(base)
    log("sites of a video: started in %s, DNS %s, names arrive: %s" % (base, ", ".join(engine.nameservers()), found))
    if not found:
        detail = "DNS " + ", ".join(engine.nameservers())
        stop()
        raise engine.VpnError("split", detail)


def arrives(base):
    name = "n%d%s" % (int(time.time() * 1000), PROOF)
    try:
        socket.getaddrinfo(name, 80, socket.AF_INET)
    except (OSError, UnicodeError):
        pass
    return name in engine.read_text(os.path.join(base, "split.names"), 500000)


def _kept():
    return engine._run("learn.names")


def stop(keep=False):
    """The normal DNS comes back. keep: the names already found stay (time over, change of the VPN)."""
    s = state()
    if not s or keep and not s["base"]:
        return
    base = s["base"]
    if keep:
        engine.write_private(_kept(), engine.read_text(os.path.join(base, "split.names"), 500000))
        engine.write_private(_file(), json.dumps({"base": "", "since": s["since"]}))
    else:
        for path in (_file(), _kept()):
            try:
                os.remove(path)
            except OSError:
                pass
    if not base:
        return
    if base == engine.RUN_DIR:
        for n in ("split.learn", "split.names"):
            try:
                os.remove(os.path.join(base, n))
            except OSError:
                pass
    else:
        if splitdns.LISTEN in engine.nameservers():
            if engine.running():
                with open(engine.RESOLV, "w") as f:
                    f.write(engine.read_text(os.path.join(base, "resolv.old")))
            else:
                engine.restore_dns()
        split.kill(base)
        shutil.rmtree(base, ignore_errors=True)
    log("sites of a video: stopped")


def expired():
    """True once, when the time is over."""
    s = state()
    return bool(s.get("base")) and not 0 <= time.time() - s["since"] < MINUTES * 60


def names():
    """[(name, times)] in the order in which the box asked for them."""
    s, out = state(), {}
    if not s:
        return []
    path = os.path.join(s["base"], "split.names") if s["base"] else _kept()
    for line in engine.read_text(path, 500000).split("\n"):
        if line and not line.endswith(PROOF):
            out[line] = out.get(line, 0) + 1
    return list(out.items())


def site_of(name):
    """What to write in the list for a name: news.site.com -> site.com, but x.akamaized.net stays whole."""
    parts = name.split(".")
    n = 3 if len(parts) > 2 and len(parts[-1]) == 2 and parts[-2] in SECOND else 2
    short = ".".join(parts[-n:])
    return name if short in SHARED else short


def candidates(rows):
    """[(site, [names], times)]"""
    out = {}
    for name, times in rows:
        site = splitdns.clean(site_of(name))
        if site:
            c = out.setdefault(site, [[], 0])
            c[0].append(name)
            c[1] += times
    return [(site, found, times) for site, (found, times) in out.items()]
