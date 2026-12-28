# -*- coding: utf-8 -*-
"""OpenVpnManager - everything about the network and the tunnel: no Enigma2 imports here."""
import fcntl
import json
import os
import re
import socket
import ssl
import struct
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, urlopen

from . import engine, wireguard
from .debug import log

LINE_FILE = "/etc/enigma2/openvpnmanager/line.json"    # provider seen without VPN: needed to recognize a DNS leak
SPEED_FILE = "/etc/enigma2/openvpnmanager/speed.json"  # last speed test without and with VPN


def get_json(url, timeout=8):
    ctx = ssl.create_default_context() if url.startswith("https") else None
    req = Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
    return json.loads(urlopen(req, timeout=timeout, context=ctx).read(200000).decode("utf-8"))


def load(path):
    try:
        return json.loads(engine.read_text(path) or "{}")
    except ValueError:
        return {}


def save(path, data):
    try:
        engine.private_dir(os.path.dirname(path))
        engine.write_private(path, json.dumps(data))
    except OSError as e:
        log("cannot save %s: %s" % (path, e))


# ---------------------------------------------------------------- seen from the internet
def on_the_line():
    """Does this question go out on the normal line, without any VPN?"""
    dev = outgoing()
    return bool(dev) and not is_tunnel(dev) and not engine.active().get("name")


def public_ip():
    """In a thread. ip, city, region, country, org, asn, timezone, host; or {}."""
    outside = on_the_line()
    for url in ("https://ipinfo.io/json",
                "http://ip-api.com/json?fields=status,country,regionName,city,timezone,isp,as,query,reverse"):
        try:
            d = get_json(url)
        except Exception as e:
            log("public address, %s: %s" % (url.split("/")[2], e))
            continue
        ip = d.get("ip") or d.get("query")
        if not ip:
            continue
        org = d.get("as") or d.get("org") or ""
        m = re.match(r"(AS\d+)\s*(.*)", org)
        info = {"ip": ip, "city": d.get("city") or "", "region": d.get("region") or d.get("regionName") or "",
                "country": d.get("country") or "", "timezone": d.get("timezone") or "",
                "host": d.get("hostname") or d.get("reverse") or "",
                "asn": m.group(1) if m else "", "org": (m.group(2) if m else org) or d.get("isp") or ""}
        info["place"] = ", ".join(x for x in (info["city"], info["country"]) if x)
        if outside and on_the_line():  # the VPN may have been turned off while the answer was coming
            save(LINE_FILE, {"ip": ip, "asn": info["asn"], "org": info["org"]})
        return info
    return {}


# ---------------------------------------------------------------- box
def _ioctl(name, code):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        return socket.inet_ntoa(fcntl.ioctl(s.fileno(), code, struct.pack("256s", name[:15].encode()))[20:24])
    except OSError:
        return ""
    finally:
        s.close()


def routes():
    """[(interface, destination, gateway, mask)] of the IPv4 table."""
    out = []
    for line in engine.read_text("/proc/net/route").split("\n")[1:]:
        p = line.split()
        if len(p) > 7:
            ip = [socket.inet_ntoa(struct.pack("<L", int(x, 16))) for x in (p[1], p[2], p[7])]
            out.append((p[0], ip[0], ip[1], ip[2]))
    return out


def is_tunnel(dev):
    return dev.startswith(("tun", "tap", "ovpn", "wg", "awg")) or os.path.exists("/sys/class/net/%s/tun_flags" % dev)


def interface(name):
    base = "/sys/class/net/%s/" % name
    speed = engine.read_text(base + "speed", 20).strip()
    return {"name": name, "ip": _ioctl(name, 0x8915), "mask": _ioctl(name, 0x891b),
            "mac": engine.read_text(base + "address", 40).strip(), "mtu": engine.read_text(base + "mtu", 20).strip(),
            "speed": speed + " Mbit/s" if speed.isdigit() and speed != "0" else ""}


