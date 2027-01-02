<h1 align="center">🛡️ OpenVpnManager for Enigma2

![Version](https://img.shields.io/badge/version-2.9-blue)
[![Enigma2](https://img.shields.io/badge/Enigma2-Plugin-ff6600.svg)](https://www.enigma2.net)
![Python](https://img.shields.io/badge/Python3-only-orange.svg)
![Skin](https://img.shields.io/badge/skin-HD%20%7C%20FHD%20%7C%20WQHD-9cf)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)
</h1>

<p align="center">
  <a href="https://github.com/Belfagor2005">
    <img src="https://komarev.com/ghpvc/?username=Belfagor2005&label=Repository%20Views&color=blueviolet" alt="Visitors">
  </a>
</p>

<h3 align="center">☕ Do you like this plugin? Offer me a coffee!</h3>

<p align="center">
  <a href="https://ko-fi.com/lululla"><img src="https://img.shields.io/badge/_-Donate-red.svg?logo=githubsponsors&labelColor=555555&style=for-the-badge" alt="Donate via Ko-fi"></a>
  <a href="https://paypal.me/belfagor2005"><img src="https://img.shields.io/badge/_-Donate-green.svg?logo=githubsponsors&labelColor=555555&style=for-the-badge" alt="Donate via PayPal"></a>
</p>

<p align="center">
  <img src="usr/lib/enigma2/python/Plugins/Extensions/OpenVpnManager/images/logo.png" height="120" alt="OpenVpnManager">
</p>

---

**OpenVpnManager** brings OpenVPN and WireGuard to your receiver with the remote control: import the file of your provider, press OK, done.

## 📸 Screenshots

| Main screen | Import |
|:---:|:---:|
| <img src="screen/main.jpg" width="420"> | <img src="screen/import.jpg" width="420"> |
| **Import from the phone or the PC** | **Page on the phone** |
| <img src="screen/phone.jpg" width="420"> | <img src="screen/phone_page.jpg" height="233"> |
| **Channels that turn on a VPN** | **Sites found from a video** |
| <img src="screen/channels.jpg" width="420"> | <img src="screen/found.jpg" width="420"> |
| **Channels without VPN** | **VPN at set hours** |
| <img src="screen/without.jpg" width="420"> | <img src="screen/hours.jpg" width="420"> |
| **Choice of the country** | **Servers with their ping** |
| <img src="screen/countries.jpg" width="420"> | <img src="screen/servers.jpg" width="420"> |
| **Sites that use the VPN** | **Speed test, with and without VPN** |
| <img src="screen/sites.jpg" width="420"> | <img src="screen/speedtest.jpg" width="420"> |
| **Connection details** | **Privacy test** |
| <img src="screen/details.jpg" width="420"> | <img src="screen/privacy.jpg" width="420"> |
| **Ping of the servers** | **Ping before connecting** |
| <img src="screen/ping.jpg" width="420"> | <img src="screen/ping_server.jpg" width="420"> |
| **Settings** | **Log of the connection** |
| <img src="screen/settings.jpg" width="420"> | <img src="screen/log.jpg" width="420"> |
| **Menu of a VPN** | **Import from several sources** |
| <img src="screen/menu.jpg" width="420"> | <img src="screen/import_vpn.jpg" width="420"> |
| **Choice of the speed test server** | **Information and updates** |
| <img src="screen/speedtest-server.jpg" width="420"> | <img src="screen/informazioni.jpg" width="420"> |
| **Guide** | **Guide: solving problems** |
| <img src="screen/guide.jpg" width="420"> | <img src="screen/guida.jpg" width="420"> |
| **Tests** | |
| <img src="screen/tests.jpg" width="420"> | |

## ✨ Features

- **OpenVPN and WireGuard** in the same list. WireGuard needs no other package: the kernel module is used when the receiver has it, otherwise the official `wireguard-go` program included in the plugin (ARM and MIPS)
- **IPv6 with WireGuard**: inside the VPN when your line has it, or always with the option *IPv6 in the VPN* (the configuration needs an IPv6 address and all the traffic must use the VPN); servers with only an IPv6 address work too, if your line has IPv6
- **Other servers without other files**: with one configuration of CyberGhost, Proton, NordVPN, Surfshark, Mullvad or IVPN, choose country and server from the list; the ping puts the fastest on top
- **NordVPN without files**: paste an access token from the phone or the PC; it is used once and it is not kept on the receiver
- **Sites**: a VPN can carry all the traffic, only the sites you choose, or everything except them. Channels and EPG keep the full speed of the line, and if the VPN drops the chosen sites stop instead of using the normal line. It works with the DNS of the receiver: no `iptables` or other packages
- **Find the sites of a video**: play it for half a minute and the plugin lists the sites it used. The list can be saved in a text file and shared
- **Channels**: an internet channel, a whole bouquet or all the channels of a server turn on a VPN by themselves; leaving them everything goes back as before
- **Channels without VPN**: the opposite, the VPN is off only while you watch them
- **Works together with your own VPN for remote access**, OpenVPN or WireGuard
- **Notice of new versions**: once a day, when you open the plugin; it asks before installing anything and can be turned off
- **Pause** for some minutes, **set hours** with the days of the week, **VPN off in standby** (it stays on for the recordings)
- **Favourites** and the **fastest VPN** with the key 0
- **Larger text**, optional
- **Stop the internet if the VPN drops** (optional), and automatic new connection, with a **reserve server** of the same country (optional)
- **Backup** of VPNs, logins, sites, channels and settings on USB. The file contains your passwords and keys: never publish it
- **Four cards** moved with CH+ / CH-: My VPNs, Import, Tests, Settings
- **Flags** of the countries, also for the place you come out from
- **Import from the phone or the PC**: scan the QR code on TV, choose the files, paste username and password. The page is open only while its window is on TV, only in the home network and only with the code shown (it uses plain HTTP)
- **Import** of `.ovpn`, `.conf` and `.zip` files found on /tmp, USB and hard disk, with their certificates. Username and password can be in a text file `login.txt`, on two lines, next to them or next to the zip. A login you type can be used for all the VPNs of the same provider
- **Speed test** (public LibreSpeed servers) that compares the line without VPN and with the VPN, on the closest server, or on another one if it is clearly faster
- **Large network buffers** for OpenVPN: no packets lost on fast lines
- **Connection details**: public, local and VPN address, tunnel, encryption, certificates, DNS and live traffic
- **Safe start**: if the box restarts twice soon after a connection, the next time the VPN does not connect by itself
- **Privacy test**: address seen by the sites, route of the traffic, DNS servers, IPv6
- **Ping** of the servers with a real OpenVPN packet, or the normal ping for WireGuard
- **Errors in plain words**: wrong login, server not reachable, certificate not valid...
- DNS of the VPN, custom or unchanged, always restored at the end
- Connection at startup, notice when the VPN drops, automatic restart of the streaming
- Debug log in a folder of your choice, without usernames and passwords, and a **report without addresses** for the forum
- Adapts the ciphers to the installed OpenVPN and offers to install it when it is missing
- Commands and plugins inside imported configurations are removed: they would run as root
- HELP on every screen, interface and guide in 16 languages

## 📦 Installation

```sh
wget -q --no-check-certificate "https://raw.githubusercontent.com/Belfagor2005/OpenVpnManager/main/installer.sh" -O - | /bin/sh
```

Requires a Python 3 image. OpenVPN configurations also need the `openvpn` package (`opkg update && opkg install openvpn`): the plugin offers to install it. WireGuard configurations need nothing else.

## 📖 Guide

[English](docs/guide.en.md) · [Italiano](docs/guide.it.md) · [Deutsch](docs/guide.de.md) · [Français](docs/guide.fr.md) · [Español](docs/guide.es.md) · [Português](docs/guide.pt.md) · [Nederlands](docs/guide.nl.md) · [Polski](docs/guide.pl.md) · [Čeština](docs/guide.cs.md) · [Русский](docs/guide.ru.md) · [Українська](docs/guide.uk.md) · [Türkçe](docs/guide.tr.md) · [Ελληνικά](docs/guide.el.md) · [العربية](docs/guide.ar.md) · [فارسی](docs/guide.fa.md) · [中文](docs/guide.zh.md)

## 🏠 Together with a VPN for remote access

<img src="screen/remote.jpg" width="620">

If you already have a VPN, for example your own OpenVPN server, only to enter the box from outside, it stays on together with the VPN of the plugin. Nothing to configure.

| Scenario | Result |
|---|---|
| Access VPN (OpenVPN or WireGuard) + VPN of the plugin (OpenVPN or WireGuard) | They work together |
| The access VPN starts later, at power-up | Works |
| The access VPN restarts | It reconnects by itself |
| The VPN of the plugin drops, with the internet stopped | You can still enter from outside |
| Only some sites, or everything except some sites | Works |
| Both private networks use the same addresses | Works |
| The other VPN takes all the traffic | The plugin asks: use it only for remote access, so both stay on, or stop it |
| Another WireGuard with the same configuration starts by itself, for example `wg0` | The plugin offers to turn it off: its file in `/etc/wireguard` is renamed, not deleted |
| The box is itself a VPN server | The plugin tells you and asks for confirmation |

- If the plugin asks, choose **Use it only to enter this box from outside: both stay on**. "Stop it" also removes the other VPN from the startup.
- Many servers send `redirect-gateway` to the client even if it is not in your files: in that case the plugin asks.
- Keep only the configuration of the access VPN in `/etc/openvpn`: at startup the system tries to start every `.conf` file it finds there, also those of WireGuard. The plugin keeps its own copies in `/etc/enigma2/openvpnmanager`.
- Make the first test from home, with the phone on mobile data.
- Tested with OpenVPN and WireGuard. Tailscale and ZeroTier have not been tested.
- This is not yet "two VPNs managed by the plugin": the access VPN is started by your box, as before.

## 🎮 Keys of the main screen

| Key | Function |
|---|---|
| OK / GREEN | connect or disconnect the selected VPN |
| YELLOW | ping of the servers |
| 0 | connect the fastest VPN |
| BLUE / MENU | pause, favourites, other servers, sites, channels, login, rename, delete, logs |
| CH+ / CH- or 1 - 4 | the cards: My VPNs, Import, Tests, Settings |
| HELP | guide |
| INFO | version, updates and donations |

## 📁 Files on the receiver

| Path | Content |
|---|---|
| `/etc/enigma2/openvpnmanager/` | your VPNs, certificates and logins (root only) |
| `OpenVpnManager-DATE.backup` | backup, with passwords and keys, on the drive you choose |
| `/run/openvpnmanager/openvpn.log` | log of the connection |
| `openvpnmanager_debug.log` | debug log, in the folder chosen in the settings (default `/tmp`) |

## 🌐 Services used

The public address comes from [ipinfo.io](https://ipinfo.io) (or ip-api.com), the DNS test from [bash.ws](https://bash.ws) (if it does not answer, from the name whoami.akamai.net), the speed test from public [LibreSpeed](https://github.com/librespeed/speedtest) servers. The address request can be turned off in the settings. The lists of the servers come from [gluetun-servers](https://github.com/qdm12/gluetun-servers) and are downloaded only when you open the choice of the server.

## 🙏 Credits

Written by **Lululla**. Idea from VpnManager 1.x by murxer.

- [wireguard-go](https://git.zx2c4.com/wireguard-go) (MIT), unmodified, in `bin/`
- [gluetun-servers](https://github.com/qdm12/gluetun-servers) by Quentin McGaw (MIT), lists of the servers
- [flag-icons](https://github.com/lipis/flag-icons) by Panayiotis Lipiridis (MIT), flags; names of the countries from Unicode CLDR

This plugin is independent and is not affiliated with OpenVPN Inc. OpenVPN is a registered trademark of OpenVPN Inc. WireGuard is a registered trademark of Jason A. Donenfeld. The names of the providers belong to their owners.
