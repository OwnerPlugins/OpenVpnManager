# -*- coding: utf-8 -*-
"""OpenVpnManager - the VPN side: no Enigma2 imports here, so it can be tested on a PC.
OpenVPN is handled here, WireGuard in wireguard.py; the rest of the plugin only talks to this module.

Profiles live in /etc/enigma2/openvpnmanager/profiles/<name>/ (root only):
  client.ovpn  the imported configuration, cleaned (see DROP); wireguard.conf for a WireGuard profile
  login.txt    username and password, two lines
  keypass.txt  passphrase of an encrypted private key
  ...          certificates and keys used by client.ovpn
OpenVPN is started directly: /etc/openvpn and its init script are never touched.
"""
import json
import os
import re
import shutil
import signal
import stat
import subprocess
import threading
import time
import zipfile

from .debug import log, state as debug_state

PLUGIN_DIR = os.path.dirname(os.path.abspath(__file__))
PROFILES = "/etc/enigma2/openvpnmanager/profiles"
RUN_DIR = "/run/openvpnmanager" if os.path.isdir("/run") else "/tmp/openvpnmanager"
RESOLV = "/etc/resolv.conf"
CONF, LOGIN, KEYPASS = "client.ovpn", "login.txt", "keypass.txt"

# options that name a file: it is copied into the profile
FILES = ("ca", "cert", "key", "dh", "pkcs12", "secret", "tls-auth", "tls-crypt", "tls-crypt-v2",
         "extra-certs", "crl-verify", "auth-user-pass", "askpass")
# left out of imported configurations: options that run programs as root or load libraries,
# the ones OpenVpnManager sets by itself, and the Windows-only ones
DROP = frozenset("""
up down up-delay down-pre up-restart route-up route-pre-down ipchange client-connect client-disconnect
learn-address auth-user-pass-verify client-crresponse tls-verify tls-export-cert dns-updown plugin script-security
iproute engine providers pkcs11-providers config cd chroot tmp-dir setcon
daemon log log-append status status-version writepid syslog verb mute user group nice mlock
management management-client management-hold management-query-passwords management-log-cache
management-query-proxy management-query-remote management-signal management-forget-disconnect
management-up-down management-external-key management-external-cert management-client-auth
management-client-user management-client-group
route-method register-dns block-outside-dns dhcp-renew dhcp-release dhcp-pre-release ip-win32 win-sys
tap-sleep show-net-up service pause-exit windows-driver keysize
""".split())
LOGIN_NAMES = ("pass.file", "login.txt", "auth.txt", "pass.txt", "pass.key", "login.conf", "openvpnauth",
               "credentials.txt", "userpass.txt")
MAX_FILE = 512 * 1024


class VpnError(Exception):
    """code: one of the keys of texts.ERRORS; detail: file name, option..."""

    def __init__(self, code, detail=""):
        Exception.__init__(self, "%s %s" % (code, detail))
        self.code, self.detail = code, detail


# the default buffers (160 KB on many boxes) overflow at 20-150 Mbps: packets are lost and the speed collapses.
# The kernel lowers these values by itself to its maximum.
BUFFERS = (("rcvbuf", 2097152), ("sndbuf", 1048576), ("txqueuelen", 1000))


# ---------------------------------------------------------------- files
def private_dir(path):
    os.makedirs(path, exist_ok=True)
    os.chmod(path, 0o700)
    return path


def write_private(path, data):
    if not isinstance(data, bytes):
        data = data.encode("utf-8")
    tmp = path + ".new"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(data)
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)


def read_text(path, limit=MAX_FILE):
    try:
        with open(path, "rb") as f:
            return to_text(f.read(limit))
    except OSError:
        return ""


def to_text(data):
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):  # saved by a Windows program
        return data.decode("utf-16", "replace").replace("\r\n", "\n").replace("\r", "\n")
    for enc in ("utf-8-sig", "latin-1"):
        try:
            return data.decode(enc).replace("\r\n", "\n").replace("\r", "\n")
        except UnicodeDecodeError:
            pass
    return ""


def safe_name(name):
    name = re.sub(r"[^\w .()+-]", "_", name, flags=re.UNICODE).strip(" .")
    return name[:60] or "vpn"


# ---------------------------------------------------------------- reading a configuration
_OPTION = re.compile(r'^\s*(?:--)?([A-Za-z0-9-]+)(?:\s+(.*?))?\s*$')
_FIRST = re.compile(r'^(?:"([^"]*)"|\'([^\']*)\'|(\S+))\s*(.*)$')
_OPEN = re.compile(r'^\s*<([a-z0-9-]+)>\s*$')


