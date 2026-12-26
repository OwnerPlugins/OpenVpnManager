# -*- coding: utf-8 -*-
"""OpenVpnManager - which sites use a VPN: the list kept with each VPN, start and stop of the service (splitdns.py).
No Enigma2 imports here.
"""
import json
import os
import shutil
import socket
import subprocess
import threading
import time

from . import __build__, __version__, engine, splitdns
from .debug import log

FILE = "sites.json"  # in the folder of the VPN
MODES = ("all", "only", "except")
_LOCK = threading.RLock()  # the watcher and a screen may start the service in the same moment


def load(profile):
    """(mode, sites) of a VPN."""
    try:
        d = json.loads(engine.read_text(os.path.join(profile.dir, FILE)) or "{}")
        mode, sites = d.get("mode"), [s for s in d.get("sites", []) if splitdns.clean(s) == s]
    except (ValueError, AttributeError, TypeError):
        mode, sites = "all", []
    return (mode if mode in MODES else "all"), sites


def store(profile, mode, sites):
    engine.write_private(os.path.join(profile.dir, FILE), json.dumps({"mode": mode, "sites": sites}))


def mode_of(profile):
    """The mode really used: an empty list means the whole traffic."""
    mode, sites = load(profile)
    return mode if sites else "all"


def save_file(folder, name, sites):
    """A list to share: the same text file that can be loaded. Returns its path."""
    path = os.path.join(folder, engine.safe_name(name) + ".txt")
    with open(path, "w") as f:
        f.write("# %s - OpenVpnManager\n%s\n" % (name, "\n".join(sites)))
    return path


def text_files(places=()):
    """[(path, sites)] of the text files with a list, where the configurations are looked for."""
    out, done = [], set()
    for place in tuple(places) + engine.SCAN:
        root = os.path.realpath(place)
        if root in done or not os.path.isdir(root):
            continue
        done.add(root)
        for n in sorted(os.listdir(root))[:3000]:
            path = os.path.join(root, n)
            try:
                if n.lower().endswith((".txt", ".list")) and os.path.isfile(path) and os.path.getsize(path) < 200000:
                    text = engine.read_text(path, 200000)
                    sites = splitdns.parse(text)
                    lines = [x for x in text.split("\n") if x.strip() and not x.strip().startswith("#")]
                    if sites and sum(bool(splitdns.parse(x)) for x in lines) * 2 > len(lines):  # not a log or a letter
                        out.append((path, sites))
            except OSError:
                pass
    return out


# ---------------------------------------------------------------- the service
def pid(base=None):
    p = engine.read_text(os.path.join(base or engine.RUN_DIR, "split.pid"), 32).strip()
    return int(p) if p.isdigit() and any(x.endswith("splitdns.py") for x in engine._cmdline(p)) else None


def kill(base=None):
    p = pid(base)
    if p:
        engine._stop([p])
        engine.wireguard.reap(p)


def stamp():
    return "%s %s" % (__version__, __build__)


def restart():
    """The VPN stays on; the routes of the sites are written again by the new service."""
    with _LOCK:
        kill()
        launch()


def launch(base=None):
    base = base or engine.RUN_DIR
    ready = os.path.join(base, "split.ready")
    python = shutil.which("python3", path="/usr/bin:/usr/local/bin:/bin") or shutil.which("python", path="/usr/bin:/bin")
    if not python:
        raise engine.VpnError("split", "python3")
    try:
        os.remove(ready)
    except OSError:
        pass
    p = subprocess.Popen([python, "-I", os.path.join(engine.PLUGIN_DIR, "splitdns.py"), base],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True,
                         start_new_session=True)
    engine.write_private(os.path.join(base, "split.pid"), str(p.pid))
    engine.write_private(os.path.join(base, "split.version"), stamp())
    end = time.time() + 15
    while time.time() < end and not os.path.exists(ready):
        if p.poll() is not None:
            break
        time.sleep(0.1)
    if not os.path.exists(ready):
        detail = engine.read_text(os.path.join(base, "split.log")).strip().split("\n")[-1]
        engine._stop([p.pid])
        engine.wireguard.reap(p.pid)
        raise engine.VpnError("split", detail.split("ERROR: ")[-1][:120])
    return p.pid


def start(profile, dns, servers):
    """Before the VPN: the service waits for the tunnel. Returns the mode, "all" when there is nothing to do."""
    mode, sites = load(profile)
    if mode == "all" or not sites:
        return "all"
    gateway, dev = engine.wireguard.default_route()
    if not gateway:
        raise engine.VpnError("network")
    home = [s for s in engine.nameservers() if engine.valid_ip(s) and s != splitdns.LISTEN] or [gateway]
    ends = []
    try:
        ends = sorted(set(x[4][0] for x in socket.getaddrinfo(profile.server, None, socket.AF_INET)))
    except (OSError, UnicodeError):
        pass  # the VPN itself will tell
    engine.write_private(engine._run("split.log"), "")
    engine.write_private(engine._run("split.home"), " ".join(home[:2]))
    engine.write_private(engine._run("split.json"), json.dumps({
        "id": time.time(), "mode": mode, "sites": sites, "home": home, "keep": dns == "keep", "gateway": gateway, "dev": dev,
        "server": profile.server, "ends": ends, "resolv": engine.RESOLV}))
    try:
        launch()
    except engine.VpnError:
        stop()
        raise
    log("sites: %s, %d in the list" % (mode, len(sites)))
    return mode


def tunnel_ready(dev, dns):
    """WireGuard is up (for OpenVPN dns.sh does the same)."""
    engine.write_private(engine._run("split.up"), "dev %s\n" % dev + "".join("dns %s\n" % s for s in dns))
    engine.write_dns([splitdns.LISTEN] + engine.read_text(engine._run("split.home")).split())


def stop():
    try:
        os.remove(engine._run("split.json"))
    except OSError:
        pass
    kill()
    for line in dict.fromkeys(engine.read_text(engine._run("split.routes"), 1000000).split("\n")):
        if line and os.path.isdir("/sys/class/net/" + line.split()[-1]):  # with the interface its routes are gone too
            engine.wireguard.ip("route", "del", *line.split(), quiet=True)
    for n in ("split.routes", "split.up", "split.home", "split.pid", "split.ready", "split.version"):
        try:
            os.remove(engine._run(n))
        except OSError:
            pass


def ensure():
    """Every few seconds, from the watcher: the service must live as long as the VPN. The one of an older version, left on
    while the plugin was updated, is replaced."""
    with _LOCK:
        _ensure()


def _ensure():
    if os.path.exists(engine._run("split.json")) and engine.active().get("split") and engine.running():
        p = engine.read_text(engine._run("split.pid"), 32).strip()
        if p and not pid():
            engine.wireguard.reap(int(p))
            log("sites: the service had stopped, started again")
            launch()
        elif p and engine.read_text(engine._run("split.version"), 100) != stamp():
            log("sites: the service was of another version, started again")
            restart()


def check(sites):
    """In a thread: [(site, address, interface used now)]. The question goes the same way as those of the box."""
    from . import netinfo
    out = []
    for s in sites:
        address = s.split("/")[0] if splitdns.is_net(s) else ""
        for name in () if address else (s, "www." + s):
            try:
                address = socket.getaddrinfo(name, 443, socket.AF_INET, socket.SOCK_STREAM)[0][4][0]
                break
            except (OSError, UnicodeError):
                continue
        out.append((s, address, netinfo.outgoing(address) if address else ""))
    return out
