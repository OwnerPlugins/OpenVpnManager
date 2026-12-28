# -*- coding: utf-8 -*-
"""OpenVpnManager - WireGuard without wg-quick, iptables and "ip rule": many boxes have none of them.

The kernel module is used when the box has it (with the "wg" tool), otherwise wireguard-go, the official program that
works outside the kernel: it only needs /dev/net/tun. No Enigma2 imports here.
"""
import base64
import gzip
import ipaddress
import json
import os
import platform
import re
import shutil
import socket
import struct
import subprocess
import threading
import time

from . import engine, split
from .debug import log

IFACE = "wg-ovm"
CONF = "wireguard.conf"
SOCKET = "/var/run/wireguard/%s.sock" % IFACE
KEEPALIVE = 25    # seconds: keeps the way back open through the router
WAIT = 20         # seconds without an answer before telling that something is wrong
SILENCE = 200     # a working tunnel repeats the handshake every 2 minutes

INTERFACE = {"privatekey": "PrivateKey", "address": "Address", "dns": "DNS", "mtu": "MTU"}
PEER = {"publickey": "PublicKey", "presharedkey": "PresharedKey", "allowedips": "AllowedIPs", "endpoint": "Endpoint",
        "persistentkeepalive": "PersistentKeepalive"}


# ---------------------------------------------------------------- configuration
def is_config(text):
    """A WireGuard client: it has a private key and the address of a server."""
    return bool(re.search(r"^\s*\[Interface\]", text, re.M | re.I) and re.search(r"^\s*PrivateKey\s*=", text, re.M | re.I)
                and re.search(r"^\s*Endpoint\s*=\s*\S", text, re.M | re.I))


def parse(text):
    """{"PrivateKey", "Address": [], "DNS": [], "MTU", "peers": [{...}]}. Everything else, above all the commands
    (PostUp, PreDown...) that would run as root, is left out."""
    conf, section = {"Address": [], "DNS": [], "peers": []}, None
    for line in text.split("\n"):
        line = re.split(r"[#;]", line)[0].strip()
        if not line:
            continue
        if line.startswith("["):
            section = line.strip("[] ").lower()
            if section == "peer":
                conf["peers"].append({"AllowedIPs": []})
            continue
        key, _eq, value = line.partition("=")
        key, value = key.strip().lower(), value.strip()
        if not value:
            continue
        if section == "interface" and key in INTERFACE:
            name = INTERFACE[key]
            if name in ("Address", "DNS"):
                conf[name] += [x.strip() for x in value.split(",") if x.strip()]
            else:
                conf[name] = value
        elif section == "peer" and key in PEER:
            name, peer = PEER[key], conf["peers"][-1]
            if name == "AllowedIPs":
                peer[name] += [x.strip() for x in value.split(",") if x.strip()]
            else:
                peer[name] = value
    check(conf)
    return conf


def key_hex(text):
    raw = base64.b64decode(text, validate=True)
    if len(raw) != 32:
        raise ValueError("key")
    return raw.hex()


def split_endpoint(text):
    m = re.match(r"^\[?([^\]\s]+?)\]?:(\d+)$", text or "")
    if not m or not 0 < int(m.group(2)) < 65536:
        raise engine.VpnError("broken", "Endpoint")
    return m.group(1), int(m.group(2))


def check(conf):
    def bad(what):
        raise engine.VpnError("broken", what)
    fields = [("PrivateKey", conf.get("PrivateKey"))]
    for p in conf["peers"]:
        fields.append(("PublicKey", p.get("PublicKey")))
        if p.get("PresharedKey"):
            fields.append(("PresharedKey", p["PresharedKey"]))
        for net in p["AllowedIPs"]:
            try:
                ipaddress.ip_network(net, strict=False)
            except ValueError:
                bad("AllowedIPs")
        if p.get("Endpoint"):
            split_endpoint(p["Endpoint"])
    for name, value in fields:
        try:
            key_hex(value or "")
        except ValueError:
            bad(name)
    if not any(p.get("Endpoint") for p in conf["peers"]):
        bad("Endpoint")
    if not ipv4(conf["Address"]):
        bad("Address")


