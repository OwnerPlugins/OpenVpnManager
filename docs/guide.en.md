# OpenVpnManager

## Getting started

A VPN sends the internet traffic of this box through an encrypted tunnel to the server you choose. OpenVpnManager works with OpenVPN (.ovpn or .conf) and WireGuard (.conf) configurations, the files given by your VPN provider or your router.

1. Copy your files to /tmp or to a USB stick: .ovpn with its certificates, WireGuard .conf, or the zip of the provider.

2. Open the Import card (key 2, or CH+): the files are found by themselves. Mark the ones you want and press GREEN.

3. If asked, type the username and password. With many providers they are NOT those of the website: look for "OpenVPN" or "manual setup" in your account.

4. Choose the VPN and press OK. When the shield is green you are connected.

## Main screen

Left: your VPNs. Right: the connection, with the address the internet sees and its country.

OK / GREEN: connect or disconnect the highlighted VPN. If another one is active it is closed first.

The cards on top: CH+ / CH- or the keys 1 - 4. My VPNs, Import, Tests, Settings.

YELLOW: ping of the servers. BLUE: other servers, sites, login, rename and delete the highlighted VPN, logs.

EXIT: closes this window, the VPN stays connected.

INFO: version, updates and how to support the project.

Colours of the shield: green connected, yellow connecting, red error, grey off.

## Importing

The search covers /tmp, USB, hard disk, /media/hdd/vpn and /etc/openvpn. BLUE: choose another folder.

OK marks a file, YELLOW marks them all, GREEN imports. With nothing marked, GREEN imports the highlighted one.

WireGuard needs only its .conf file: no username and password, the key is inside.

Certificates and keys must be in the same folder as the .ovpn file, or in the same zip.

To import the login too, add a text file named pass.file: username on the first line, password on the second.

Everything is copied inside the box, readable by the system only: then you can remove the USB stick and delete the originals.

For your safety, commands inside the configurations are removed: a file from the internet cannot run programs on the box.

## Other servers

A file of the provider is good for one server. To have others: BLUE on the VPN, then Choose another server.

Choose the country, then the server: the fastest is on top. A new VPN is added, with the same login or key, and the old one stays.

It works with CyberGhost, Proton, NordVPN, Surfshark, Mullvad and IVPN. For the others, download another file from the website and import it.

With a free Proton account only the free servers are shown: its key does not open the others.

The lists come from the public project gluetun-servers on GitHub and are updated once a week.

## Sites

You can choose what goes through a VPN: everything, only some sites, or everything except some sites.

BLUE on the VPN, then Sites that use this VPN. GREEN adds a site, OK on the first row changes the choice.

Longer lists: write them in a text file, one site per line, copy it to /tmp or USB and press YELLOW.

With only some sites, channels and everything else keep the full speed of your line. If the VPN drops, those sites stop: they never use your normal line.

BLUE checks which way each site takes. A streaming service often uses several sites: if a video does not start, one is missing from the list.

Apps that do not use the DNS of the box ignore the list.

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

Speed test: GREEN measures download, upload and ping. BLUE compares the line without VPN and with the VPN, then puts everything back as it was.

Connection details: public and local address, tunnel, encryption, certificates, DNS and traffic, updated every 2 seconds.

Privacy test: checks the address seen by the sites, the path of the traffic, the DNS servers and IPv6. The first time do it once without VPN: this is how the plugin learns to recognize your provider.

Ping: when possible it is measured with a real OpenVPN packet. No number means that the server does not answer to tests, but it may work.

## Problems

Login rejected: check username and password (BLUE), capital letters included, and that the subscription is active.

Server not reachable: try another server, or a TCP configuration instead of UDP.

WireGuard does not answer: the key may have expired or the server may have changed. Download a new file from your provider. Some networks block it: try OpenVPN with TCP.

Server name not found: the box has no internet or its DNS does not answer. Disconnect and check the network.

Certificate not valid: check the date and time of the box, then download the files again from the provider.

Connected but slow: choose a closer server. Encryption is heavy for older boxes.

Channels or cards do not work with the VPN on: the provider of the service may block VPN addresses. Disconnect and try again.

Tests > Logs and report: BLUE prepares a file without addresses and names, to ask for help on the forum.
