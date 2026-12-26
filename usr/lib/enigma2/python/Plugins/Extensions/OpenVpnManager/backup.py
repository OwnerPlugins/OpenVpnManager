# -*- coding: utf-8 -*-
"""OpenVpnManager - copy of the VPNs, sites, channels and settings in one file, for a new image or another box.
No Enigma2 imports here.
"""
import json
import os
import re
import time
import zipfile

from . import __version__, engine, wireguard
from .debug import log

NAME = "OpenVpnManager-%s.backup"  # not .zip: the import would look for configurations inside
CHANNELS = "channels.json"
MAX_SIZE = 30 * 1024 * 1024


def make(folder, settings):
    """In a thread. Returns the path of the new file."""
    path = os.path.join(folder, NAME % time.strftime("%Y%m%d"))
    tmp = path + ".new"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("settings.json", json.dumps({"version": __version__, "settings": settings}))
        base = os.path.dirname(engine.PROFILES)
        if os.path.isfile(os.path.join(base, CHANNELS)):
            z.write(os.path.join(base, CHANNELS), CHANNELS)
        for p in engine.profiles():
            for n in sorted(os.listdir(p.dir)):
                if os.path.isfile(os.path.join(p.dir, n)):
                    z.write(os.path.join(p.dir, n), "profiles/%s/%s" % (p.name, n))
    try:
        os.chmod(tmp, 0o600)
    except OSError:
        pass  # USB sticks do not have permissions
    os.replace(tmp, path)
    log("backup: %d VPNs" % len(engine.profiles()))
    return path


def find(places=()):
    """In a thread. The backups where the configurations are looked for, the newest first."""
    out = {}
    for place in tuple(places) + engine.SCAN:
        root = os.path.realpath(place)
        try:
            names = os.listdir(root)
        except OSError:
            continue
        for n in names:
            if n.startswith("OpenVpnManager") and n.endswith(".backup"):
                full = os.path.join(root, n)
                out[full] = os.path.getmtime(full)
    return sorted(out, key=lambda x: out[x], reverse=True)


def safe_config(text):
    """An OpenVPN configuration runs as root: whoever wrote the file, commands and paths outside its folder are left out."""
    lines = []
    for kind, name, value in engine.walk(text):
        if kind == "raw":
            lines.append(value)
        elif kind == "inline":
            lines += ["<%s>" % name, value, "</%s>" % name]
        elif name in engine.DROP or name in engine.FILES and "/" in value:
            continue
        else:
            lines.append(("%s %s" % (name, value)).rstrip())
    return "\n".join(lines) + "\n"


def restore(path):
    """In a thread. VPNs with the same name are replaced, the others stay. Returns (how many VPNs, settings)."""
    done = {}
    try:
        with zipfile.ZipFile(path) as z:
            infos = z.infolist()
            if sum(i.file_size for i in infos) > MAX_SIZE or "settings.json" not in z.namelist():
                raise ValueError("not a backup")
            settings = json.loads(z.read("settings.json").decode("utf-8")).get("settings", {})
            files = {}
            for i in infos:
                m = re.match(r"^profiles/([^/]+)/([^/]+)$", i.filename)
                if m and engine.safe_name(m.group(1)) == m.group(1) and engine.safe_name(m.group(2)) == m.group(2):
                    files.setdefault(m.group(1), {})[m.group(2)] = z.read(i)
            channels = z.read(CHANNELS) if CHANNELS in z.namelist() else None
    except (zipfile.BadZipFile, ValueError, KeyError, AttributeError, RuntimeError) as e:
        log("backup: %r" % e)
        raise engine.VpnError("broken", os.path.basename(path))
    for name, content in files.items():
        try:
            if wireguard.CONF in content:
                text = engine.to_text(content[wireguard.CONF])
                content[wireguard.CONF] = wireguard.dump(wireguard.parse(text))
                folder = engine.new_folder(name, engine.CONF)
            elif engine.CONF in content:
                content[engine.CONF] = safe_config(engine.to_text(content[engine.CONF]))
                folder = engine.new_folder(name, wireguard.CONF)
            else:
                continue
        except engine.VpnError as e:
            log("backup, one VPN skipped: %s" % e.code)
            continue
        for n, data in content.items():
            engine.write_private(os.path.join(folder, n), data)
        done[name] = True
    if channels:
        try:
            rules = [r for r in json.loads(channels.decode("utf-8")) if r.get("key") and r.get("vpn")]
            engine.private_dir(os.path.dirname(engine.PROFILES))
            engine.write_private(os.path.join(os.path.dirname(engine.PROFILES), CHANNELS), json.dumps(rules))
        except (ValueError, AttributeError):
            pass
    log("backup: %d VPNs put back" % len(done))
    return len(done), settings if isinstance(settings, dict) else {}
