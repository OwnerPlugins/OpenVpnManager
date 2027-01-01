# -*- coding: utf-8 -*-
"""OpenVpnManager - everything about the network and the tunnel: no Enigma2 imports here."""
import fcntl
import json
import os
import random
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


def in_the_vpn():
    """(name, start) of our VPN if this question goes out through it, or None."""
    now = engine.active()
    return (now["name"], now.get("started")) if now.get("name") and is_tunnel(outgoing()) else None


def public_ip():
    """In a thread. ip, city, region, country, org, asn, timezone, host; or {}."""
    info = _public_ip()
    if not info:  # right after a change of the VPN the network may need a moment
        time.sleep(2)
        info = _public_ip()
    return info


def _public_ip():
    outside, vpn = on_the_line(), in_the_vpn()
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
        if vpn and in_the_vpn() == vpn and ip != load(LINE_FILE).get("ip"):
            info["vpn"] = vpn[0]  # this is really the exit of that VPN: see countries.remember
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
def dns_test(seen=None):
    """Which DNS servers answer for this box: unique names are looked up, bash.ws tells who asked for them.
    seen: a dict that receives the public address too, when the service tells it."""
    try:
        ident = urlopen(Request("https://bash.ws/id", headers={"User-Agent": "Mozilla/5.0"}), timeout=10,
                        context=ssl.create_default_context()).read(64).decode("ascii", "ignore").strip()
    except OSError as e:
        log("dns test, number: %s" % e)
        ident = ""
    if not re.match(r"^\w+$", ident):
        ident = str(random.randint(1000000, 9999999))  # the service accepts also a number chosen here

    def look(n):
        try:
            socket.getaddrinfo("%d.%s.bash.ws" % (n, ident), None, socket.AF_INET)
        except OSError:
            pass
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(look, range(1, 13)))
    problem = None
    for wait in (0, 1, 2):  # the answer may need a moment, and an address shared by many people may be refused for a while
        time.sleep(wait)
        try:
            rows = get_json("https://bash.ws/dnsleak/test/%s?json=2" % ident, 10)
        except (OSError, ValueError) as e:
            problem = e
            continue
        found = [{"ip": r.get("ip", ""), "country": r.get("country_name") or "", "org": r.get("asn") or ""}
                 for r in rows if r.get("type") == "dns"]
        if seen is not None:
            seen.update(next((r for r in rows if r.get("type") == "ip"), {}))
        if found:
            return found
        problem = "no DNS server seen"
    raise ValueError("bash.ws: %s" % problem)


def dns_who():
    """Second way: this name has as its address the one of the DNS server that asks for it."""
    ip = socket.getaddrinfo("whoami.akamai.net", None, socket.AF_INET)[0][4][0]
    try:
        d = get_json("http://ip-api.com/json/%s?fields=country,as" % ip)
    except (OSError, ValueError):
        d = {}
    return [{"ip": ip, "country": d.get("country") or "", "org": d.get("as") or ""}]


def dns_way():
    """[(DNS server in use, interface used to reach it)]: asked to the kernel, no service is needed."""
    return [(s, outgoing(s)) for s in engine.nameservers() if engine.valid_ip(s)]


def _asn(text):
    m = re.search(r"AS\d+", text or "")
    return m.group(0) if m else ""


def privacy():
    """In a thread. {"checks": [(key, True/False/None, detail)], "servers": [...]}; None = cannot tell."""
    on = engine.running()
    line = load(LINE_FILE)
    problems, seen, servers = [], {}, []
    me = public_ip()
    if not me:
        problems.append("public address: no answer")
    t = tunnel() if on else {}
    inside = bool(t.get("all_traffic"))
    way = dns_way()
    for test in (lambda: dns_test(seen), dns_who):
        try:
            servers = test()
            break
        except Exception as e:
            problems.append("dns: %s" % e)
    ip = me.get("ip") or seen.get("ip", "")
    place = me.get("place") or seen.get("country_name", "")
    checks = [("vpn", on, place if on else "")]
    if not on:
        ok = False
    elif not ip:
        ok = None
    elif line.get("ip"):
        ok = ip != line["ip"]
    else:  # the line was never seen without VPN: the way of the traffic is enough
        ok = True if inside else None
    checks.append(("ip", ok, ip))
    checks.append(("route", inside, t.get("dev", "")))
    line_asn = _asn(line.get("asn"))
    if not on or any(dev and dev != "lo" and not is_tunnel(dev) for _s, dev in way):
        ok = False  # the questions go out on the normal line
    elif line_asn and any(_asn(s["org"]) == line_asn for s in servers):
        ok = False  # in the tunnel, but the provider of the line answers
    elif way and all(is_tunnel(dev) for _s, dev in way):
        ok = True
    else:
        ok = True if line_asn and servers and all(_asn(s["org"]) for s in servers) else None
    checks.append(("dns", ok, str(len(servers)) if servers else ""))
    checks.append(("ipv6", not ipv6_outside(), ""))
    log("privacy: %s; dns: %s; way: %s; problems: %s" % (checks, servers, way, problems))
    save(engine._run("privacy.json"), {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "checks": [(k, v) for k, v, _d in checks],
                                       "way": way, "servers": [s["org"] for s in servers], "problems": problems})
    return {"on": on, "checks": checks, "servers": servers or [{"ip": s, "country": "", "org": dev} for s, dev in way]}