def walk(text):
    """Yields (kind, name, value): ("opt", option, arguments), ("inline", tag, content), ("raw", "", line).
    <connection> blocks hold normal options, so only their tags are raw."""
    tag, body = None, []
    for line in text.split("\n"):
        if tag:
            if line.strip() == "</%s>" % tag:
                yield "inline", tag, "\n".join(body)
                tag, body = None, []
            else:
                body.append(line)
            continue
        m = _OPEN.match(line)
        if m and m.group(1) != "connection":
            tag = m.group(1)
            continue
        s = line.strip()
        if m or s == "</connection>":
            yield "raw", "", s
            continue
        if not s or s[0] in "#;":
            continue
        m = _OPTION.match(s)
        if m:
            yield "opt", m.group(1), re.split(r'\s[#;]', m.group(2) or "")[0].strip()
    if tag:
        raise VpnError("broken", "<%s>" % tag)


def first_arg(value):
    m = _FIRST.match(value or "")
    if not m:
        return "", ""
    return (m.group(1) or m.group(2) or m.group(3) or ""), m.group(4)


def is_config(text):
    """An OpenVPN client configuration (not a server one, not WireGuard)."""
    return bool(re.search(r"^\s*remote\s+\S", text, re.M) and
                re.search(r"^\s*(client|tls-client|pull|secret|<secret>|ifconfig)\b", text, re.M))


def login_pair(text):
    lines = [x.strip() for x in text.split("\n") if x.strip()]
    return lines if len(lines) == 2 and all(len(x) < 256 for x in lines) else None


# ---------------------------------------------------------------- where configurations come from
class Folder(object):
    def __init__(self, path):
        self.path = path

    def read(self, name):
        with open(name, "rb") as f:
            return f.read(MAX_FILE)

    def find(self, near, base):
        folder = os.path.dirname(near)
        try:
            for f in os.listdir(folder):
                full = os.path.join(folder, f)
                if f.lower() == base.lower() and os.path.isfile(full):
                    return full
        except OSError:
            pass
        return None


class Zip(object):
    def __init__(self, path):
        self.path = path
        with zipfile.ZipFile(path) as z:
            self.names = [i.filename for i in z.infolist()
                          if not i.filename.endswith("/") and i.file_size <= MAX_FILE and "__MACOSX" not in i.filename]

    def read(self, name):
        with zipfile.ZipFile(self.path) as z:
            return z.read(name)

    def find(self, near, base):
        same = [n for n in self.names if n.replace("\\", "/").split("/")[-1].lower() == base.lower()]
        same.sort(key=lambda n: os.path.dirname(n) != os.path.dirname(near))
        return same[0] if same else None


class Found(object):
    """A configuration that can be imported."""

    def __init__(self, source, name, text):
        self.source, self.name = source, name
        self.title = safe_name(os.path.splitext(os.path.basename(name.replace("\\", "/")))[0])
        self.place = source.path if isinstance(source, Zip) else os.path.dirname(name)
        self.wireguard = wireguard.is_config(text)
        self.server, self.proto = (wireguard.server_of if self.wireguard else server_of)(text)


def server_of(text):
    host = port = proto = ""
    try:
        for kind, name, value in walk(text):
            if kind != "opt":
                continue
            p = value.split()
            if name == "remote" and p and not host:
                host = p[0]
                port = p[1] if len(p) > 1 else ""
                proto = p[2] if len(p) > 2 else proto
            elif name == "port" and p and not port:
                port = p[0]
            elif name == "proto" and p and not proto:
                proto = p[0]
    except VpnError:
        pass
    return host, "%s %s" % ("TCP" if proto.startswith("tcp") else "UDP", port or "1194")


SCAN = ("/tmp", "/home/root", "/media/hdd/vpn", "/media/usb", "/media/hdd", "/media/mmc", "/media/sda1",
        "/media/sdb1", "/etc/openvpn")
SKIP = frozenset(("movie", "movies", "timeshift", "picon", "picons", "epg", "backup", "imagebackups", "swapfile",
                  "lost+found", "node_modules", "proc", "sys"))


def scan(places=SCAN, depth=3, limit=6000):
    """Looks for configurations and zip files. Slow on big disks: run it in a thread."""
    out, seen, count = [], set(), 0
    for place in places:
        root = os.path.realpath(place)
        if not os.path.isdir(root):
            continue
        for base, dirs, files in os.walk(root):
            level = 0 if base == root else base[len(root):].count("/")
            dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d.lower() not in SKIP) if level < depth else []
            if base in (PROFILES, RUN_DIR) or base.startswith((PROFILES + "/", RUN_DIR + "/")):
                continue
            for f in sorted(files):
                count += 1
                if count > limit:
                    return out
                full = os.path.join(base, f)
                if full in seen or not f.lower().endswith((".ovpn", ".conf", ".zip")):
                    continue
                seen.add(full)
                try:
                    out.extend(inspect(full))
                except (OSError, ValueError, zipfile.BadZipFile, RuntimeError):
                    pass
    return out