def ipv4(items):
    """The IPv4 networks of a list, as interfaces (10.2.0.2/32)."""
    out = []
    for x in items:
        try:
            i = ipaddress.ip_interface(x)
        except ValueError:
            continue
        if i.version == 4:
            out.append(i)
    return out


def ipv6(items):
    """The IPv6 addresses of a list, as interfaces."""
    out = []
    for x in items:
        try:
            i = ipaddress.ip_interface(x)
        except ValueError:
            continue
        if i.version == 6:
            out.append(i)
    return out


def valid6(text):
    try:
        return ipaddress.ip_address(text).version == 6
    except ValueError:
        return False


def dump(conf):
    """The clean configuration kept in the profile."""
    out = ["[Interface]", "PrivateKey = " + conf["PrivateKey"], "Address = " + ", ".join(conf["Address"])]
    if conf["DNS"]:
        out.append("DNS = " + ", ".join(conf["DNS"]))
    if conf.get("MTU"):
        out.append("MTU = " + conf["MTU"])
    for p in conf["peers"]:
        out += ["", "[Peer]"] + ["%s = %s" % (k, ", ".join(p[k]) if k == "AllowedIPs" else p[k])
                                 for k in PEER.values() if p.get(k)]
    return "\n".join(out) + "\n"


def server_of(text):
    m = re.search(r"^\s*Endpoint\s*=\s*(\S+)", text, re.M | re.I)
    try:
        host, port = split_endpoint(m.group(1)) if m else ("", 51820)
    except engine.VpnError:
        host, port = "", 51820
    return host, "UDP %d" % port


# ---------------------------------------------------------------- system
IPV6 = [False]  # the user wants IPv6 in the VPN also when the line of the house does not have it
LAST = [""]  # the last error of the ip command


def ip(*args, **kw):
    """Runs the ip command; returns True when it worked."""
    try:
        r = subprocess.run(["ip"] + list(args), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=15)
    except (OSError, subprocess.SubprocessError) as e:
        note("ip %s: %s" % (" ".join(args), e))
        return False
    if r.returncode:
        LAST[0] = r.stdout.decode("utf-8", "replace").strip()[:100]
    if r.returncode and not kw.get("quiet"):
        note("ip %s: %s" % (" ".join(args), r.stdout.decode("utf-8", "replace").strip()))
    return r.returncode == 0


def owner(net):
    """The interface that already has the route of a network, with the same priority as ours; empty if it is free."""
    n = ipaddress.ip_network(net)
    wanted = ["%08X" % struct.unpack("<L", x.packed)[0] for x in (n.network_address, n.netmask)]
    for line in engine.read_text("/proc/net/route").split("\n")[1:]:
        p = line.split()
        if len(p) > 7 and [p[1], p[7]] == wanted and p[6] == "0":
            return p[0]
    return ""


def add_route(net):
    """While the box starts, other programs may still be working on the network: some more attempts."""
    for i in range(6):
        last = i == 5
        if ip("route", "add", net, "dev", IFACE, quiet=not last) or owner(net) == IFACE:
            return
        other = owner(net)
        if other and last:
            raise engine.VpnError("busy", other)
        if last:
            break
        ip("link", "set", "dev", IFACE, "up", quiet=True)
        time.sleep(1)
    raise engine.VpnError("wgengine", "ip route %s: %s" % (net, LAST[0]))


def note(text):
    """Written in the connection log, the one shown by the Logs screen."""
    log("wireguard: " + text)
    try:
        with open(engine._run("openvpn.log"), "a") as f:
            f.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), text))
    except OSError:
        pass


def exists():
    return os.path.isdir("/sys/class/net/" + IFACE)


def default_route():
    """(gateway, interface) of the home network."""
    for line in engine.read_text("/proc/net/route").split("\n")[1:]:
        p = line.split()
        if len(p) > 7 and p[1] == "00000000" and p[7] == "00000000" and p[0] != IFACE and \
                not p[0].startswith(("tun", "tap", "wg", "awg")):
            return socket.inet_ntoa(struct.pack("<L", int(p[2], 16))), p[0]
    return "", ""


