#!/bin/sh
# VT-014, WP-1: the office suite with its dependencies. The job of root (the
# agent of VT-015 runs it at once; flows.py). Output goes to the serial port.
#
# /etc/installurl names the local copy, as in the guest of VT-032. pkg_add(1)
# verifies every package by its signature, as on a user system. A package that
# the local copy lacks makes pkg_add fail; the job then asks the host
# (need-packages-N), which adds the package files that the guest asked for and
# answers, and runs pkg_add again. At most ROUNDS rounds; each wait for the
# host has its end (the limit of ask).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
PACKAGES="libreoffice"
ROUNDS=12

echo "=== guest-packages begin"
echo "--- disk use before"
df -k / /usr /usr/local /var /home /tmp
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
echo "--- packages added"
comm -13 "$OUT/packages-before.txt" "$OUT/packages-after.txt"
echo "--- disk use after"
df -k / /usr /usr/local /var /home /tmp
echo "--- the programs"
pkg_info -E libreoffice
ls -l /usr/local/bin/soffice /usr/local/bin/libreoffice /usr/local/bin/lowriter /usr/local/bin/localc 2>&1
echo "=== guest-packages end $status"
finish "$status"