def lan():
    """Interface of the home network, with its gateway."""
    for dev, dest, gw, mask in routes():
        if dest == "0.0.0.0" and mask == "0.0.0.0" and not is_tunnel(dev):
            return dict(interface(dev), gateway=gw)
    for dev in sorted(os.listdir("/sys/class/net")):
        if dev != "lo" and not is_tunnel(dev) and _ioctl(dev, 0x8915):
            return dict(interface(dev), gateway="")
    return {}


def outgoing(address="1.1.1.1"):
    """The interface used right now to reach the internet, or one address: asked to the kernel, nothing is sent."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect((address, 53))
        ip = s.getsockname()[0]
    except OSError:
        return ""
    finally:
        s.close()
    return next((d for d in os.listdir("/sys/class/net") if _ioctl(d, 0x8915) == ip), "")


def through_vpn(dev):
    """Does the internet traffic really use the tunnel?"""
    return bool(dev) and any(d == dev and dest == "0.0.0.0" for d, dest, _gw, _m in routes())


def outgoing6(address="2606:4700:4700::1111"):
    """The same as outgoing, for IPv6; empty when nothing can go out."""
    try:
        s = socket.socket(socket.AF_INET6, socket.SOCK_DGRAM)
    except OSError:
        return ""
    try:
        s.connect((address, 53))
        ip = socket.inet_pton(socket.AF_INET6, s.getsockname()[0].split("%")[0]).hex()
    except OSError:
        return ""
    finally:
        s.close()
    return next((p[5] for p in (line.split() for line in engine.read_text("/proc/net/if_inet6").split("\n")) if len(p) > 5 and p[0] == ip), "")


def ipv6_outside():
    """Do the sites with IPv6 see the address of the normal line?"""
    dev = outgoing6()
    return bool(dev) and dev != "lo" and not is_tunnel(dev)


def tunnel():
    """What the log of OpenVPN and the system know about the connection."""
    now = engine.active()
    if now.get("kind") == "wireguard":
        return with_interface(wireguard.tunnel(now))
    text = engine.log_text(2000000)

    def last(rx):
        found = re.findall(rx, text)
        return found[-1] if found else ""
    dev = last(r"(?:TUN/TAP|DCO) device (\S+) opened")
    out = {"server_ip": last(r"link remote: \[AF_INET6?\](\S+)"),
           "proto": "TCP" if last(r"(TCP)\S* link remote") else "UDP",
           "tls": last(r"Control Channel: (TLSv[\d.]+)"),
           "tls_cipher": last(r"Control Channel: .*?cipher \S+ ([^\s,]+)"),
           "cipher": last(r"Data Channel(?: \S+)?: [Cc]ipher '([^']+)'"),
           "certificate": last(r"peer certificate: ([^,\n]+)"),
           "server_cn": last(r"VERIFY OK: depth=0.*?CN ?= ?([^,\n]+)"),
           "gateway": last(r"route-gateway ([\d.]+)"),
           "dns": ", ".join(re.findall(r"dhcp-option DNS ([\d.]+)", last(r"(PUSH_REPLY.*)"))),
           "dev": dev}
    return with_interface(out)


def with_interface(out):
    dev = out["dev"]
    if dev and os.path.isdir("/sys/class/net/" + dev):
        i = interface(dev)
        out.update(ip=i["ip"], mask=i["mask"], mtu=i["mtu"], all_traffic=through_vpn(dev))
    return out


def image():
    text = engine.read_text("/etc/image-version") + "\n" + engine.read_text("/etc/issue")
    d = re.search(r"^(?:distro|creator)=(.+)$", text, re.M)
    v = re.search(r"^(?:imageversion|version)=(.+)$", text, re.M)
    if d:
        return "%s %s" % (d.group(1).strip(), v.group(1).strip() if v else "")
    return next((x.replace("\\n", "").replace("\\l", "").strip() for x in text.split("\n") if x.strip()), "-")


# ---------------------------------------------------------------- ping
def openvpn_ping(ip, port):
    """Time of a real OpenVPN answer: the first packet of a handshake (hard reset) and its reply.
    Servers with tls-auth or tls-crypt stay silent."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(1.2)
    try:
        s.connect((ip, port))
        best = None
        for _i in range(3):
            sid = os.urandom(8)
            t0 = time.time()
            s.send(b"\x38" + sid + b"\x00" + b"\x00\x00\x00\x00")
            try:
                while True:
                    data = s.recv(2048)
                    if data and data[0] >> 3 == 8:  # P_CONTROL_HARD_RESET_SERVER_V2
                        dt = (time.time() - t0) * 1000
                        best = dt if best is None else min(best, dt)
                        break
            except socket.timeout:
                if best is None:
                    return None
        return best
    except OSError:
        return None
    finally:
        s.close()


