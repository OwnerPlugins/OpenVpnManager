# -*- coding: utf-8 -*-
"""OpenVpnManager - import from the phone or the PC: a small page of the box, open only while its window is open.

It answers only on the home network, never through the VPN; every request needs the code shown on TV, and after some wrong
codes the page closes.
"""
import base64
import binascii
import hmac
import ipaddress
import json
import os
import random
import re
import shutil
import threading
import time
import zipfile
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import ThreadingMixIn

from Components.Label import Label
from Components.Pixmap import Pixmap
from Screens.Screen import Screen
from Tools.LoadPixmap import LoadPixmap

from . import _, countries, current_language, debug, engine, netinfo, nord, qr, wireguard
from .ui import BaseScreen, Timer, box, divider, fit, frame, label

PORTS = (8765, 8766, 8767, 0)
CHOSEN = [""]  # the port of the user, see valid_port; empty: automatic
MINUTES = 15
WRONG = 8
MAX_SIZE = 20 * 1024 * 1024
_TYPE = re.compile(r"^(.+?)\.(ovpn|conf|zip|crt|pem|key|ca|cert|p12)(?:\W.*)?$", re.I)


def true_name(name, data):
    """Phones change the names (.conf.txt, no extension, a number only): what the file contains decides."""
    m = _TYPE.match(name)
    base, kind = (m.group(1), m.group(2)) if m else (os.path.splitext(name)[0], "")
    if data[:4] == b"PK\x03\x04":
        return base + ".zip"
    text = engine.to_text(data) if len(data) <= engine.MAX_FILE else ""
    wg = wireguard.is_config(text)
    if not wg and not engine.is_config(text):
        return "%s.%s" % (base, kind) if kind else name
    if not re.search(r"[^\W\d_]", base) or re.match(r"(msf|document|image|primary)\W?\d*$", base, re.I):
        # only a number: the server written by the provider is a better name
        note = re.search(r"^\s*\[Peer\]\s*\n\s*#\s*(\S.{0,40})", text, re.M | re.I)
        base = engine.safe_name(note.group(1) if note else "VPN " + engine.safe_name(base))
    return base + (".conf" if wg else ".ovpn")


def store(files, user, password):
    """Imports what has arrived. files: [(name, bytes)]. Returns ([names of the VPNs], [(file, VpnError)])."""
    folder = engine._run("phone")
    shutil.rmtree(folder, ignore_errors=True)
    engine.private_dir(engine.RUN_DIR)
    engine.private_dir(folder)
    done, errors = [], []
    try:
        for name, data in files:
            engine.write_private(os.path.join(folder, name), data)
        found = []
        for name, _data in files:
            if name.lower().endswith((".ovpn", ".conf", ".zip")):
                try:
                    found += engine.inspect(os.path.join(folder, name))
                except (OSError, ValueError, RuntimeError, zipfile.BadZipFile):
                    debug.log("phone: a file cannot be read")
        for f in found:
            try:
                p = engine.import_found(f)
            except engine.VpnError as e:
                errors.append((f.title, e))
                continue
            if user and p.uses_login:
                p.set_login(user, password)
            done.append(p.name)
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    debug.log("import from the phone: %d files, %d VPNs, %d errors" % (len(files), len(done), len(errors)))
    return done, errors


