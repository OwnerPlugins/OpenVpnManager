#!/bin/sh
# OpenVpnManager - run by OpenVPN when the tunnel goes up and down.
# route-up: (the routes are ready, before that the DNS servers of the VPN cannot answer) saves /etc/resolv.conf and writes the DNS servers of the VPN (or the custom ones)
# down: puts the saved file back
# OpenVPN runs scripts with an empty environment
PATH=/usr/sbin:/usr/bin:/sbin:/bin
export PATH
RESOLV="/etc/resolv.conf"
BACKUP="$RESOLV.openvpnmanager"
CUSTOM="$(dirname "$config")/dns.conf"
MARK="# OpenVpnManager"
RUN="$(dirname "$config")"
WRITTEN="$RUN/resolv.ours"

names() { sed -n 's/^nameserver *//p' "$1" 2>/dev/null; }
same() { [ -n "$(names "$WRITTEN")" ] && [ "$(names "$RESOLV")" = "$(names "$WRITTEN")" ]; }

restore() {
	# if someone else rewrote the file (DHCP, network setup) that version wins, unless it holds the servers of the VPN
	if grep -q "^$MARK" "$RESOLV" 2>/dev/null || same; then
		if grep -q "^nameserver" "$BACKUP" 2>/dev/null; then
			cat "$BACKUP" > "$RESOLV"
		elif [ -n "$route_net_gateway" ]; then
			echo "nameserver $route_net_gateway" > "$RESOLV"
		fi
	fi
	rm -f "$BACKUP" "$WRITTEN"
}

case "$script_type" in
up|route-up)
	servers=""
	search=""
	if [ -s "$CUSTOM" ]; then
		servers=$(cat "$CUSTOM")
	else
		n=1
		while :; do
			eval "opt=\$foreign_option_$n"
			[ -n "$opt" ] || break
			case "$opt" in
			"dhcp-option DNS "*|"dhcp-option DNS6 "*) servers="$servers ${opt##* }" ;;
			"dhcp-option DOMAIN "*) search="${opt##* }" ;;
			esac
			n=$((n + 1))
		done
		# OpenVPN 2.6+ servers may push "dns server" options instead
		if [ -z "$servers" ]; then
			servers=$(env | sed -n 's/^dns_server_[0-9]*_address_[0-9]*=//p')
		fi
	fi
	if [ -f "$RUN/split.json" ]; then
		# list of sites: the names are asked to the service of the plugin, which receives the DNS of the VPN
		{
			echo "dev $dev"
			for s in $servers; do echo "dns $s"; done
		} > "$RUN/split.up"
		servers="127.0.0.77 $(cat "$RUN/split.home")"
		wait="timeout:5 attempts:2" # see PATIENCE in splitdns.py
		search=""
	fi
	[ -n "$servers" ] || exit 0
	restore
	cat "$RESOLV" > "$BACKUP" 2>/dev/null
	{
		echo "$MARK"
		echo "options ${wait:-timeout:2 attempts:3}"
		[ -n "$search" ] && echo "search $search"
		for s in $servers; do echo "nameserver $s"; done
	} > "$WRITTEN.new"
	cat "$WRITTEN.new" > "$RESOLV"
	mv "$WRITTEN.new" "$WRITTEN"
	sync
	;;
down)
	# with a list of sites the service goes on during a reconnection: the sites must not use the normal line
	[ -f "$RUN/split.json" ] || restore
	;;
esac
exit 0