def tcp_ping(ip, port):
    try:
        t0 = time.time()
        socket.create_connection((ip, port), 2).close()
        return (time.time() - t0) * 1000
    except OSError:
        return None


def icmp_ping(ip):
    try:
        six = ["-6"] if ":" in ip else []
        out = subprocess.run(["ping"] + six + ["-c", "3", "-W", "2", ip], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             timeout=9).stdout.decode("utf-8", "replace")
        m = re.search(r"= ([\d.]+)/", out)
        return float(m.group(1)) if m else None
    except (OSError, subprocess.SubprocessError):
        return None


def ping_server(host, proto):
    """ms or None. proto: "UDP 1194" as in Profile.proto."""
    kind, port = proto.split()[:2]
    try:
        ip = socket.getaddrinfo(host, None, socket.AF_INET)[0][4][0]
    except (OSError, IndexError):
        return icmp_ping(host) if ":" in host else None
    if "WireGuard" in proto:  # it never answers to who does not have a key
        return icmp_ping(ip)
    ms = tcp_ping(ip, int(port)) if kind == "TCP" else openvpn_ping(ip, int(port))
    return icmp_ping(ip) if ms is None else ms


def ping_all(items):
    """In a thread. {name: ms or None}; items: [(name, host, proto)]"""
    with ThreadPoolExecutor(max_workers=8) as pool:
        times = list(pool.map(lambda i: ping_server(i[1], i[2]), items))
    return dict((i[0], ms) for i, ms in zip(items, times))


# ---------------------------------------------------------------- privacy test
def dns_test():
    """Which DNS servers answer for this box: unique names are looked up, bash.ws tells who asked for them."""
    ident = urlopen(Request("https://bash.ws/id", headers={"User-Agent": "Mozilla/5.0"}), timeout=10,
                    context=ssl.create_default_context()).read(64).decode("ascii", "ignore").strip()
    if not re.match(r"^\w+$", ident):
        raise ValueError("bash.ws: no test number")

    def look(n):
        try:
            socket.getaddrinfo("%d.%s.bash.ws" % (n, ident), None, socket.AF_INET)
        except OSError:
            pass
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(look, range(1, 13)))
    rows = get_json("https://bash.ws/dnsleak/test/%s?json=2" % ident, 15)
    return [{"ip": r.get("ip", ""), "country": r.get("country_name") or "", "org": r.get("asn") or ""}
            for r in rows if r.get("type") == "dns"]


def _asn(text):
    m = re.search(r"AS\d+", text or "")
    return m.group(0) if m else ""


def privacy():
    """In a thread. {"checks": [(key, True/False/None, detail)], "servers": [...]}; None = cannot tell."""
    on = engine.running()
    line = load(LINE_FILE)
    me = public_ip()
    t = tunnel() if on else {}
    checks = [("vpn", on, me.get("place", "") if on else "")]
    ip = me.get("ip", "")
    checks.append(("ip", None if not ip or not line.get("ip") else ip != line["ip"] if on else False, ip))
    checks.append(("route", bool(t.get("all_traffic")) if on else False, t.get("dev", "")))
    try:
        servers = dns_test()
    except Exception as e:
        log("dns test: %s" % e)
        servers = []
    line_asn = _asn(line.get("asn"))
    if not servers:
        ok = None
    elif not on:
        ok = False
    elif not line_asn:
        ok = None
    else:
        ok = all(_asn(s["org"]) != line_asn for s in servers)
    checks.append(("dns", ok, str(len(servers)) if servers else ""))
    checks.append(("ipv6", not ipv6_outside(), ""))
    log("privacy: %s; dns: %s" % (checks, servers))
    return {"on": on, "checks": checks, "servers": servers}