def default_route6():
    """The same for IPv6; empty when the line of the house does not have it."""
    best = ()
    for line in engine.read_text("/proc/net/ipv6_route", 400000).split("\n"):
        p = line.split()
        if len(p) > 9 and p[1] == "00" and p[0] == "0" * 32 and p[4] != "0" * 32 and p[9] != "lo" and \
                not p[9].startswith(("tun", "tap", "wg", "awg")) and (not best or int(p[5], 16) < best[0]):
            best = (int(p[5], 16), str(ipaddress.IPv6Address(int(p[4], 16))), p[9])
    return best[1:] or ("", "")


def ipv6_works():
    """Has the box IPv6, and has nobody turned it off?"""
    return os.path.exists("/proc/net/if_inet6") and engine.read_text("/proc/sys/net/ipv6/conf/all/disable_ipv6", 10).strip() != "1"


def resolve(host):
    """The address of a server: IPv4, or IPv6 when there is no other."""
    try:
        return socket.getaddrinfo(host, None, socket.AF_INET)[0][4][0]
    except (OSError, IndexError, UnicodeError):
        pass
    try:
        found = host if valid6(host) else socket.getaddrinfo(host, None, socket.AF_INET6)[0][4][0]
    except (OSError, IndexError, UnicodeError):
        raise engine.VpnError("resolve")
    if not default_route6()[0]:
        raise engine.VpnError("only6")
    return found


def way(address, action):
    """The route to a server, on the normal line. action: add or del."""
    six = valid6(address)
    gateway, dev = default_route6() if six else default_route()
    family, net = (("-6",), "/128") if six else ((), "/32")
    if action == "del":
        return ip(*(family + ("route", "del", address + net) + (("metric", "256") if six else ())), quiet=True)
    return ip(*(family + ("route", "add", address + net, "via", gateway, "dev", dev) + (("metric", "256") if six else ())))


def bracket(address):
    return "[%s]" % address if ":" in address else address


def go_ipv6(conf):
    """IPv6 inside the tunnel, when the provider gives an address. Returns the address; empty if it is not possible: IPv4 goes on."""
    mine = ipv6(conf["Address"])
    nets = [n for n in (ipaddress.ip_network(t, strict=False) for p in conf["peers"] for t in p["AllowedIPs"]) if n.version == 6]
    if not mine or not nets or not ipv6_works():
        return ""
    if not IPV6[0] and not default_route6()[0]:
        return ""  # without IPv6 at home there is nothing to protect, and sites would be tried with IPv6 first
    for a in mine:
        if not ip("-6", "addr", "add", str(a), "dev", IFACE):
            return ""
    good = True
    for n in dict.fromkeys(nets):
        for net in ("::/1", "8000::/1") if n.prefixlen == 0 else (str(n),):
            good = ip("-6", "route", "add", net, "dev", IFACE, "metric", "512") and good
    return str(mine[0].ip) if good else ""


def tool():
    return shutil.which("wg", path="/usr/bin:/usr/sbin:/bin:/sbin")


def machine():
    m = platform.machine().lower()
    if m.startswith(("arm", "aarch64")):
        return "armv7"  # runs on the 64 bit kernels too
    if m.startswith("mips"):
        return "mipsel"
    return m


def program():
    """Path of wireguard-go, unpacked the first time; None if there is none for this processor."""
    # ours comes first: it uses little memory, the original has no limit and can fill a whole box
    packed = os.path.join(engine.PLUGIN_DIR, "bin", "wireguard-go.%s.gz" % machine())
    if not os.path.isfile(packed):
        return shutil.which("wireguard-go", path="/usr/bin:/usr/sbin")
    # the size is in the name: after an update the old one is not used again
    target = engine._run("wireguard-go-%d" % os.path.getsize(packed))
    if not os.path.isfile(target):
        with gzip.open(packed, "rb") as src:
            engine.write_private(target, src.read())
    os.chmod(target, 0o700)
    return target


