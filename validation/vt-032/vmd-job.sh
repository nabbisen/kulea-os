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
*)
	echo "unknown mode"
	finish 2 ;;
esac
finish 0
