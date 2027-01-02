# -*- coding: utf-8 -*-
"""OpenVpnManager - NordVPN without files: an access token of the account gives the WireGuard key, the service of NordVPN
suggests the closest server, and the result is a normal WireGuard configuration. The token is used once and never written.

NordVPN does not describe this way for other programs: if it changes, the .conf file of the account still works.
No Enigma2 imports here.
"""
import base64
import json
import re
import ssl
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from . import engine
from .debug import log

API = "https://api.nordvpn.com/v1/"
NEAR = "servers/recommendations?filters[servers_technologies][identifier]=wireguard_udp&limit=5"
# the same for every account and every server
ADDRESS, DNS, PORT = "10.5.0.2/32", "103.86.96.100, 103.86.99.100", 51820
_KEY = re.compile(r"^[A-Za-z0-9+/]{43}=$")


def is_token(text):
    return bool(re.match(r"^[A-Za-z0-9]{20,200}$", text))


def ask(what, token=""):
    headers = {"User-Agent": "OpenVpnManager", "Accept": "application/json"}
    if token:
        headers["Authorization"] = "Basic " + base64.b64encode(("token:" + token).encode("ascii")).decode("ascii")
    req = Request(API + what, headers=headers)
    with urlopen(req, timeout=20, context=ssl.create_default_context()) as f:
        return json.loads(f.read(4 * 1024 * 1024).decode("utf-8"))


def private_key(token):
    if not is_token(token):
        raise engine.VpnError("nordtoken")
    try:
        answer = ask("users/services/credentials", token)
    except HTTPError as e:
        log("nordvpn, key: answer %s" % e.code)  # never the token
        raise engine.VpnError("nordtoken" if e.code in (400, 401, 403) else "server")
    except ValueError:
        raise engine.VpnError("nordother")
    except OSError as e:
        log("nordvpn, key: %s" % e)
        raise engine.VpnError("network")
    key = answer.get("nordlynx_private_key") if isinstance(answer, dict) else None
    if not isinstance(key, str) or not _KEY.match(key):
        log("nordvpn, key: not in the answer")
        raise engine.VpnError("nordother")
    return key


def servers():
    """The servers suggested for this line, the best one first: [{name, code, address, key, load}]"""
    try:
        rows = ask(NEAR)
    except ValueError:
        raise engine.VpnError("nordother")
    except OSError as e:
        log("nordvpn, servers: %s" % e)
        raise engine.VpnError("network")
    out = []
    for r in rows if isinstance(rows, list) else []:
        try:
            key = next(m["value"] for t in r["technologies"] if t["identifier"] == "wireguard_udp"
                       for m in t["metadata"] if m["name"] == "public_key")
            if r.get("status", "online") == "online" and engine.valid_ip(r["station"]) and _KEY.match(key):
                out.append({"name": r["name"], "code": r["locations"][0]["country"]["code"], "address": r["station"], "key": key,
                            "load": r.get("load")})
        except (KeyError, IndexError, TypeError, StopIteration):
            continue
    if not out:
        raise engine.VpnError("nordother")
    return out


def configuration(token):
    """(name, text, country) of a new VPN."""
    key, server = private_key(token), servers()[0]
    log("nordvpn: %s, load %s" % (server["name"], server["load"]))
    text = "[Interface]\nPrivateKey = %s\nAddress = %s\nDNS = %s\n\n[Peer]\nPublicKey = %s\nAllowedIPs = 0.0.0.0/0\n" \
           "Endpoint = %s:%d\nPersistentKeepalive = 25\n" % (key, ADDRESS, DNS, server["key"], server["address"], PORT)
    return engine.safe_name("NordVPN " + server["name"].replace("#", "")), text, server["code"]