class Handler(BaseHTTPRequestHandler):
    timeout = 60

    def log_message(self, *args):
        pass

    def answer(self, code, text, kind="application/json"):
        data = text.encode("utf-8")
        self.send_response(code)
        for k, v in (("Content-Type", kind + "; charset=utf-8"), ("Content-Length", str(len(data))), ("Cache-Control", "no-store"),
                     ("X-Frame-Options", "DENY"), ("Referrer-Policy", "no-referrer"), ("X-Content-Type-Options", "nosniff"),
                     ("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; "
                                                 "connect-src 'self'; form-action 'none'; base-uri 'none'")):
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def allowed(self):
        """Only from the home network, and only with the address of the box: a page of another site cannot get here."""
        try:
            home = ipaddress.ip_address(self.client_address[0]).is_private
        except ValueError:
            home = False
        return home and self.headers.get("Host", "") == self.server.host and \
            self.headers.get("Origin", self.server.origin) == self.server.origin

    def do_GET(self):
        if self.allowed() and self.path == "/":
            self.answer(200, self.server.page, "text/html")
        else:
            self.answer(404, "{}")

    def do_POST(self):
        s = self.server
        try:
            size = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            size = 0
        if not self.allowed() or self.path != "/send" or not 0 < size <= MAX_SIZE * 4 // 3 + 100000:
            self.close_connection = True
            return self.answer(400, json.dumps({"error": _("The file is not valid.")}))
        try:
            d = json.loads(self.rfile.read(size).decode("utf-8"))
            if not s.check(str(d.get("code", ""))):
                return self.answer(403, json.dumps({"error": _("Wrong code: look at the one on TV.")}))
            files, seen = [], []
            for f in d.get("files", [])[:60]:
                name = os.path.basename(str(f["name"]).replace("\\", "/"))[-120:]
                if name and not name.startswith("."):
                    data = base64.b64decode(f["data"], validate=True)
                    files.append((true_name(name, data), data))
                    seen.append("%s: %d byte" % (name, len(data)))
            token = re.sub(r"\s", "", str(d.get("token", "")))[:400]
            user, password = [str(d.get(k, "")).split("\n")[0].strip("\r") for k in ("user", "password")]
        except (ValueError, KeyError, TypeError, AttributeError, binascii.Error):
            return self.answer(400, json.dumps({"error": _("The file is not valid.")}))
        try:
            with s.lock:
                done, errors = store(files, user.strip(), password) if files else ([], [])
                if token:
                    try:
                        name, text, country = nord.configuration(token)
                        made, wrong = store([(name + ".conf", text.encode("ascii"))], "", "")
                        for n in made:
                            countries.remember(engine.Profile(n), country)
                        done, errors = done + made, errors + wrong
                    except engine.VpnError as e:
                        errors.append(("NordVPN", e))
        except Exception as e:
            debug.error("phone", repr(e))
            return self.answer(500, json.dumps({"error": _("The file is not valid.")}))
        s.done += [n for n in done if n not in s.done]
        out = {"done": done, "errors": ["%s: %s" % (t, s.explain(e)) for t, e in errors],
               "login": [n for n in done if engine.Profile(n).needs_login()]}
        if not done and not errors:
            out["error"] = _("No VPN found in these files.") + "\n" + "\n".join(seen[:5])  # what the phone has really sent
        self.answer(200, json.dumps(out))


class Server(ThreadingMixIn, HTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address, explain):
        self.code = "%06d" % random.SystemRandom().randrange(1000000)
        self.wrong, self.done, self.explain, self.lock = 0, [], explain, threading.Lock()
        HTTPServer.__init__(self, address, Handler)
        self.host = "%s:%d" % (address[0], self.server_address[1])
        self.origin = "http://" + self.host
        self.page = page()

    def handle_error(self, request, client_address):
        pass  # the phone went away

    def check(self, code):
        if self.wrong >= WRONG:
            return False
        if hmac.compare_digest(code.encode("utf-8"), self.code.encode("ascii")):
            return True
        self.wrong += 1
        return False


def valid_port(text):
    return text.isascii() and text.isdigit() and 1024 <= int(text) <= 65535


def open_server(explain):
    ip = netinfo.lan().get("ip")
    if not ip:
        raise engine.VpnError("network")
    for port in ((int(CHOSEN[0]),) if valid_port(CHOSEN[0]) else ()) + PORTS:
        try:
            s = Server((ip, port), explain)
            break
        except OSError:
            continue
    else:
        raise engine.VpnError("network")
    threading.Thread(target=s.serve_forever, kwargs={"poll_interval": 0.3}, daemon=True).start()
    return s