def inspect(path):
    """[Found] of one file (.ovpn, .conf or .zip)."""
    if path.lower().endswith(".zip"):
        if os.path.getsize(path) > 50 * 1024 * 1024:
            return []
        source = Zip(path)
        names = [n for n in source.names if n.lower().endswith((".ovpn", ".conf"))]
    else:
        source, names = Folder(os.path.dirname(path)), [path]
    out = []
    for n in names[:1000]:
        text = to_text(source.read(n))
        if wireguard.is_config(text) or is_config(text):
            out.append(Found(source, n, text))
    return out


# ---------------------------------------------------------------- profiles
class Profile(object):
    def __init__(self, name):
        self.name = name
        self.dir = os.path.join(PROFILES, name)
        self.uses_login = self.uses_keypass = False
        self.wireguard = self.has(wireguard.CONF)
        self.conf = wireguard.CONF if self.wireguard else CONF
        self.kind = "WireGuard" if self.wireguard else "OpenVPN"
        text = read_text(os.path.join(self.dir, self.conf))
        if self.wireguard:
            self.server, self.proto = wireguard.server_of(text)
            return
        self.server, self.proto = server_of(text)
        for kind, opt, value in walk(text):
            self.uses_login |= kind == "opt" and opt == "auth-user-pass"
            self.uses_keypass |= kind == "opt" and opt == "askpass"

    def has(self, name):
        return os.path.isfile(os.path.join(self.dir, name))

    def needs_login(self):
        return self.uses_login and not self.has(LOGIN)

    def needs_keypass(self):
        return self.uses_keypass and not self.has(KEYPASS)

    def username(self):
        return (login_pair(read_text(os.path.join(self.dir, LOGIN))) or [""])[0]

    def set_login(self, user, password):
        write_private(os.path.join(self.dir, LOGIN), "%s\n%s\n" % (user, password))

    def set_keypass(self, password):
        write_private(os.path.join(self.dir, KEYPASS), password + "\n")

    @property
    def favourite(self):
        return self.has("favourite")

    def set_favourite(self, on):
        path = os.path.join(self.dir, "favourite")
        if on:
            write_private(path, "")
        elif self.favourite:
            os.remove(path)

    def rename(self, name):
        name = safe_name(name)
        target = os.path.join(PROFILES, name)
        if name == self.name:
            return name
        if os.path.exists(target):
            raise VpnError("exists", name)
        os.rename(self.dir, target)
        return name

    def delete(self):
        shutil.rmtree(self.dir)


def is_profile(name):
    return any(os.path.isfile(os.path.join(PROFILES, name, c)) for c in (CONF, wireguard.CONF))


def profiles():
    out = []
    try:
        names = os.listdir(PROFILES)
    except OSError:
        return out
    for n in sorted(names, key=lambda s: s.lower()):
        if is_profile(n):
            try:
                out.append(Profile(n))
            except VpnError:
                pass
    return out


def new_folder(title, other):
    """Folder of a profile; other: the configuration of the other type, if the same name had it."""
    private_dir(os.path.dirname(PROFILES))
    private_dir(PROFILES)
    folder = private_dir(os.path.join(PROFILES, title))
    if os.path.exists(os.path.join(folder, other)):
        os.remove(os.path.join(folder, other))
    return folder


