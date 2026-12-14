#!/bin/sh
# VT-015, WP-1: the packages that the rows need and the guest does not hold.
# The job of root (flows.py; the agent of VT-032 runs it after the session of
# the test user has started). Output goes to the serial port.
#
# /etc/installurl names the local copy, as in the guest of VT-032. pkg_add(1)
# verifies every package by its signature, as on a user system. The packages
# are those that the Handoff names (the browser and the three players) and
# those that the profile names and the meta-package xfce does not contain
# (the power manager and the keyboard layout indicator, KOS-ARC-04, section
# 3.2). The dependencies are those that pkg_add decides.
#
# A package that the local copy lacks makes pkg_add fail. The job then asks
# the host (need-packages-N), which adds the package files that the guest
# asked for (22-packages.sh missing) and answers; the job runs pkg_add again.
# At most ROUNDS rounds; each wait for the host has its end.

DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
PACKAGES="firefox-esr mpv vlc parole xfce4-power-manager xfce4-xkb"
ROUNDS=12

echo "=== guest-packages begin"
echo "--- installed package count before: $(pkg_info -q | wc -l | tr -d ' ')"
pkg_info -q | sort >"$OUT/packages-before.txt"
echo "--- /etc/installurl"
cat /etc/installurl
round=1
while :; do
	echo "--- round $round: pkg_add -v -I $PACKAGES"
	pkg_add -v -I $PACKAGES
	status=$?
	echo "--- exit status of pkg_add: $status"
	[ "$status" -eq 0 ] && break
	[ "$round" -lt "$ROUNDS" ] || break
	ask "need-packages-$round" 900 || break
	[ "$(cat /tmp/rig-ack)" = none ] && break
	round=$((round + 1))
done
echo "--- installed package count after: $(pkg_info -q | wc -l | tr -d ' ')"
pkg_info -q | sort >"$OUT/packages-after.txt"
pkg_info -mz >"$OUT/packages-requested.txt"
df -k / /usr /usr/local /var >"$OUT/disk-use.txt"
echo "=== guest-packages end $status"
finish "$status"