def page():
    """The page, in the language of the box."""
    words = {"title": _("Import a VPN"), "files": _("1. Choose the files"), "kinds": _(
        ".ovpn with its certificates, WireGuard .conf, or the zip of the provider"),
        "login": _("2. Username and password"), "maybe": _("Only for OpenVPN, if your provider asks for them. Often they are not those "
                                                          "of the website."),
        "nord": _("3. NordVPN without files"), "token": _("Access token"), "nordhow": _(
            "Only with a NordVPN subscription. Create an access token on my.nordaccount.com, NordVPN page, and paste it here. "
            "It is used once and is not kept on the box."),
        "user": _("Username"), "password": _("Password"), "code": _("Code shown on TV"), "send": _("Send to the box"),
        "wait": _("Please wait..."), "ok": _("Imported:"), "more": _("Done. Now choose the VPN on TV and press OK."),
        "need": _("Username and password are still missing for:"), "none": _("First choose a file."),
        "lost": _("The box does not answer: open the window on TV again."),
        "home": _("Use this page only in your home network.")}
    w = dict((k, escape(v)) for k, v in words.items())
    script = json.dumps(dict((k, words[k]) for k in ("wait", "ok", "more", "need", "none", "lost"))).replace("<", "\\u003c")
    lang = current_language()
    return """<!DOCTYPE html>
<html lang="%s" dir="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>OpenVpnManager</title><style>
*{box-sizing:border-box}body{margin:0;background:#1a1a1b;color:#f2efec;font:17px/1.45 system-ui,sans-serif}
main{max-width:560px;margin:auto;padding:20px 18px 40px}h1{font-size:24px;margin:6px 0 20px}
section{background:#242221;border:1px solid #45403c;border-radius:12px;padding:16px;margin:0 0 14px}
h2{font-size:18px;margin:0 0 6px;color:#ffa04d}p{margin:0 0 12px;color:#b0a8a0;font-size:15px}
label{display:block;margin:10px 0 4px}input{width:100%%;padding:13px;border-radius:9px;border:1px solid #5a534d;background:#121213;
color:#fff;font:inherit}input:focus,button:focus{outline:3px solid #ffa04d}#code{font-size:26px;letter-spacing:.3em;text-align:center}
button{width:100%%;padding:16px;border:0;border-radius:12px;background:#9a4a16;color:#fff;font:600 19px system-ui,sans-serif}
button:disabled{opacity:.5}summary{font-size:18px;font-weight:600;color:#ffa04d;cursor:pointer}summary+p{margin-top:10px}#out{margin-top:16px;white-space:pre-line;font-size:18px}.ok{color:#69f0ae}.bad{color:#ff8a80}
</style></head><body><main><h1>%s</h1>
<section><h2>%s</h2><p>%s</p><input id="files" type="file" multiple aria-label="%s"></section>
<section><h2>%s</h2><p>%s</p><label for="user">%s</label><input id="user" autocomplete="off" autocapitalize="none" spellcheck="false">
<label for="password">%s</label><input id="password" type="password" autocomplete="off"></section>
<section><details><summary>%s</summary><p>%s</p><label for="token">%s</label><input id="token" type="password" autocomplete="off"
autocapitalize="none" spellcheck="false"></details></section>
<section><label for="code">%s</label><input id="code" inputmode="numeric" maxlength="6" autocomplete="off"></section>
<button id="send">%s</button><div id="out" role="status"></div><p style="margin-top:22px">%s</p></main><script>
const T=%s,$=i=>document.getElementById(i);
if(/^#\\d{6}$/.test(location.hash)){$('code').value=location.hash.slice(1);history.replaceState(null,'','/')}
const say=(t,c)=>{$('out').textContent=t;$('out').className=c||''};
const read=f=>new Promise((ok,no)=>{const r=new FileReader();r.onload=()=>ok({name:f.name,data:r.result.split(',')[1]||''});r.onerror=no;r.readAsDataURL(f)});
$('send').onclick=async()=>{const l=[...$('files').files],k=$('token').value.trim();if(!l.length&&!k)return say(T.none,'bad');
$('send').disabled=true;say(T.wait);try{const files=await Promise.all(l.map(read));
const r=await fetch('/send',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({code:$('code').value.trim(),files,
user:$('user').value,password:$('password').value,token:k})});$('token').value='';const d=await r.json();let t=[];
if(d.error)t.push(d.error);if(d.done&&d.done.length){t.push(T.ok+' '+d.done.join(', '));t.push(d.login.length?T.need+' '+d.login.join(', '):T.more)}
if(d.errors)t=t.concat(d.errors);say(t.join('\\n'),d.done&&d.done.length?'ok':'bad');if(d.done&&d.done.length&&!d.login.length){$('files').value='';
$('password').value=''}}catch(e){say(T.lost,'bad')}$('send').disabled=false};
</script></body></html>""" % (lang, "rtl" if lang in ("ar", "fa") else "ltr", w["title"], w["files"], w["kinds"], w["files"], w["login"],
                               w["maybe"], w["user"], w["password"], w["nord"], w["nordhow"], w["token"], w["code"], w["send"], w["home"], script)


