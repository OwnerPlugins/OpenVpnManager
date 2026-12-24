# OpenVpnManager

## Getting started

A VPN sends the internet traffic of this box through an encrypted tunnel to the server you choose. OpenVpnManager works with OpenVPN configurations, the .ovpn or .conf files given by your VPN provider or your router.

1. Copy your files to /tmp or to a USB stick: the .ovpn file with its certificates, or the zip of the provider.

2. Press YELLOW (Import): the files are found by themselves. Mark the ones you want and press GREEN.

3. If asked, type the username and password. With many providers they are NOT those of the website: look for "OpenVPN" or "manual setup" in your account.

4. Choose the VPN and press OK. When the shield is green you are connected.

## Main screen

Left: your VPNs. Right: the connection, with the address the internet sees and its country.

OK / GREEN: connect or disconnect the highlighted VPN. If another one is active it is closed first.

YELLOW: import new configurations.

BLUE: settings.

MENU: login, rename, delete, connection log, guide, information.

EXIT: closes this window, the VPN stays connected.

INFO: version, updates and how to support the project.

Colours of the shield: green connected, yellow connecting, red error, grey off.

## Importing

The search covers /tmp, USB, hard disk, /media/hdd/vpn and /etc/openvpn. BLUE: choose another folder.

OK marks a file, YELLOW marks them all, GREEN imports. With nothing marked, GREEN imports the highlighted one.

Certificates and keys must be in the same folder as the .ovpn file, or in the same zip.

To import the login too, add a text file named pass.file: username on the first line, password on the second.

Everything is copied inside the box, readable by the system only: then you can remove the USB stick and delete the originals.

For your safety, commands inside the configurations are removed: a file from the internet cannot run programs on the box.

## Settings

Connect at startup: when the box starts, the last VPN used connects by itself.

DNS servers: "From the VPN" is the safest choice. "Custom" uses the two addresses you type. "Do not change" keeps those of your network, and your internet provider can see which sites you open.

Show public address: asks ipinfo.io (or ip-api.com) which address the internet sees. Turn it off if you do not want this request.

Changes to the DNS apply from the next connection.

Restart the streaming: when the VPN connects or disconnects, an internet channel being watched starts again by itself, with the new address.

Notices on screen: while you watch TV, tells you if the VPN drops and when it comes back.

Debug log: writes everything the plugin and OpenVPN do. Turn it on only to look for a problem. Usernames and passwords are never written.

Log folder: where logs and reports are saved. If the drive is missing, /tmp is used.

## Tests and details

On the main screen: 1 speed test, 2 connection details, 3 privacy test, 4 ping of the servers.

Speed test: GREEN measures download, upload and ping. BLUE compares the line without VPN and with the VPN, then puts everything back as it was.

Connection details: public and local address, tunnel, encryption, certificates, DNS and traffic, updated every 2 seconds.

Privacy test: checks the address seen by the sites, the path of the traffic, the DNS servers and IPv6. The first time do it once without VPN: this is how the plugin learns to recognize your provider.

Ping: when possible it is measured with a real OpenVPN packet. No number means that the server does not answer to tests, but it may work.

## Problems

Login rejected: check username and password (MENU), capital letters included, and that the subscription is active.

Server not reachable: try another server, or a TCP configuration instead of UDP.

Server name not found: the box has no internet or its DNS does not answer. Disconnect and check the network.

Certificate not valid: check the date and time of the box, then download the files again from the provider.

Connected but slow: choose a closer server. Encryption is heavy for older boxes.

Channels or cards do not work with the VPN on: the provider of the service may block VPN addresses. Disconnect and try again.

MENU > Logs and report: BLUE prepares a file without addresses and names, to ask for help on the forum.