def import_found(found):
    """Copies a configuration and its files into a profile. Importing the same name again updates it
    and keeps the saved login."""
    source, near = found.source, found.name
    text = to_text(source.read(near))
    if found.wireguard:
        clean = wireguard.dump(wireguard.parse(text))
        folder = new_folder(found.title, CONF)
        write_private(os.path.join(folder, wireguard.CONF), clean)
        log("imported %s: WireGuard" % found.title)
        return Profile(found.title)
    if not is_config(text):
        raise VpnError("broken", found.title)
    lines, files, login, missing, key_text = [], {}, None, [], ""
    has_login = has_askpass = False
    for kind, name, value in walk(text):
        if kind == "raw":
            lines.append(value)
        elif kind == "inline":
            if name == "auth-user-pass":
                has_login, login = True, login_pair(value)
            else:
                if name == "key":
                    key_text = value
                lines += ["<%s>" % name, value, "</%s>" % name]
        elif name in DROP:
            continue
        elif name == "ns-cert-type":  # removed from OpenVPN 2.5
            lines.append("remote-cert-tls " + (value or "server"))
        elif name in FILES:
            ref, rest = first_arg(value)
            if name == "auth-user-pass":
                has_login = True
                names = ([os.path.basename(ref.replace("\\", "/"))] if ref else []) + list(LOGIN_NAMES)
                for n in names:
                    path = source.find(near, n)
                    login = login_pair(to_text(source.read(path))) if path else None
                    if login:
                        break
                if not login and isinstance(source, Zip):  # next to the zip, not inside
                    login = login_pair(read_text(os.path.join(os.path.dirname(source.path), LOGIN)))
                continue
            if name == "askpass":
                has_askpass = True
                path = source.find(near, os.path.basename(ref.replace("\\", "/"))) if ref else None
                if path:
                    files[KEYPASS] = source.read(path)
                continue
            if not ref or ref == "[inline]":
                if ref:
                    continue  # the inline block follows
                raise VpnError("broken", name)
            base = os.path.basename(ref.replace("\\", "/"))
            path = source.find(near, base)
            if not path:
                missing.append(base)
                continue
            data = source.read(path)
            if name != "pkcs12":
                data = data.replace(b"\r\n", b"\n")
            if name == "key":
                key_text = to_text(data)
            stored = safe_name(base)
            if stored in (CONF, LOGIN, KEYPASS):
                stored = "file_" + stored
            files[stored] = data
            lines.append('%s "%s"%s' % (name, stored, " " + rest if rest else ""))
        else:
            lines.append(("%s %s" % (name, value)).rstrip())
    if missing:
        raise VpnError("missing", ", ".join(missing))
    if has_login:
        lines.append("auth-user-pass %s" % LOGIN)
    if has_askpass or "ENCRYPTED" in key_text:
        lines.append("askpass %s" % KEYPASS)
    folder = new_folder(found.title, wireguard.CONF)
    for n, data in files.items():
        write_private(os.path.join(folder, n), data)
    write_private(os.path.join(folder, CONF), "\n".join(lines) + "\n")
    p = Profile(found.title)
    log("imported %s: %s, files %s" % (found.title, p.proto, sorted(files)))
    if login:
        p.set_login(*login)
    return p


# ---------------------------------------------------------------- openvpn on this box
def binary():
    for p in ("/usr/sbin/openvpn", "/usr/bin/openvpn", "/sbin/openvpn", "/usr/local/sbin/openvpn"):
        if os.path.exists(p):
            return p
    return None


_VERSION = {}


TUN = "/dev/net/tun"


def tun_ready():
    """The file alone is not enough: some images create it also when the driver is not loaded."""
    return os.path.exists(TUN) and bool(re.search(r"^\s*\d+ tun$", read_text("/proc/misc"), re.M))


