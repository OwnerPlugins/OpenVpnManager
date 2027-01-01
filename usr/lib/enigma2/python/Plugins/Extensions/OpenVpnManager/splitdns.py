# -*- coding: utf-8 -*-
"""OpenVpnManager - the small DNS service behind the list of sites.

It runs as a program of its own (python3 splitdns.py <folder>), so a busy Enigma2 never stops the names of the box.
Every question of the box arrives here. When the name is in the list, the addresses of the answer get their own route
before the answer is given: no iptables, ipset or "ip rule" is needed, many images do not have them.

  only    the sites of the list use the VPN, everything else the normal line
  except  everything uses the VPN, the sites of the list the normal line
  learn   nothing changes, the names are only written down (learn.py); also with the other two, if split.learn exists

Files in the folder: split.json (written by the plugin), split.up (interface and DNS of the tunnel, written when it is
up), split.routes (what has to be removed at the end), split.ready, split.log.
No Enigma2 and no plugin imports here.
"""
import ipaddress
import json
import os
import re
import socket
import struct
import subprocess
import sys
import threading
import time

LISTEN = "127.0.0.77"  # an address of its own: 127.0.0.1 may belong to dnsmasq
MARK = "# OpenVpnManager"
MAX_SITES = 500
MAX_ROUTES = 4000
A, CNAME, AAAA, SVCB, HTTPS = 1, 5, 28, 64, 65


# ---------------------------------------------------------------- the list
def clean(text):
    """A site as people write it (https://www.site.com/page, *.site.com, 10.1.0.0/16) made simple; None if it is not one."""
    text = text.split("#")[0].strip().lower()
    text = re.sub(r"^[a-z][a-z0-9+.-]*://", "", text)
    try:
        net = ipaddress.ip_network(text.rstrip("/"), strict=False)
        return str(net.network_address) if net.prefixlen == 32 else str(net) if net.version == 4 and net.prefixlen > 7 else None
    except ValueError:
        pass
    if "@" in text:
        return None
    text = re.split(r"[/?:\s]", text)[0].strip(".")
    text = re.sub(r"^(\*\.|www\.)+", "", text)
    try:
        text = text.encode("idna").decode("ascii")
    except UnicodeError:
        return None
    if len(text) > 253 or not re.match(r"^([a-z0-9_]([a-z0-9_-]{0,61}[a-z0-9_])?\.)+[a-z][a-z0-9-]*[a-z0-9]$", text):
        return None
    return text


def parse(text):
    """The sites of a text file, one per line; without repetitions."""
    out = []
    for line in text.replace(",", "\n").replace(";", "\n").split("\n"):
        site = clean(line)
        if site and site not in out:
            out.append(site)
    return out[:MAX_SITES]


def is_net(site):
    return bool(re.match(r"^[\d./]+$", site))


def listed(name, names):
    """The name itself or one of its parents is in the set."""
    parts = name.lower().rstrip(".").split(".")
    return any(".".join(parts[i:]) in names for i in range(len(parts)))


# ---------------------------------------------------------------- DNS packets
def read_name(data, pos):
    """(name, position after it)"""
    out, end, jumps = [], None, 0
    while True:
        n = data[pos]
        if n & 0xC0 == 0xC0:
            end = pos + 2 if end is None else end
            pos = struct.unpack("!H", data[pos:pos + 2])[0] & 0x3FFF
            jumps += 1
            if jumps > 40:
                raise ValueError("loop")
            continue
        pos += 1
        if not n:
            return ".".join(out), pos if end is None else end
        out.append(data[pos:pos + n].decode("latin-1"))
        pos += n


def question(data):
    """(name, type, position after the question)"""
    if len(data) < 17 or struct.unpack("!H", data[4:6])[0] != 1:
        raise ValueError("question")
    name, pos = read_name(data, 12)
    return name, struct.unpack("!H", data[pos:pos + 2])[0], pos + 4


def addresses(data):
    """The IPv4 addresses of an answer."""
    pos, out = question(data)[2], []
    for _i in range(struct.unpack("!H", data[6:8])[0]):
        pos = read_name(data, pos)[1]
        kind, _cls, _ttl, size = struct.unpack("!HHIH", data[pos:pos + 10])
        pos += 10
        if kind == A and size == 4:
            out.append(socket.inet_ntoa(data[pos:pos + 4]))
        pos += size
    return out


def empty(data, code=0):
    """An answer without addresses. code 3: the name does not exist."""
    end = question(data)[2]
    flags = 0x8080 | (struct.unpack("!H", data[2:4])[0] & 0x0100) | code
    return data[:2] + struct.pack("!HHHHH", flags, 1, 0, 0, 0) + data[12:end]


