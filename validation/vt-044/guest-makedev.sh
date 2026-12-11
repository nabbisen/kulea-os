#!/bin/sh
# VT-044, WP-4: the device nodes that MAKEDEV of the installed system makes.
#
# Runs in the guest as root, after the measurement of VT-027 (50-session.py).
# It makes a new empty directory, runs the script MAKEDEV of the installed
# system in it with the arguments that the installer used, and writes the
# list of what was made, for the measurement with measure.pl --tree of
# VT-027 that follows. It judges nothing (H-002-01, design rule 6).
#
# The arguments are those of finish_up in the installer
# (distrib/miniroot/install.sub, lines 2958-2965): "all", then one call for
# each disk and each CD device that hw.disknames named during the
# installation. The installation of vt027-a named the disks sd0 and sd1 and
# no CD device (runs/vt027-a/serial.log of the work area: "Available disks
# are: sd0 sd1."). The disks of the installed guest are not the ones that the
# installer saw (no installation medium is attached), so the names are fixed
# here instead of being read from hw.disknames.
#
# The directory /tmp/vt044-dev and the list /tmp/vt044-dev.list are removed
# by guest-answers.sh after the measurement. Output on the first serial port.

out=/dev/cua00
dir=/tmp/vt044-dev
list=/tmp/vt044-dev.list

{
	echo "=== guest-makedev begin"
	status=0
	if [ -e "$dir" ] || [ -e "$list" ]; then
		echo "error: $dir or $list exists already"
		status=1
	elif mkdir -m 755 "$dir" && cd "$dir"; then
		for argument in all sd0 sd1; do
			made=$(sh /dev/MAKEDEV "$argument" 2>&1)
			result=$?
			echo "MAKEDEV $argument: status $result"
			[ -n "$made" ] && printf '%s\n' "$made" | sed 's/^/  output: /'
			[ "$result" -eq 0 ] || status=1
		done
		find . | sed '/^\.$/d' >"$list" || status=1
		echo "objects made: $(wc -l <"$list" | tr -d ' ')"
	else
		echo "error: no directory $dir"
		status=1
	fi
	echo "=== guest-makedev end $status"
} >"$out" 2>&1
