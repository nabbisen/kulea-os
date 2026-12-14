#!/bin/sh
# VT-032, H-003-01: the job that an inner guest runs. /etc/rc.local of the
# inner guest retrieves this file and /vmd/job-mode from the service
# 10.0.2.100 (the web server of the outer guest) and runs it as root. Its
# output goes to the console of the inner guest, which the outer guest reads
# from the pty and stores. Lines that show the processor are not printed.

MODE=$(cat /tmp/vmd-job-mode 2>/dev/null)
echo "=== inner-job begin"
echo "mode: $MODE"

step() {
	echo "RIGSTEP $1 $(date -u +%s)"
	echo "--- $1"
}

finish() {
	echo "=== inner-job end $1"
	exit "$1"
}

case $MODE in
info)
	step "processors and memory"
	sysctl hw.ncpu hw.ncpuonline hw.physmem hw.usermem kern.version | sed 's/^kern.version=.*/kern.version=(first line only)/' | head -5
	sysctl hw.ncpufound hw.smt
	echo "kernel: $(sysctl -n kern.osversion)"
	dmesg | grep -E '^(cpu[0-9]+ at|cpu[0-9]+: (smt|.*fail)|mpbios|acpi0|bios0|ioapic)' | sed 's/^\(cpu[0-9]* at\)/\1/'
	step "disks"
	sysctl hw.disknames
	disklabel sd0 | sed -n '1,12p'
	step "network"
	ifconfig vio0 | grep -v "lladdr"
	route -n show -inet | sed -n '1,8p'
	cat /etc/resolv.conf 2>/dev/null
	step "console"
	grep -E '^tty00|^console' /etc/ttys
	cat /etc/boot.conf 2>/dev/null
	step "end"
	;;
netcut)
	step "reach"
	gw=$(route -n show -inet | awk '$1 == "default" { print $2 }')
	echo "the other address of the pair: $gw"
	ftp -Vo /dev/null http://10.0.2.100/vmd/job-mode
	echo "service 10.0.2.100 port 80: status $?"
	ftp -Vo /dev/null http://$gw/vmd/job-mode
	echo "address of the pair, port 80: status $?"
	for t in "10.0.2.100 22" "$gw 22" "10.0.2.2 80" "10.0.2.3 80"; do
		nc -z -w 5 $t
		echo "nc -z -w 5 $t: status $?"
	done
	step "end"
	;;
disks)
	step "disks"
	sysctl hw.disknames
	for d in sd1 sd2; do
		disklabel $d | grep 'total sectors'
		echo "VT032 disk $d" | dd of=/dev/r${d}c bs=512 conv=sync count=1 2>&1 | tail -n 1
		echo "read back from $d: $(dd if=/dev/r${d}c bs=512 count=1 2>/dev/null | dd bs=14 count=1 2>/dev/null)"
	done
	step "end"
	;;
derived-write)
	step "the file"
	echo "marker of the derived disk" >/root/derived-marker
	sync
	cat /root/derived-marker
	step "end"
	;;
derived-read)
	step "the file"
	cat /root/derived-marker 2>&1
	step "end"
	;;
build)
	# a line each minute: a wait that ends because the console does not grow
	# is then a guest that has stopped
	( while :; do sleep 60; echo "progress $(date -u +%s)"; done ) &
	PROG=$!
	step "the second disk for the ports tree"
	sysctl hw.disknames
	fdisk -iy sd1 >/dev/null
	printf 'a a\n\n\n\nw\nq\n' | disklabel -E sd1 >/dev/null
	newfs -q sd1a || { kill $PROG; finish 1; }
	mkdir -p /usr/ports
	mount /dev/sd1a /usr/ports || { kill $PROG; finish 1; }
	df -k /usr /usr/ports
	step "the ports tree of the release"
	ftp -V -o /tmp/guest-ports.sh http://10.0.2.100/rig/guest-ports.sh || { kill $PROG; finish 1; }
	# /usr/ports is the mount point of the second disk: the one check of the
	# script that it does not exist yet is skipped; nothing else changes
	sed 's|^if \[ -e /usr/ports \]; then|if false; then|' /tmp/guest-ports.sh >/tmp/guest-ports-here.sh
	diff /tmp/guest-ports.sh /tmp/guest-ports-here.sh
	sh /tmp/guest-ports-here.sh
	echo "guest-ports: status $?"
	step "the sets xbase and xshare of the release"
	# the framework checks /usr/X11R6/man/mandoc.db (set xbase) and
	# /usr/local/lib/X11/app-defaults (set xshare; bsd.port.mk); the installation of
	# this guest did not select the sets x*. The sets are checked with the key of
	# the release in the guest and unpacked as the installer unpacks a set.
	ftp -V -o /tmp/SHA256.sig http://10.0.2.100/pub/OpenBSD/8.0/amd64/SHA256.sig || { kill $PROG; finish 1; }
	for f in xbase80.tgz xshare80.tgz; do
		ftp -V -o /tmp/$f http://10.0.2.100/pub/OpenBSD/8.0/amd64/$f || { kill $PROG; finish 1; }
	done
	(cd /tmp && signify -C -p /etc/signify/openbsd-80-base.pub -x SHA256.sig xbase80.tgz xshare80.tgz) || { kill $PROG; finish 1; }
	for f in xbase80.tgz xshare80.tgz; do
		tar xzphf /tmp/$f -C / || { kill $PROG; finish 1; }
	done
	ls -l /usr/X11R6/man/mandoc.db
	ls -ld /usr/local/lib/X11/app-defaults
	step "the build"
	ftp -V -o /tmp/rig-mode http://10.0.2.100/rig/build-mode || { kill $PROG; finish 1; }
	ftp -V -o /tmp/rig-port.tar http://10.0.2.100/rig/port.tar || { kill $PROG; finish 1; }
	ftp -V -o /tmp/guest-build.sh http://10.0.2.100/rig/guest-build.sh || { kill $PROG; finish 1; }
	echo "mode of the build: $(cat /tmp/rig-mode)"
	sh /tmp/guest-build.sh
	echo "guest-build: status $?"
	kill $PROG
	step "end"
	;;
*)
	echo "unknown mode"
	finish 2 ;;
esac
finish 0