def load_tun():
    """Loads the network driver: some images do not do it after a restart. Returns True if it is there."""
    if tun_ready():
        return True
    for command in ("modprobe", "/sbin/modprobe", "/usr/sbin/modprobe"):
        try:
            if not subprocess.run([command, "tun"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15).returncode:
                break
        except (OSError, subprocess.SubprocessError):
            pass
    end = time.monotonic() + 3  # the file may appear a moment later
    while time.monotonic() < end and not tun_ready():
        time.sleep(0.1)
    if not os.path.exists(TUN) and re.search(r"^\s*200 tun$", read_text("/proc/misc"), re.M):
        try:  # the driver is there, only its file is missing
            private_dir(os.path.dirname(TUN))
            os.chmod(os.path.dirname(TUN), 0o755)
            os.mknod(TUN, 0o600 | stat.S_IFCHR, os.makedev(10, 200))
        except OSError:
            pass
    log("tun: driver loaded now: %s" % tun_ready())
    return os.path.exists(TUN)


def version():
    b = binary()
    if b and b not in _VERSION:
        try:
            out = subprocess.run([b, "--version"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=10).stdout
            m = re.search(r"OpenVPN (\d+)\.(\d+)", out.decode("utf-8", "replace"))
            _VERSION[b] = (int(m.group(1)), int(m.group(2))) if m else (2, 5)
        except (OSError, subprocess.SubprocessError):
            return (2, 5)
    return _VERSION.get(b, (0, 0))


def runtime_config(text, ver):
    """Adapts the ciphers to the installed OpenVPN: old configurations work on 2.6+, new ones on 2.4.
    Larger network buffers, unless the configuration has its own values (0 = default of the system)."""
    opts = {}
    for kind, name, value in walk(text):
        if kind == "opt":
            opts.setdefault(name, value)
    small = [(n, v) for n, v in BUFFERS if opts.get(n, "0").strip() in ("", "0")]
    skip = re.compile(r"^\s*(%s)\b" % "|".join(n for n, _v in small)) if small else None
    out, extra, tag = [], ["%s %d" % x for x in small], None
    for line in text.split("\n"):
        m = _OPEN.match(line)
        if tag:
            if line.strip() == "</%s>" % tag:
                tag = None
        elif m and m.group(1) != "connection":
            tag = m.group(1)
        elif skip and skip.match(line):
            continue
        elif ver < (2, 5):
            if "data-ciphers-fallback" in opts and re.match(r"^\s*cipher\s", line):
                continue
            line = re.sub(r"^\s*data-ciphers-fallback\s", "cipher ", line)
            line = re.sub(r"^\s*data-ciphers\s", "ncp-ciphers ", line)
        out.append(line)
    cipher = opts.get("cipher", "")
    if ver >= (2, 5) and cipher and cipher.lower() != "none" and "data-ciphers" not in opts and "ncp-ciphers" not in opts:
        good = ["AES-256-GCM", "AES-128-GCM"]
        extra.append("data-ciphers " + ":".join(good + ([cipher] if cipher.upper() not in good else [])))
        if "data-ciphers-fallback" not in opts:
            extra.append("data-ciphers-fallback " + cipher)
    return "\n".join(extra + out)


def without_default_route(text):
    """Only the sites of a list go into the tunnel: the configuration must not send everything there."""
    return "\n".join(x for x in text.split("\n") if not re.match(
        r"^\s*(redirect-gateway|redirect-private|route-ipv6|route\s+(0|128)\.0\.0\.0)\b", x))


def _run(name):
    return os.path.join(RUN_DIR, name)


def _cmdline(pid):
    try:
        with open("/proc/%s/cmdline" % pid, "rb") as f:
            return f.read().decode("utf-8", "replace").split("\0")
    except OSError:
        return []


def our_pid():
    pid = read_text(_run("openvpn.pid"), 32).strip()
    if pid.isdigit() and _run("active.ovpn") in _cmdline(pid):
        return int(pid)
    return None


def active():
    """The connection started by the plugin, as written in active.json; {} when there is none."""
    try:
        return json.loads(read_text(_run("active.json")) or "{}")
    except ValueError:
        return {}


def running():
    """Is a VPN of this plugin on, whatever its type? (also while it is still connecting)"""
    a = active()
    return wireguard.alive(a) if a.get("kind") == "wireguard" else bool(our_pid())


def carries_all():
    """Is a VPN on, and does the whole traffic use it? (not only the sites of a list)"""
    return running() and active().get("split") != "only"


def other_pids():
    """OpenVPN processes not started by OpenVpnManager (old plugin, init script)."""
    out = []
    for pid in os.listdir("/proc"):
        if pid.isdigit():
            cmd = _cmdline(pid)
            if os.path.basename(cmd[0] if cmd else "") == "openvpn" and _run("active.ovpn") not in cmd:
                out.append(int(pid))
    return out


def _stop(pids):
    for sig, wait in ((signal.SIGTERM, 6.0), (signal.SIGKILL, 1.0)):
        for p in pids:
            try:
                os.kill(p, sig)
            except OSError:
                pass
        end = time.time() + wait
        while time.time() < end:
            pids = [p for p in pids if _cmdline(p) and _cmdline(p)[0]]
            if not pids:
                return
            time.sleep(0.1)


def stop_others():
    """Stops them and removes the init script from the start-up, or they would come back at the next boot."""
    if os.path.exists("/etc/init.d/openvpn"):
        for cmd in (["/etc/init.d/openvpn", "stop"], ["update-rc.d", "-f", "openvpn", "remove"]):
            try:
                subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20)
            except (OSError, subprocess.SubprocessError):
                pass
    _stop(other_pids())


def restore_dns():
    """Same as dns.sh down: also used when OpenVPN was killed or the box lost power."""
    text, saved = read_text(RESOLV), read_text(BACKUP)
    if text.startswith(MARK) or left_by_us(text):
        if not dns_of(saved):  # after a power cut the copy may be empty or missing: better the router than nothing
            gateway = wireguard.default_route()[0]
            saved = "nameserver %s\n" % gateway if gateway else ""
        if saved:
            write_safe(RESOLV, saved)
    for path in (BACKUP, _run(WRITTEN)):
        try:
            os.remove(path)
        except OSError:
            pass


BACKUP, MARK, WRITTEN = RESOLV + ".openvpnmanager", "# OpenVpnManager", "resolv.ours"


def dns_of(text):
    return re.findall(r"^\s*nameserver\s+(\S+)", text, re.M)


def left_by_us(text):
    """Without our mark, but with the DNS servers of the VPN: the network settings of the image were saved while it was on."""
    return bool(dns_of(text)) and dns_of(text) == dns_of(read_text(_run(WRITTEN)))


def write_safe(path, text):
    """On the disk for real: a power cut must not leave an empty file. The file is not replaced, it may be a link."""
    with open(path, "w") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())


