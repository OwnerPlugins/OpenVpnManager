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

Key 0: measures the ping and connects the fastest VPN, among the favourites if you have at least two. BLUE marks a favourite: it stays on top of the list, with a star.

Pause: BLUE on the connected VPN. After the minutes you choose it comes back by itself.

YELLOW: ping of the servers. BLUE: other servers, sites, login, rename and delete the highlighted VPN, logs.

EXIT: closes this window, the VPN stays connected.

INFO: version, updates and how to support the project.

Colours of the shield: green connected, yellow connecting, red error, grey off.

## Importing

The search covers /tmp, USB, hard disk, /media/hdd/vpn and /etc/openvpn. BLUE: choose another folder.

From the phone or the PC: the first row of the Import card. Scan the code on TV with the phone, or write the address in the browser of the PC. Choose the files, paste username and password and send. The page works only in your home network and only while its window is open on TV.

OK marks a file, YELLOW marks them all, GREEN imports. With nothing marked, GREEN imports the highlighted one.

WireGuard needs only its .conf file: no username and password, the key is inside.

Certificates and keys must be in the same folder as the .ovpn file, or in the same zip.

To import the login too, add a text file named login.txt: username on the first line, password on the second.

Everything is copied inside the box, readable by the system only: then you can remove the USB stick and delete the originals.

For your safety, commands inside the configurations are removed: a file from the internet cannot run programs on the box.

## Other servers

A file of the provider is good for one server. To have others: BLUE on the VPN, then Choose another server.

Choose the country, then the server: the fastest is on top. A new VPN is added, with the same login or key, and the old one stays.

It works with CyberGhost, Proton, NordVPN, Surfshark, Mullvad and IVPN. For the others, download another file from the website and import it.

NordVPN: import the WireGuard file of your account, or open Import, From the phone or the PC, and paste an access token: the plugin adds the closest server by itself.

With a free Proton account only the free servers are shown: its key does not open the others.

The lists come from the public project gluetun-servers on GitHub and are updated once a week.

## Sites

You can choose what goes through a VPN: everything, only some sites, or everything except some sites.

BLUE on the VPN, then Sites that use this VPN. GREEN adds the sites, OK on the first row changes the choice.

Longer lists: write them in a text file, one site per line, and copy it to /tmp or USB. YELLOW saves your list in the same way, to share it.

With only some sites, channels and everything else keep the full speed of your line. If the VPN drops, those sites stop: they never use your normal line.

BLUE checks which way each site takes. A streaming service often uses several sites: if a video does not start, one is missing from the list.

Apps that do not use the DNS of the box ignore the list.

## Find the sites

A video on the internet uses several sites, and only a part of their names is known. The plugin finds them for you: for 10 minutes it writes down every site asked by the box.

1. If the video only works with the VPN, connect it first, for all the traffic.

2. BLUE on the VPN, Sites that use this VPN, GREEN, Find them from a video, Yes.

3. Close the plugin and start the video now. If it was already open, close it and open it again: the sites are asked only at the start. Half a minute is enough.

4. Go back to the same window and press GREEN. The last sites asked are on top: OK marks the right ones, GREEN adds them.

Which ones? The name of the service, and those with words like video, cdn, live or stream. Example, a YouTube video: youtube.com, googlevideo.com and ytimg.com.

Which ones not? Picons, EPG, weather, updates of the box: they were only asked in the same minutes.

5. Leave the window: the VPN connects again with the new list. Try the video. If it does not start one site is missing: do the search again.

6. When it works, YELLOW saves the list in a text file: share it, so the others do not have to search.

It does not work with satellite channels and with films on the disk: they do not use the internet.

## Channels

An internet channel can turn a VPN on by itself: open the channel, then BLUE on the VPN, Channels that turn on this VPN, and GREEN.

You can choose only that channel or all those of the same server. When you leave the channel, the VPN goes off or the one you had before comes back.

A whole bouquet is fine too: the channels you add to it later are included.