def read_all(s, n):
    out = b""
    while len(out) < n:
        part = s.recv(n - len(out))
        if not part:
            raise OSError("closed")
        out += part
    return out


def ask(server, data, tcp=False, wait=2.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM if tcp else socket.SOCK_DGRAM)
    s.settimeout(wait)
    try:
        s.connect((server, 53))
        if tcp:
            s.sendall(struct.pack("!H", len(data)) + data)
            return read_all(s, struct.unpack("!H", read_all(s, 2))[0])
        s.send(data)
        end = time.time() + wait
        while time.time() < end:
            answer = s.recv(65535)
            if answer[:2] == data[:2] and len(answer) > 11:
                return answer
        raise socket.timeout("no answer")
    finally:
        s.close()


# ---------------------------------------------------------------- the service
class Service(object):
    def __init__(self, folder):
        self.folder = folder
        with open(self.path("split.json")) as f:
            self.conf = c = json.load(f)
        self.only = c["mode"] == "only"
        self.learn = c["mode"] == "learn"
        self.names = set(s for s in c["sites"] if not is_net(s))
        self.nets = [s for s in c["sites"] if is_net(s)]
        self.home, self.keep = c["home"], c.get("keep")
        self.server = c.get("server", "").lower()  # the VPN server itself must never wait for the VPN
        self.dev, self.dns, self.index = "", [], None
        self.routes, self.lock = {}, threading.RLock()
        self.slots = threading.BoundedSemaphore(48)
        self.seen = set()

    def path(self, name):
        return os.path.join(self.folder, name)

    def note(self, text):
        try:
            with open(self.path("split.log"), "a") as f:
                f.write("%s sites: %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), text))
        except OSError:
            pass

    # -------------------------------------------- routes
    @staticmethod
    def ip(*args):
        try:
            return subprocess.call(["ip"] + list(args), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10) == 0
        except (OSError, subprocess.SubprocessError):
            return False

    def tunnel_index(self):
        """Number of the interface of the tunnel, None when it is not there. After a reconnection it changes."""
        if not self.dev:
            self.read_up()
        try:
            with open("/sys/class/net/%s/ifindex" % self.dev) as f:
                return int(f.read()) if self.dev else None
        except (OSError, ValueError):
            return None

    def read_up(self):
        try:
            with open(self.path("split.up")) as f:
                rows = [x.split() for x in f if len(x.split()) == 2]
        except OSError:
            return
        self.dns = [] if self.keep else [v for k, v in rows if k == "dns" and is_net(v)]
        self.dev = next((v for k, v in rows if k == "dev"), "")

    def usable(self, net):
        n = ipaddress.ip_network(net, strict=False)
        return not (n.is_loopback or n.is_multicast or n.is_unspecified or n.is_link_local) and \
            net not in self.conf.get("ends", []) and net not in self.home and net != self.conf["gateway"]

    def add(self, net, extra=False):
        """The route of a site. extra: a DNS server, which is not a site."""
        with self.lock:
            if net in self.routes or len(self.routes) >= MAX_ROUTES or not extra and not self.usable(net):
                return
            text = net if "/" in net else net + "/32"
            if self.only or extra == "vpn":
                if not extra:
                    # if the tunnel disappears this second route stops the site, instead of letting it use the normal line
                    self.ip("route", "add", text, "dev", "lo", "metric", "500")
                    self.remember("%s dev lo" % text)
                ok = self.ip("route", "replace", text, "dev", self.dev)
                self.remember("%s dev %s" % (text, self.dev))
            else:
                ok = self.ip("route", "replace", text, "via", self.conf["gateway"], "dev", self.conf["dev"])
                self.remember("%s dev %s" % (text, self.conf["dev"]))
            self.routes[net] = extra
            if not ok:
                self.note("ERROR: no route for %s" % text)

    def remember(self, text):
        with open(self.path("split.routes"), "a") as f:
            f.write(text + "\n")

    def tunnel_up(self):
        """The first time, and again when the interface was created anew: its routes went away with it."""
        with self.lock:
            index = self.tunnel_index()
            if index is None or index == self.index:
                return index is not None
            old, self.routes = self.routes, {}
            self.read_up()
            self.index = index
            for d in self.dns:
                self.add(d, "vpn")
            if not self.only:
                for d in self.home:
                    if not ipaddress.ip_address(d).is_private and d not in self.dns:
                        self.add(d, "home")
            for net in self.nets + [n for n, extra in old.items() if not extra]:
                self.add(net)
            self.note("tunnel %s, DNS %s" % (self.dev, ", ".join(self.dns) or "of the home network"))
            return True

    # -------------------------------------------- questions
    def answer(self, data, tcp):
        name, kind, _end = question(data)
        if kind == A and os.path.exists(self.path("split.learn")):
            with self.lock, open(self.path("split.names"), "a") as f:
                if f.tell() < 400000:
                    f.write(name.lower() + "\n")
        if self.learn:
            return self.forward(self.home, data, tcp) or empty(data, 2)
        found = listed(name, self.names)
        up = self.tunnel_up()
        inside = found == self.only and name.lower() != self.server
        if inside and not up:
            if self.only:
                return empty(data, 3)  # not SERVFAIL: the box would ask its normal DNS
            inside = False
        if inside and kind in (AAAA, SVCB, HTTPS):
            return empty(data)  # the tunnel is IPv4: an IPv6 address would go around it
        out = self.forward((self.dns or self.home) if inside else self.home, data, tcp)
        if out is None:
            return empty(data, 3 if inside and self.only else 2)
        if found:
            if name not in self.seen and len(self.seen) < 1000:
                self.seen.add(name)
                self.note("%s -> %s" % (name, "VPN" if self.only else "normal line"))
            for a in addresses(out):
                self.add(a)
        return out

    @staticmethod
    def forward(servers, data, tcp):
        """Three rounds: a packet may get lost, above all when the tunnel has just come up. In all less than the time the box
        waits for this service (see PATIENCE), or it would ask the normal DNS about a site of the list."""
        end = time.monotonic() + PATIENCE - 0.8
        for wait in (1.4, 1.4, 1.4):
            for server in servers:
                left = end - time.monotonic()
                if left < 0.2:
                    return None
                try:
                    return ask(server, data, tcp, min(wait, left))
                except socket.timeout:
                    continue
                except (OSError, ValueError):
                    time.sleep(0.1)
        return None

    def serve(self, data, reply, tcp=False):
        try:
            out = self.answer(data, tcp)
        except (ValueError, IndexError, struct.error):
            return
        except Exception as e:
            self.note("ERROR: %r" % e)
            return
        finally:
            self.slots.release()
        try:
            reply(out)
        except OSError:
            pass

    def udp_loop(self, s):
        while True:
            try:
                data, who = s.recvfrom(4096)
            except OSError:
                continue
            self.slots.acquire()
            threading.Thread(target=self.serve, args=(data, lambda out, w=who: s.sendto(out, w)), daemon=True).start()

    def tcp_loop(self, s):
        while True:
            try:
                c, _who = s.accept()
            except OSError:
                continue
            self.slots.acquire()
            threading.Thread(target=self.tcp_one, args=(c,), daemon=True).start()

    def tcp_one(self, c):
        c.settimeout(5)
        try:
            data = read_all(c, struct.unpack("!H", read_all(c, 2))[0])
        except (OSError, struct.error):
            self.slots.release()
            c.close()
            return
        self.serve(data, lambda out: c.sendall(struct.pack("!H", len(out)) + out), True)
        c.close()

    def keep_resolv(self):
        """A renewed DHCP address may rewrite resolv.conf: from then on the list would not work."""
        path = self.conf["resolv"]
        try:
            with open(path) as f:
                now = f.read()
        except OSError:
            return
        if not os.path.exists(path + ".openvpnmanager") or now.startswith(MARK):
            return
        found = [x for x in re.findall(r"^\s*nameserver\s+([\d.]+)\s*$", now, re.M) if x != LISTEN]
        self.home = found or self.home
        with open(path + ".openvpnmanager", "w") as f:
            f.write(now)
        with open(path, "w") as f:
            f.write(resolv_text(self.home))
        self.note("the DNS settings of the box were rewritten: put back")

    def run(self):
        u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        t = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        t.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        u.bind((LISTEN, 53))
        t.bind((LISTEN, 53))
        t.listen(16)
        for loop, s in ((self.udp_loop, u), (self.tcp_loop, t)):
            threading.Thread(target=loop, args=(s,), daemon=True).start()
        with open(self.path("split.ready"), "w") as f:
            f.write("%d" % os.getpid())
        n = 0
        while True:
            time.sleep(1)
            n += 1
            try:
                with open(self.path("split.json")) as f:
                    if json.load(f)["id"] != self.conf["id"]:
                        return
            except (OSError, ValueError, KeyError):
                return  # the plugin has disconnected
            if self.learn:
                continue
            self.tunnel_up()
            if n % 5 == 0:
                self.keep_resolv()


PATIENCE = 5  # seconds the box waits for this service


def resolv_text(home):
    """This service first; the DNS of the network only if it ever stops answering."""
    return MARK + "\noptions timeout:%d attempts:2\n" % PATIENCE + "".join("nameserver %s\n" % s for s in [LISTEN] + home[:2])


if __name__ == "__main__":
    service = Service(sys.argv[1])
    try:
        service.run()
    except Exception as err:
        service.note("ERROR: %s" % err)
        sys.exit(1)
