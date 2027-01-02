# -*- coding: utf-8 -*-
"""OpenVpnManager - other servers of the same provider: a new VPN with the login or key of one you already have.

The lists come from github.com/qdm12/gluetun-servers (MIT licence, updated every few weeks) and are kept for a week.
No Enigma2 imports here.
"""
import json
import os
import re
import shutil
import ssl
import time
from urllib.request import Request, urlopen

from . import countries, engine, wireguard
from .debug import log

URL = "https://raw.githubusercontent.com/qdm12/gluetun-servers/main/pkg/servers/%s.json"
CACHE = "/etc/enigma2/openvpnmanager/servers"
MAX_AGE = 7 * 86400

# file of the list: (name shown, how its servers are recognized, types that can be changed).
# With these providers one login, or one WireGuard key, is good for all the servers.
PROVIDERS = {
    "cyberghost": ("CyberGhost", r"\.cg-dialup\.net$", ("openvpn",)),
    "protonvpn": ("Proton", r"\.protonvpn\.(net|com)$", ("openvpn", "wireguard")),
    "nordvpn": ("NordVPN", r"\.nordvpn\.com$", ("openvpn", "wireguard")),
    "surfshark": ("Surfshark", r"\.surfshark\.com$", ("openvpn", "wireguard")),
    "mullvad": ("Mullvad", r"\.mullvad\.net$", ("wireguard",)),
    "ivpn": ("IVPN", r"\.ivpn\.net$", ("openvpn", "wireguard")),
}


def provider_of(profile):
    """Key of PROVIDERS, or None."""
    kind = "wireguard" if profile.wireguard else "openvpn"
    text = engine.read_text(os.path.join(profile.dir, profile.conf))
    for key, (name, rx, kinds) in PROVIDERS.items():
        if kind in kinds and (re.search(rx, profile.server.lower()) or name.lower() in profile.name.lower()):
            return key
    # the files of Proton only have numbers: its tunnels always use these addresses
    if profile.wireguard and re.search(r"^Address\s*=\s*10\.2\.0\.2/32", text, re.M) and \
            re.search(r"^DNS\s*=\s*10\.2\.0\.1\b", text, re.M):
        return "protonvpn"
    if not profile.wireguard and re.search(r"(?i)proton", text):
        return "protonvpn"
    return None


def authority(profile):
    """The certificate of the provider: the servers of the same one share it."""
    text = engine.read_text(os.path.join(profile.dir, profile.conf))
    for kind, name, value in engine.walk(text):
        if name == "ca":
            if kind == "opt":
                value = engine.read_text(os.path.join(profile.dir, os.path.basename(engine.first_arg(value)[0])))
            found = re.search(r"BEGIN CERTIFICATE-+(.+?)-+END", value, re.S)
            if found:
                return "".join(found.group(1).split())
    return ""


def without_login(name):
    """Names of the other VPNs of the same provider that still have no username and password. A login is never proposed
    for a server of somebody else."""
    waiting = [p for p in engine.profiles() if p.name != name and p.needs_login()]
    if not waiting:
        return []
    mine = engine.Profile(name)
    key, ca = provider_of(mine), authority(mine)
    return [p.name for p in waiting if (key and provider_of(p) == key) or (ca and authority(p) == ca)]


def compact(rows, kind):
    """Only what is needed: country, city, name, host, address, key, free, protocols."""
    out = []
    for s in rows:
        address = next((i for i in s.get("ips") or [] if engine.valid_ip(i)), "")
        if s.get("vpn") != kind or not address or (kind == "wireguard" and not s.get("wgpubkey")):
            continue
        out.append({"country": s.get("country") or s.get("region") or "-", "city": s.get("city") or "",
                    "name": s.get("server_name") or s.get("hostname", "").split(".")[0], "host": s.get("hostname", ""),
                    "ip": address, "key": s.get("wgpubkey", ""), "free": bool(s.get("free")),
                    "udp": bool(s.get("udp")), "tcp": bool(s.get("tcp"))})
    return out