The opposite: BLUE, Channels without VPN. While you watch one of these channels the VPN is off, for the whole box, then it comes back.

## Settings

Connect at startup: when the box starts, the last VPN used connects by itself.

DNS servers: "From the VPN" is the safest choice. "Custom" uses the two addresses you type. "Do not change" keeps those of your network, and your internet provider can see which sites you open.

Show public address: asks ipinfo.io (or ip-api.com) which address the internet sees. Turn it off if you do not want this request.

Changes to the DNS apply from the next connection.

Restart the streaming: when the VPN connects or disconnects, an internet channel being watched starts again by itself, with the new address.

Stop the internet if the VPN drops: nothing goes out on your normal line until the VPN comes back. The home network keeps working. To open the internet again: BLUE, first row, or disconnect the VPN.

VPN at set hours: The VPN turns on and off by itself at these hours. LEFT / RIGHT: 15 minutes, OK: list of the hours. If you turn it off by hand it stays off until the next time; if it was already on, it stays on at the end.

Turn off the VPN in standby: it goes off when the box goes to standby and comes back when you turn the box on. During recordings it stays on, and it is ready a minute before a timer. In standby the box uses your normal line.

Notices on screen: while you watch TV, tells you if the VPN drops and when it comes back.

Debug log: writes everything the plugin and OpenVPN do. Turn it on only to look for a problem. Usernames and passwords are never written.

Log folder: where logs and reports are saved. If the drive is missing, /tmp is used.

## Backup

Settings, Save everything on USB: VPNs, logins, sites, channels and settings go in one file. After a new image, install the plugin and choose Put a backup back.

The file contains your passwords and keys: keep it for yourself and never publish it.

## Tests and details

Speed test: GREEN measures download, upload and ping. BLUE compares the line without VPN and with the VPN, then puts everything back as it was.

Connection details: public and local address, tunnel, encryption, certificates, DNS and traffic, updated every 2 seconds.

Privacy test: checks the address seen by the sites, the path of the traffic, the DNS servers and IPv6. The first time do it once without VPN: this is how the plugin learns to recognize your provider.

Ping: when possible it is measured with a real OpenVPN packet. No number means that the server does not answer to tests, but it may work.

## Remote access

Another VPN, used only to enter this box from outside, stays on together with the one of the plugin. If it takes all the traffic the two cannot be on together. Make the first test from home.

It works with OpenVPN and with WireGuard, in every mode of the sites. The server of the other VPN is always reached on your normal line: it can start later, start again, or stay on when the VPN of the plugin has dropped and the internet is stopped.

If the other VPN takes all the traffic, the plugin asks what to do. The first choice is for who enters from outside: both stay on, the other one carries only its own network and the internet goes into the VPN of the plugin.

If this box is itself a VPN server, the answers to who is outside may get lost in the VPN of the plugin: it asks for confirmation, once. With "Only these sites" there is no problem.

To test it use the phone on mobile data, not on the Wi-Fi of your home.

## Problems

Login rejected: check username and password (BLUE), capital letters included, and that the subscription is active.

Server not reachable: try another server, or a TCP configuration instead of UDP.

WireGuard does not answer: the key may have expired or the server may have changed. Download a new file from your provider. Some networks block it: try OpenVPN with TCP.

Server name not found: the box has no internet or its DNS does not answer. Disconnect and check the network.

Certificate not valid: check the date and time of the box, then download the files again from the provider.

IPv6: with WireGuard it goes into the VPN when your configuration has an IPv6 address and all the traffic uses the VPN. A server with only an IPv6 address needs IPv6 on your line too.

IPv6 in the VPN: only for WireGuard. With "No" the VPN uses IPv6 only if your line has it, so nothing goes out unprotected. Choose "Yes" to have it also when your line does not. It applies from the next connection.

Connected but slow: choose a closer server. Encryption is heavy for older boxes.

Channels or cards do not work with the VPN on: the provider of the service may block VPN addresses. Disconnect and try again.

Tests > Logs and report: BLUE prepares a file without addresses and names, to ask for help on the forum.