def kernel_start():
    """Creates the interface with the kernel module. False: the box does not have it."""
    if not tool():
        return False
    if not os.path.isdir("/sys/module/wireguard"):
        try:
            subprocess.run(["modprobe", "wireguard"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
        except (OSError, subprocess.SubprocessError):
            pass
    return ip("link", "add", IFACE, "type", "wireguard", quiet=True)


def gently():
    """Television and remote control come before the VPN."""
    nice = shutil.which("nice", path="/usr/bin:/bin")
    return [nice, "-n", "5"] if nice else []


def go_start():
    """Starts wireguard-go; returns its pid."""
    path = program()
    if not path:
        raise engine.VpnError("wgengine", platform.machine())
    if not os.path.exists("/dev/net/tun"):
        subprocess.run(["modprobe", "tun"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
        if not os.path.exists("/dev/net/tun"):
            raise engine.VpnError("tun")
    os.makedirs(os.path.dirname(SOCKET), exist_ok=True)
    out = open(engine._run("wireguard-go.log"), "wb")
    try:
        p = subprocess.Popen(gently() + [path, "-f", IFACE], stdin=subprocess.DEVNULL, stdout=out, stderr=out, close_fds=True,
                             start_new_session=True, env={"LOG_LEVEL": "error", "GOMEMLIMIT": "64MiB", "PATH": "/usr/sbin:/usr/bin:/sbin:/bin"})
    except OSError as e:
        raise engine.VpnError("wgengine", str(e))
    finally:
        out.close()
    try:  # if the memory of the box runs out, the VPN is closed and not Enigma2
        with open("/proc/%d/oom_score_adj" % p.pid, "w") as f:
            f.write("1000")
    except OSError:
        pass
    end = time.time() + 10
    while time.time() < end and not (exists() and os.path.exists(SOCKET)):
        if p.poll() is not None:
            break
        time.sleep(0.1)
    if p.poll() is not None or not exists():
        text = engine.read_text(engine._run("wireguard-go.log")).strip().split("\n")[-1]
        engine._stop([p.pid])
        raise engine.VpnError("wgengine", text[:160])
    return p.pid


def talk(text):
    """A request to wireguard-go; returns the answer as a list of (key, value)."""
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.settimeout(5)
    try:
        s.connect(SOCKET)
        s.sendall(text.encode("ascii"))
        data = b""
        while not data.endswith(b"\n\n"):
            part = s.recv(65536)
            if not part:
                break
            data += part
    finally:
        s.close()
    rows = [tuple(x.split("=", 1)) for x in data.decode("ascii", "replace").split("\n") if "=" in x]
    code = dict(rows).get("errno")
    if code != "0":
        raise OSError("wireguard-go: errno %s" % code)
    return rows


def configure(conf, kernel):
    """Keys and peers; the names of the servers are already addresses."""
    if kernel:
        out = ["[Interface]", "PrivateKey = " + conf["PrivateKey"]]
        for p in conf["peers"]:
            out += ["[Peer]", "PublicKey = " + p["PublicKey"]]
            if p.get("PresharedKey"):
                out.append("PresharedKey = " + p["PresharedKey"])
            if p.get("ip"):
                out.append("Endpoint = %s:%d" % (bracket(p["ip"]), p["port"]))
            out += ["AllowedIPs = " + ", ".join(p["AllowedIPs"] or ["0.0.0.0/0"]),
                    "PersistentKeepalive = %d" % p["keep"]]
        path = engine._run("wg.conf")
        engine.write_private(path, "\n".join(out) + "\n")
        r = subprocess.run([tool(), "setconf", IFACE, path], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=15)
        os.remove(path)
        if r.returncode:
            raise engine.VpnError("wgengine", r.stdout.decode("utf-8", "replace").strip()[:160])
        return
    out = ["set=1", "private_key=" + key_hex(conf["PrivateKey"]), "replace_peers=true"]
    for p in conf["peers"]:
        out.append("public_key=" + key_hex(p["PublicKey"]))
        if p.get("PresharedKey"):
            out.append("preshared_key=" + key_hex(p["PresharedKey"]))
        if p.get("ip"):
            out.append("endpoint=%s:%d" % (bracket(p["ip"]), p["port"]))
        out += ["persistent_keepalive_interval=%d" % p["keep"], "replace_allowed_ips=true"]
        out += ["allowed_ip=%s" % ipaddress.ip_network(n, strict=False) for n in p["AllowedIPs"] or ["0.0.0.0/0"]]
    try:
        talk("\n".join(out) + "\n\n")
    except OSError as e:
        raise engine.VpnError("wgengine", str(e))


def networks(conf, only=False):
    """What goes into the tunnel. The whole internet is written as two halves: they win over the default route of the
    box without touching it, so no "ip rule" is needed.
    only: a list of sites decides what goes in; the private networks behind the server stay reachable."""
    out = []
    for p in conf["peers"]:
        for text in p["AllowedIPs"] or ["0.0.0.0/0"]:
            n = ipaddress.ip_network(text, strict=False)
            if n.version == 4 and not (only and (n.prefixlen < 8 or not n.is_private)):
                out += ["0.0.0.0/1", "128.0.0.0/1"] if n.prefixlen == 0 else [str(n)]
    return list(dict.fromkeys(out))


# ---------------------------------------------------------------- up, down, state
def up(name, text, dns, servers, split_mode="all"):
    """Called by engine.connect, when everything else is already off."""
    conf = parse(text)
    down({})  # leftovers of a crash
    gateway, dev = default_route()
    if not gateway:
        raise engine.VpnError("network")
    for p in conf["peers"]:
        keep = p.get("PersistentKeepalive", "")
        p["keep"] = int(keep) if keep.isdigit() and int(keep) else KEEPALIVE
        if p.get("Endpoint"):
            host, p["port"] = split_endpoint(p["Endpoint"])
            p["ip"] = resolve(host)
    ends = [p["ip"] for p in conf["peers"] if p.get("ip")]
    active = {"name": name, "started": time.time(), "kind": "wireguard", "dev": IFACE, "ends": ends,
              "gateway": gateway, "address": str(ipv4(conf["Address"])[0].ip), "server": "%s:%d" % (
                  bracket(ends[0]), next(p["port"] for p in conf["peers"] if p.get("ip"))),
              "dns": [d for d in conf["DNS"] if engine.valid_ip(d)], "mtu": conf.get("MTU") or "1420", "pid": 0, "split": split_mode if split_mode != "all" else ""}

    def remember():
        engine.write_private(engine._run("active.json"), json.dumps(active))
    remember()
    try:
        kernel = kernel_start()
        if not kernel:
            active["pid"] = go_start()
        active["module"] = kernel
        remember()
        note("WireGuard %s, server port %s" % ("kernel module" if kernel else "wireguard-go", active["server"].rsplit(":", 1)[1]))
        configure(conf, kernel)
        for a in ipv4(conf["Address"]):
            ip("addr", "add", str(a), "dev", IFACE)
        mtu = active["mtu"] if active["mtu"].isdigit() and 576 <= int(active["mtu"]) <= 9000 else "1420"
        if not ip("link", "set", "dev", IFACE, "mtu", mtu, "up"):
            raise engine.VpnError("wgengine", "ip link: " + LAST[0])
        # the packets of the tunnel itself must keep using the home network
        for e in ends:
            way(e, "del")
            way(e, "add")
        nets = networks(conf, split_mode == "only")
        for n in nets:
            add_route(n)
        active["address6"] = go_ipv6(conf) if split_mode == "all" and int(mtu) >= 1280 else ""
        if active["address6"] and not active["dns"]:
            active["dns"] = [d for d in conf["DNS"] if valid6(d)]
        remember()
        wanted = [s for s in servers if engine.valid_ip(s)] if dns == "custom" else active["dns"] if dns == "vpn" else []
        if split_mode != "all":
            split.tunnel_ready(IFACE, wanted)
        elif wanted:
            engine.write_dns(wanted)
        note("interface %s, address %s, MTU %s, networks: %s" % (IFACE, active["address"], mtu, ", ".join(nets) or "only the sites of the list"))
        note("IPv6: %s" % ("inside the VPN, address " + active["address6"] if active["address6"] else "not in this VPN"))
        note("DNS: %s" % (", ".join(wanted) or "not changed"))
        note("waiting for the answer of the server...")
    except Exception:
        down(active)
        try:
            os.remove(engine._run("active.json"))
        except OSError:
            pass
        raise
    return name


def down(active):
    if exists():
        ip("link", "del", "dev", IFACE, quiet=True)
    pid = active.get("pid")
    if pid and "-f" in engine._cmdline(pid) and IFACE in engine._cmdline(pid):
        engine._stop([pid])
    reap(pid)
    end = time.time() + 5
    while exists() and time.time() < end:  # as long as it is there, the traffic still goes into it
        ip("link", "del", "dev", IFACE, quiet=True)
        engine._stop([int(n) for n in os.listdir("/proc") if n.isdigit() and "-f" in engine._cmdline(n) and
                      IFACE in engine._cmdline(n)])
        time.sleep(0.2)
    if exists():
        note("ERROR: the interface %s could not be removed" % IFACE)
    for e in active.get("ends") or []:
        way(e, "del")
    if not exists() and os.path.exists(SOCKET):
        try:
            os.remove(SOCKET)
        except OSError:
            pass


def reap(pid):
    """wireguard-go is a child of Enigma2: without this it would stay in the list as a zombie."""
    if pid:
        try:
            os.waitpid(pid, os.WNOHANG)
        except (OSError, ChildProcessError):
            pass


def alive(active):
    if not exists():
        return False
    pid = active.get("pid")
    return not pid or IFACE in engine._cmdline(pid)


def numbers(active):
    """(last handshake, received, sent)"""
    hand = rx = tx = 0
    if active.get("module"):
        for what in ("latest-handshakes", "transfer"):
            try:
                out = subprocess.run([tool() or "wg", "show", IFACE, what], stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, timeout=5).stdout.decode("ascii", "replace")
            except (OSError, subprocess.SubprocessError):
                continue
            for line in out.split("\n"):
                p = line.split()
                if what == "transfer" and len(p) > 2:
                    rx, tx = rx + int(p[1]), tx + int(p[2])
                elif what != "transfer" and len(p) > 1:
                    hand = max(hand, int(p[1]))
        return hand, rx, tx
    for k, v in talk("get=1\n\n"):
        if k == "last_handshake_time_sec":
            hand = max(hand, int(v))
        elif k == "rx_bytes":
            rx += int(v)
        elif k == "tx_bytes":
            tx += int(v)
    return hand, rx, tx


_SEEN = {}
_NUMBERS = {"key": None, "value": (0, 0, 0), "thread": None, "begun": 0}


def numbers_now(active):
    """numbers() is asked in a thread: if WireGuard does not answer, the television must not wait for it.
    Returns the last numbers known; None if there are none yet."""
    key, thread = active.get("started", 0), _NUMBERS["thread"]
    if thread is None or not thread.is_alive():
        def ask():
            try:
                value = numbers(active)
            except (OSError, ValueError):
                value = (0, 0, 0)
            _NUMBERS.update(key=key, value=value)
        thread = threading.Thread(target=ask, daemon=True)
        _NUMBERS.update(thread=thread, begun=time.monotonic())
        thread.start()
        thread.join(0.3)  # normally it takes a few milliseconds
    if _NUMBERS["key"] == key:
        return _NUMBERS["value"]
    return None if time.monotonic() - _NUMBERS["begun"] < 10 else (0, 0, 0)


def poll(active):
    """The same answer as engine.Monitor.poll."""
    started = active.get("started", 0)
    out = {"state": "failed", "name": active["name"], "problem": "wgengine", "detail": "", "since": started,
           "address": active.get("address", ""), "rx": 0, "tx": 0}
    if not alive(active):
        if "module" not in active and time.time() - started < 30:
            out.update(state="connecting", problem=None)  # up() is still working
        return out
    found = numbers_now(active)
    if found is None:
        out.update(state="connecting", problem=None)
        return out
    hand, out["rx"], out["tx"] = found
    age = time.time() - hand
    if hand and _SEEN.get("key") != started:
        _SEEN.update(key=started, since=time.time())
        note("handshake completed")
    if hand and age < SILENCE:
        out.update(state="connected", problem=None, since=max(started, min(_SEEN["since"], time.time())))
    elif not hand and time.time() - started < WAIT:
        out.update(state="connecting", problem=None)
    else:
        out.update(state="retrying", problem="handshake")
        if _SEEN.get("silent") != (started, hand):
            _SEEN["silent"] = (started, hand)
            note("ERROR: the server does not answer")
    return out


def tunnel(active):
    """For the details screen: the same names as netinfo.tunnel."""
    return {"server_ip": active.get("server", ""), "proto": "UDP", "tls": "", "tls_cipher": "",
            "cipher": "ChaCha20-Poly1305", "certificate": "", "server_cn": "", "gateway": active.get("gateway", ""),
            "dns": ", ".join(active.get("dns") or []), "dev": IFACE,
            "engine": "WireGuard, " + ("kernel module" if active.get("module") else "wireguard-go")}
