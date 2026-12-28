# -*- coding: utf-8 -*-
"""OpenVpnManager - debug log, in the folder chosen in the settings. Errors are always written.
Usernames and passwords never reach this file; report() also hides addresses and names."""
import os
import re
import threading
import time
import traceback

NAME = "openvpnmanager_debug.log"
REPORT = "openvpnmanager_report.txt"
MAX_SIZE = 1024 * 1024
state = {"on": False, "folder": "/tmp"}
_lock = threading.Lock()


def setup(on, folder):
    state["on"], state["folder"] = bool(on), folder or "/tmp"


def folder():
    """The chosen folder, or /tmp when the drive is not there (or is read-only)."""
    f = state["folder"]
    return f if os.path.isdir(f) and os.access(f, os.W_OK) else "/tmp"


def path():
    return os.path.join(folder(), NAME)


def clean(text):
    text = re.sub(r"(auth-token(?:-user)?)[ ,]+[^ ,'\"]+", r"\1 ***", text)
    return re.sub(r"(?i)(password|passwd)(\s*[=:]\s*)\S+", r"\1\2***", text)


def _write(text):
    print("[OpenVpnManager] %s" % text)
    try:
        with _lock:
            p = path()
            if os.path.exists(p) and os.path.getsize(p) > MAX_SIZE:
                os.replace(p, p + ".old")
            with open(p, "a") as f:
                f.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), clean(text)))
    except OSError:
        pass


def log(text):
    if state["on"]:
        _write(text)


def error(where, text=None):
    """Always written. Returns the last line, to show it on screen."""
    text = (text or traceback.format_exc()).strip()
    _write("ERROR in %s\n%s" % (where, text))
    return text.split("\n")[-1]


def tail(p, limit=60000):
    try:
        with open(p, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - limit))
            return f.read().decode("utf-8", "replace").strip()
    except OSError:
        return ""


def _private(ip):
    p = [int(x) for x in ip.split(".")]
    return p[0] in (0, 10, 127, 255) or p[:2] == [192, 168] or (p[0] == 172 and 16 <= p[1] < 32)


def mask(text, words=()):
    """Hides public addresses and the given names (server, username, VPN name)."""
    for w in sorted((w for w in words if w and len(w) > 2), key=len, reverse=True):
        text = text.replace(w, "<hidden>")

    def ip(m):
        parts = m.group(0).split(".")
        if any(int(x) > 255 for x in parts) or _private(m.group(0)):
            return m.group(0)
        return parts[0] + ".x.x.x"
    text = re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", ip, text)
    text = re.sub(r"\b(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}\b", "<mac>", text)
    text = re.sub(r"\b(?:[0-9a-fA-F]{1,4}:){3,7}[0-9a-fA-F:]*", "<ipv6>", text)
    text = re.sub(r"(?m)(seen from )[^\n]*, ([A-Z]{2})$", r"\1\2", text)  # version 2.0 wrote the town too
    text = re.sub(r"\[[^\]\s]+\](?= Peer Connection Initiated)", "[<hidden>]", text)
    return re.sub(r"CN ?= ?[^,\s]+", "CN=<hidden>", text)


def report(sections, words):
    """Writes a file that can be published on a forum. sections: [(title, text)]"""
    out = "\n\n".join("===== %s =====\n%s" % (t, clean(x)) for t, x in sections)
    p = os.path.join(folder(), REPORT)
    with open(p, "w") as f:
        f.write(mask(out, words) + "\n")
    return p