def write_dns(servers):
    """Same as dns.sh up, for WireGuard."""
    restore_dns()
    write_safe(BACKUP, read_text(RESOLV))
    wait = "timeout:5 attempts:2" if "127.0.0.77" in servers else "timeout:2 attempts:3"  # see splitdns.PATIENCE
    text = MARK + "\noptions %s\n" % wait + "".join("nameserver %s\n" % s for s in servers)
    write_private(_run(WRITTEN), text)
    write_safe(RESOLV, text)


_CHANGED = [None]


def guard_dns():
    """The router or the network settings of the image write their DNS servers again while the VPN is on: ours come back, and
    theirs are kept for later. With a list of sites the service does the same."""
    ours = read_text(_run(WRITTEN))
    if not ours or active().get("split") or not _LOCK.acquire(False):  # busy: next time
        return
    try:
        text = read_text(RESOLV)
        changed = running() and not text.startswith(MARK)
        # seen twice, some seconds apart: once may be the moment when OpenVPN itself is writing or putting back the file
        if changed and _CHANGED[0] == text:
            if dns_of(text) and not left_by_us(text):
                write_safe(BACKUP, text)
            write_safe(RESOLV, ours)
            log("dns: written again by the box, the one of the VPN is back")
            changed = False
        _CHANGED[0] = text if changed else None
    finally:
        _LOCK.release()


def trim_log(limit=2 * 1024 * 1024):
    """The log is in memory: a VPN that tries again for days must not fill it. The beginning is kept: it tells the encryption used."""
    path = _run("openvpn.log")
    try:
        if os.path.getsize(path) > limit:
            os.truncate(path, 200000)
    except OSError:
        pass


def valid_ip(text):
    p = text.strip().split(".")
    return len(p) == 4 and all(x.isdigit() and int(x) < 256 for x in p) and p[0] != "0"


_LOCK = threading.RLock()
CLOSING = threading.Event()


def one_change():
    return _LOCK


def one_at_a_time(fn):
    """The screens and the watcher may ask for a change of the VPN in the same moment."""
    def call(*args, **kwargs):
        with _LOCK:
            return fn(*args, **kwargs)
    return call


@one_at_a_time
def connect(name, dns="vpn", servers=(), automatic=False):
    """Starts the VPN of a profile. dns: vpn (from the server), custom (servers) or keep.
    automatic: started by the plugin after a drop; if it fails the block stays."""
    profile = Profile(name)
    b = binary()
    if not b and not profile.wireguard:
        raise VpnError("no_openvpn")
    others.check(profile)
    unfinished()
    # with the block on, nothing goes out also while one VPN takes the place of another
    disconnect(manual=False, keep_block=True)
    private_dir(RUN_DIR)
    try:
        others.keep(split.mode_of(profile) != "only")
        name = _connect(profile, b, dns, servers, block.allow([profile.server]) if block.on() else {})
        others.keep()
        return name
    except Exception:
        if not automatic:
            block.stop()  # chosen by hand and wrong: the box must not stay without internet
        raise


