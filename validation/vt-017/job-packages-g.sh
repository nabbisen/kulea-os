#!/bin/sh
# VT-017, WP-1, item 3: the packages of the session guest. The job of root
# (flows.py of VT-015; the agent runs it at once). Output goes to the serial
# port. pkg_add(1) verifies every package by its signature, as on a user
# system. A package that the local copy lacks makes pkg_add fail; the job asks
# the host (need-packages-N), which adds the package files that the guest asked
# for (22-packages.sh missing) and answers; the job runs pkg_add again. At most
# ROUNDS rounds; each wait for the host has its end.

DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
PACKAGES="orca speech-dispatcher ibus ibus-gtk4 ibus-anthy fcitx fcitx-gtk fcitx-anthy"
ROUNDS=12

echo "=== job-packages-g begin"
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
echo "--- installed by request (pkg_info -mz)"
cat "$OUT/packages-requested.txt"
echo "--- df -k"
df -k | tee "$OUT/disk-use.txt"
echo "=== job-packages-g end $status"
finish "$status"