def load(provider, kind):
    """In a thread. The list of a provider: from the box if it is recent, otherwise from the internet."""
    path = os.path.join(CACHE, "%s-%s.json" % (provider, kind))
    try:
        old = json.loads(engine.read_text(path, 8 * 1024 * 1024) or "[]")
        fresh = time.time() - os.path.getmtime(path) < MAX_AGE
    except (OSError, ValueError):
        old, fresh = [], False
    if old and fresh:
        return old
    try:
        req = Request(URL % provider, headers={"User-Agent": "OpenVpnManager"})
        with urlopen(req, timeout=40, context=ssl.create_default_context()) as f:
            data = json.loads(f.read(20 * 1024 * 1024).decode("utf-8"))
        rows = compact(data["servers"], kind)
    except Exception as e:
        log("servers of %s: %s" % (provider, e))
        if old:
            return old
        raise engine.VpnError("network")
    if rows:
        engine.private_dir(os.path.dirname(CACHE))
        engine.private_dir(CACHE)
        engine.write_private(path, json.dumps(rows))
    log("servers of %s, %s: %d" % (provider, kind, len(rows)))
    return rows


def usable(rows, profile):
    """The servers that accept the protocol of this configuration."""
    if profile.wireguard:
        return rows
    kind = "tcp" if profile.proto.startswith("TCP") else "udp"
    return [r for r in rows if r[kind]]


def is_free(rows, profile):
    """Is this a free subscription? Its key does not open the paid servers."""
    if re.search(r"(?i)free", profile.name):
        return True
    text = engine.read_text(os.path.join(profile.dir, profile.conf))
    return any(r["free"] for r in rows if r["ip"] == profile.server or (r["key"] and r["key"] in text))


def title(provider, row):
    """Name of the new VPN."""
    name = row["name"].replace("#", "-")
    if provider == "cyberghost":
        name = row["country"] + ("" if re.match(r"\d+-1-", row["name"]) else " " + row["name"])
    elif provider != "protonvpn":
        if name.startswith(row["country"]):  # "Italy #246" already tells the country
            name = name[len(row["country"]):].strip(" -")
        name = " ".join(x for x in (row["country"], row["city"], name) if x)
    return engine.safe_name("%s %s" % (PROVIDERS[provider][0], name))


def with_server(text, profile, row):
    """The configuration with another server: everything else stays the same."""
    if profile.wireguard:
        port = profile.proto.split()[1]
        text = re.sub(r"(?m)^PublicKey = .*$", lambda m: "PublicKey = " + row["key"], text, count=1)
        text = re.sub(r"(?m)^PresharedKey = .*\n?", "", text)  # it belonged to the old server
        return re.sub(r"(?m)^Endpoint = .*$", lambda m: "Endpoint = %s:%s" % (row["ip"], port), text, count=1)
    # numbers stay numbers, names stay names
    new = row["ip"] if engine.valid_ip(profile.server) else row["host"]
    out, done, inside = [], False, None
    for line in text.split("\n"):
        m = re.match(r"^<(/?)([a-z0-9-]+)>$", line.strip())
        if m and m.group(2) != "connection":
            inside = None if m.group(1) else m.group(2)
        elif not inside:
            p = line.split()
            if p[:1] == ["remote"]:
                if done:
                    continue  # the other addresses of the old server
                done = True
                line = " ".join(["remote", new] + p[2:])
            elif p[:1] == ["verify-x509-name"] and profile.server in line:
                line = line.replace(profile.server, row["host"])
        out.append(line)
    return "\n".join(out)


def create(profile, provider, row):
    """A new VPN next to the old one, with the same certificates and login. Returns its name."""
    name = title(provider, row)
    if name == profile.name:
        return name
    text = with_server(engine.read_text(os.path.join(profile.dir, profile.conf)), profile, row)
    if profile.wireguard:
        wireguard.parse(text)
    folder = os.path.join(engine.PROFILES, name)
    if os.path.isdir(folder):
        shutil.rmtree(folder)
    shutil.copytree(profile.dir, folder)
    engine.private_dir(folder)
    engine.write_private(os.path.join(folder, profile.conf), text)
    engine.write_private(os.path.join(folder, countries.FILE), countries.code_of(row["country"]))
    log("new server for %s: %s" % (profile.name, name))
    return name