def _connect(profile, b, dns, servers, addresses):
    name = profile.name
    if profile.wireguard:
        write_private(_run("openvpn.log"), "")
        log("connect %s: WireGuard, dns %s" % (name, dns))
        mode = split.start(profile, dns, servers)
        try:
            return wireguard.up(name, block.pin(read_text(os.path.join(profile.dir, profile.conf)), addresses), dns, servers, mode)
        except Exception:
            split.stop()
            restore_dns()
            raise
    load_tun()
    ver = version()
    mode = split.start(profile, dns, servers)
    text = block.pin(runtime_config(read_text(os.path.join(profile.dir, CONF)), ver), addresses)
    if mode == "only":
        text = without_default_route(text)
    write_private(_run("active.ovpn"), text)
    write_private(_run("active.json"), json.dumps({"name": name, "started": time.time(),
                                                   "split": mode if mode != "all" else ""}))
    write_private(_run("dns.conf"), " ".join(s for s in servers if valid_ip(s)) if dns == "custom" else "")
    write_private(_run("openvpn.log"), "")
    cmd = [b, "--cd", profile.dir, "--config", _run("active.ovpn"), "--daemon", "openvpnmanager",
           "--writepid", _run("openvpn.pid"), "--log-append", _run("openvpn.log"), "--verb", "4" if debug_state["on"] else "3"]
    if mode == "only":
        for option in ("redirect-gateway", "redirect-private", "route 0.0.0.0", "route 128.0.0.0", "route-ipv6"):
            cmd += ["--pull-filter", "ignore", option]
    if mode != "only" and not wireguard.IPV6[0] and not wireguard.default_route6()[0]:
        # some servers send the IPv6 routes without an address: without IPv6 at home, programs would only wait for nothing.
        # With IPv6 at home they stay: they keep it from going out unprotected
        for net in ("2000::/3", "::/0", "::/1", "8000::/1"):
            cmd += ["--pull-filter", "ignore", "route-ipv6 " + net]
    if dns != "keep" or mode != "all":
        hook = os.path.join(PLUGIN_DIR, "dns.sh")
        cmd += ["--script-security", "2", "--route-up", "/bin/sh " + hook, "--down", "/bin/sh " + hook]
    if ver >= (2, 7):
        cmd += ["--dns-updown", "disable"]
    log("connect %s: OpenVPN %s, dns %s, %s" % (name, ".".join(map(str, ver)), dns, " ".join(cmd)))
    r = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30)
    log("openvpn started, exit code %d" % r.returncode)
    if r.returncode:
        with open(_run("openvpn.log"), "ab") as f:
            f.write(r.stdout)
    return name


@one_at_a_time
def disconnect(manual=True, keep_block=False):
    learn.stop(keep=True)
    now = active()
    pid = our_pid()
    try:  # first of all, or for a moment the VPN looks like one that has dropped
        os.remove(_run("active.json"))
    except OSError:
        pass
    if now.get("kind") == "wireguard":
        log("disconnect, WireGuard")
        wireguard.down(now)
        wireguard.note("disconnected")
    elif pid:
        log("disconnect, pid %d" % pid)
        _stop([pid])
    split.stop()
    restore_dns()
    others.forget()
    block.stop6()
    if not keep_block:
        block.stop()
    for n in ("openvpn.pid", "active.json", "active.ovpn"):
        try:
            os.remove(_run(n))
        except OSError:
            pass
    if manual:  # a GUI restart must not reconnect; RUN_DIR is empty again after a reboot
        private_dir(RUN_DIR)
        write_private(_run("manual_off"), "")
    elif os.path.exists(_run("manual_off")):
        os.remove(_run("manual_off"))


# ---------------------------------------------------------------- state
PROBLEMS = (
    ("auth", r"AUTH_FAILED|auth-failure"),
    ("resolve", r"Cannot resolve host"),
    ("cert", r"VERIFY ERROR|certificate verify failed|ca md too weak|CA signature digest algorithm too weak"),
    ("keypass", r"private key password|bad decrypt|Cannot load private key"),
    ("tun", r"Cannot open TUN/TAP|/dev/net/tun|Cannot allocate TUN"),
    ("cipher", r"ailed to negotiate cipher|Unsupported cipher|Cipher .* not supported"),
    ("options", r"Options error|Unrecognized option"),
    ("server", r"TLS key negotiation failed|TLS handshake failed|Connection refused|timed out|No route to host|"
               r"Network is unreachable|Connection reset"),
)
_TIME = (re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)"), "%Y-%m-%d %H:%M:%S",
         re.compile(r"^(\w{3} \w{3} +\d+ \d\d:\d\d:\d\d \d{4})"), "%a %b %d %H:%M:%S %Y")


def _line_time(line):
    for rx, fmt in (_TIME[:2], _TIME[2:]):
        m = rx.match(line)
        if m:
            try:
                return time.mktime(time.strptime(m.group(1), fmt))
            except ValueError:
                pass
    return time.time()


