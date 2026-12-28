# VT-010: functions of the jobs of this task (job-*.sh), read after job-lib.sh
# of VT-015 and job-lib.sh of VT-007 (lib7.sh), whose "inv" runs a command as
# rc.d(8) runs a daemon (H-005-01, design item 4). Not run by itself.

R=8.0
A=amd64
OFFICIAL=$SERVICE/pub/OpenBSD/$R/packages/$A/

mark() {
	ftp -Vo /dev/null "$SERVICE/vt-010-mark/$1" >/dev/null 2>&1 || true
}

# The disk of the medium: the disk that is neither the system disk nor the one
# that holds the job (agent.sh).
medium_disk() {
	for d in $(sysctl -n hw.disknames | tr ',' '\n' | sed 's/:.*//' | grep -v '^sd0$'); do
		[ "$(dd if=/dev/r${d}c bs=512 count=1 2>/dev/null | dd bs=1 count=6 2>/dev/null)" = job.sh ] || { echo "$d"; return 0; }
	done
	return 1
}

# The link of the network adapter as the guest sees it.
carrier() {
	ifconfig vio0 | sed -n 's/^[[:space:]]*status: //p'
}

# Design item 6: the host cuts or restores the link of the adapter over the
# control socket of the rig (set_link), and the job waits until the guest
# reads it.
link() {
	case $1 in
	down) say nonet; _want='no carrier' ;;
	up) say netup; _want='active' ;;
	esac
	_w=0
	while [ "$(carrier)" != "$_want" ] && [ "$_w" -lt 120 ]; do
		sleep 2
		_w=$((_w + 2))
	done
	echo "link of vio0 after $_w s: $(carrier)"
	[ "$(carrier)" = "$_want" ]
}

# A mark in the log of the service, only while the service can be reached.
mark() {
	[ "$(carrier)" = 'no carrier' ] && return 0
	ftp -Vo /dev/null "$SERVICE/vt-010-mark/$1" >/dev/null 2>&1 || true
}

# watched NAME 'COMMAND': inv, with a capture of every packet of the adapter
# that asks for a name or for a web server; NAME-packets.txt holds their number
# and, for the first, the line of tcpdump(8).
watched() {
	tcpdump -n -i vio0 -w "/mnt/$1.pcap" 'udp port 53 or tcp port 80 or tcp port 443' >/dev/null 2>"/mnt/$1.tcpdump" &
	_tcpdump=$!
	tcpdump -n -i lo0 -w "/mnt/$1.lo0" 'udp port 53' >/dev/null 2>"/mnt/$1.tcpdump-lo0" &
	_tcpdump_lo0=$!
	sleep 2
	inv "$1" "$2"
	_inv=$?
	sleep 2
	kill -INT "$_tcpdump" "$_tcpdump_lo0" 2>/dev/null
	wait "$_tcpdump" "$_tcpdump_lo0" 2>/dev/null
	{
		echo "packets for port 53, 80, or 443 on vio0: $(tcpdump -n -r "/mnt/$1.pcap" 2>/dev/null | wc -l | tr -d ' ')"
		tcpdump -n -r "/mnt/$1.pcap" 2>/dev/null | head -5
		# without a carrier the guest has no name server, and the resolver
		# asks 127.0.0.1: these questions do not pass vio0
		echo "packets for port 53 on lo0: $(tcpdump -n -r "/mnt/$1.lo0" 2>/dev/null | wc -l | tr -d ' ')"
		tcpdump -n -r "/mnt/$1.lo0" 2>/dev/null |
		    sed -n 's/.* \([A-Z]*?\) \([^ ]*\)\. *(.*/asked: \1 \2/p' | sort | uniq -c
	} >"$O/$1-packets.txt"
	cat "$O/$1-packets.txt"
	rm -f "/mnt/$1.pcap" "/mnt/$1.lo0"
	return "$_inv"
}

# console_inv as that of VT-007, without the answer of the host over the
# network, which the rows without a network do not have: the host types the
# command at the console and ends when it reads CONSOLE-DONE.
console_inv() {
	rm -f "/tmp/console-done-$1"
	cat >"/tmp/console-$1.sh" <<END
cd /root
script -c '$2; echo \$? >/mnt/o/$1.tty-status' /mnt/o/$1.tty >/dev/null
: >/tmp/console-done-$1
END
	mark "$1-tty-begin"
	say "console-$1"
	_w=0
	while [ ! -f "/tmp/console-done-$1" ] && [ "$_w" -lt 3600 ]; do
		sleep 2
		_w=$((_w + 2))
	done
	[ -f "/tmp/console-done-$1" ] && echo "CONSOLE-DONE $1"
	sleep 5
	mark "$1-tty-end"
	rm -f "/tmp/console-$1.sh" "/tmp/console-done-$1"
	echo "--- at the console: $2"
	echo "exit status $(cat /mnt/o/$1.tty-status 2>/dev/null)"
	# a transcript with progress meters may not end its last line, and the
	# rig reads a signal of the job only at the start of a line
	echo
}