class PhoneScreen(BaseScreen):
    """Closes with the names of the imported VPNs."""
    page = "import"

    def __init__(self, session, explain):
        self.skin = frame("OpenVpnManagerPhone", (
            '<widget name="qr" position="83,140" size="574,574" scale="1" zPosition="2" />' +
            divider(740) + label("steps", 790, 120, 970, 400, 30, "#e6ddd4") +
            box(790, 560, 970, 170, "#121213") + label("address", 820, 574, 910, 60, 36, "#ffffff", "#121213") +
            label("code", 820, 646, 910, 70, 44, "#ffcc00", "#121213") +
            box(790, 760, 970, 120, "#1b1608", "#7a6315") +
            label("hint", 814, 768, 922, 104, 25, "#ffe08a", "#1b1608", 'valign="center" ')))
        Screen.__init__(self, session)
        self.setupBase(_("From the phone or the PC"), (_("Back"), "", "", ""))
        self["qr"], self["address"], self["code"], self["hint"] = Pixmap(), Label(""), Label(""), Label("")
        self["steps"] = Label("\n\n".join((
            _("Phone: scan the code with the camera."), _("PC: write in the browser the address below, then the code."),
            _("Choose the files, paste username and password, and send."))))
        self.explain, self.server, self.shown_names, self.since = explain, None, None, time.time()
        self.picture = engine._run("qr%d.png" % int(self.since))  # a new name: pictures are kept in memory by name
        self.actions({"ok": self.leave, "cancel": self.leave, "red": self.leave})
        self.timer = Timer(self.look)
        self.onClose.append(self.shut)
        self.atStart(self.begin)

    def begin(self):
        try:
            self.server = open_server(self.explain)
        except engine.VpnError as e:
            return self["hint"].setText(self.explain(e))
        engine.private_dir(engine.RUN_DIR)
        qr.png("%s/#%s" % (self.server.origin, self.server.code), self.picture)
        self["qr"].instance.setPixmap(LoadPixmap(self.picture))
        self["address"].setText(self.server.origin)
        self["code"].setText(_("Code: %s") % self.server.code)
        self.look()
        self.timer.start(1000)

    def look(self):
        if self.state.gone or not self.server:
            return
        if self.server.wrong >= WRONG or time.time() - self.since > MINUTES * 60 or time.time() < self.since:
            wrong = self.server.wrong >= WRONG
            self.shut()
            self["qr"].hide()
            self["address"].setText("")
            self["code"].setText("")
            self["hint"].setText(_("Too many wrong codes: the page is closed.") if wrong else
                                 _("The time is over: open this window again."))
            return
        names = list(self.server.done)
        if names != self.shown_names:
            self.shown_names = names
            self["hint"].setText(_("Imported:") + " " + fit(", ".join(names), 1500, 25) if names else
                                 _("The page is open only while you see this window, and only in your home network."))

    def shut(self):
        self.timer.stop()
        s, self.server = self.server, None
        if s:
            self.shown_names = list(s.done)

            def end():
                s.shutdown()
                s.server_close()
            threading.Thread(target=end, daemon=True).start()
        try:
            os.remove(self.picture)
        except OSError:
            pass

    def leave(self):
        names = list(self.server.done) if self.server else self.shown_names or []
        self.close(names)