class Monitor(object):
    """Follows the OpenVPN log and answers: off, connecting, connected, retrying or failed."""

    def __init__(self):
        self.reset()

    def reset(self):
        self.key, self.pos, self.rest = None, 0, ""
        self.up, self.since, self.problem, self.detail, self.dev, self.address = False, 0, None, "", None, ""
        self.was_up = self.seen = False

    def _feed(self, line):
        if "Initialization Sequence Completed" in line:
            self.up, self.was_up, self.since, self.problem = True, True, _line_time(line), None
            return
        if "process restarting" in line or "Restart pause" in line or "process exiting" in line:
            self.up = False
        m = re.search(r"(?:TUN/TAP|DCO) device (\S+) opened", line)
        if m:
            self.dev = m.group(1)
        m = re.search(r"net_addr_v4_add: ([\d.]+)|ifconfig \S+ ([\d.]+)|addr add dev \S+ (?:local )?([\d.]+)", line)
        if m:
            self.address = m.group(1) or m.group(2) or m.group(3)
        if not self.up:
            for code, rx in PROBLEMS:
                if re.search(rx, line):
                    # the first cause is the useful one: later lines are its consequences
                    if self.problem in (None, "server", "resolve"):
                        self.problem, self.detail = code, re.sub(r"^.*?(?:us=\d+ |\d{4} |:\d\d )", "", line)[:160]
                    break

    def poll(self):
        now = active()
        name = now.get("name")
        if not name:
            self.reset()
            return {"state": "off", "name": None}
        if now.get("kind") == "wireguard":
            self.reset()
            return wireguard.poll(now)
        key = (name, now.get("started"))
        if key != self.key:
            self.reset()
            self.key = key
        try:
            with open(_run("openvpn.log"), "rb") as f:
                self.pos = min(self.pos, f.seek(0, 2))  # see trim_log
                f.seek(self.pos)
                data = f.read()
            self.pos += len(data)
        except OSError:
            data = b""
        parts = (self.rest + data.decode("utf-8", "replace")).split("\n")
        self.rest = parts.pop()
        for line in parts:
            self._feed(line)
        alive = our_pid()
        self.seen |= bool(alive)
        if not alive:
            # openvpn needs a moment to write its pid after the start
            young = time.time() - now.get("started", 0) < 3 and not self.problem and not self.seen
            state = "connecting" if young else "failed"
        elif self.up:
            state = "connected"
        else:
            state = "retrying" if self.was_up or self.problem else "connecting"
        rx = tx = 0
        if self.dev and state == "connected":
            try:
                rx, tx = [int(read_text("/sys/class/net/%s/statistics/%s_bytes" % (self.dev, d), 40)) for d in ("rx", "tx")]
            except ValueError:
                pass
        return {"state": state, "name": name, "problem": self.problem, "detail": self.detail, "since": self.since,
                "address": self.address, "rx": rx, "tx": tx}


def nameservers():
    return re.findall(r"^\s*nameserver\s+(\S+)", read_text(RESOLV), re.M)


def log_text(limit=60000):
    try:
        with open(_run("openvpn.log"), "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - limit))
            text = f.read().decode("utf-8", "replace").strip()
    except OSError:
        return ""
    sites = tail_of(_run("split.log"), limit // 4) if active().get("split") else ""
    return text + ("\n" + sites if sites else "")


def tail_of(path, limit):
    """The last lines of a file."""
    try:
        with open(path, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - limit))
            return f.read().decode("utf-8", "replace").strip()
    except OSError:
        return ""


@one_at_a_time
def keep_others():
    if running():
        others.keep(carries_all())


# ---------------------------------------------------------------- a box that does not start any more
STARTS = "/etc/enigma2/openvpnmanager/starts"  # how many times in a row the box went down soon after a connection
_THIS = {"since": 0}


def unfinished():
    """Written before a connection, removed when the box has worked with it for some minutes."""
    if not _THIS["since"]:
        _THIS["since"] = time.monotonic()
        n = read_text(STARTS, 10).strip()
        try:
            private_dir(os.path.dirname(STARTS))
            write_private(STARTS, str(int(n) + 1 if n.isdigit() else 1))
        except OSError:
            pass


def finished(now=False):
    if _THIS["since"] and (now or time.monotonic() - _THIS["since"] > 180):
        _THIS["since"] = 0 if now else float("inf")
        try:
            os.remove(STARTS)
        except OSError:
            pass


def is_safe_start():
    """True after two starts that went wrong: this time nothing connects by itself."""
    n = read_text(STARTS, 10).strip()
    if not n.isdigit() or int(n) < 2:
        return False
    try:
        os.remove(STARTS)
    except OSError:
        pass
    return True


def autostart(name, dns, servers):
    """At the start of the GUI: tidy up after a power cut, then connect."""
    if running():
        return False
    restore_dns()
    if not name or os.path.exists(_run("manual_off")) or not is_profile(name):
        return False
    p = Profile(name)
    if p.needs_login() or p.needs_keypass():
        return False
    for _i in range(12):
        try:
            connect(name, dns, servers)
            return True
        except VpnError as e:
            # OpenVPN waits for the network by itself, WireGuard does not
            if not p.wireguard or e.code not in ("network", "resolve", "wgengine", "busy"):
                raise
            if CLOSING.wait(5):  # the GUI is closing: it would wait for this thread
                break
        if os.path.exists(_run("manual_off")) or running():
            break
    return False


from . import block, learn, others, split, wireguard  # noqa: E402  (at the end: these modules use each other)
