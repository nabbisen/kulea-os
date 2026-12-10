#!/bin/sh
# VT-032, step 2, WP-3 to WP-6: the job of one run in the session, run as
# root by the agent (agent.sh) after the host has compared the checksums of
# all files of the job. Output goes to the serial port.
#
# usage: sh job.sh DIR DEVICE
#   DIR      the files of the job, read from the second disk
#   DEVICE   raw device of the second disk; the results are written there
#
# 1. The files of the session user (test.sh and the files that it names) are
#    copied to ~tester/.rig/in with the owner tester, and ~tester/.rig/out is
#    made empty. root writes ~tester/.rig/go; the launcher of the session
#    then runs test.sh as tester, inside the session (launcher.sh).
# 2. While the test runs, it may write ~/.rig/out/signal-WHAT; the job
#    reports each such file once as "RIGSIGNAL test WHAT" and waits for the
#    host where the test needs it (for example for a capture).
# 3. When ~/.rig/out/status exists, the job prints the status, the SHA-256
#    of each result file, and writes the archive of the results to DEVICE.
#    The host reads the archive under design rule 2.

set -u
dir=$1
device=$2
home=/home/tester
rig=$home/.rig
LIMIT=900

echo "=== job begin"
echo "--- display devices in the message buffer of the start"
grep -E '^(efifb|vga|wsdisplay|inteldrm|amdgpu|radeondrm|viogpu)[0-9]|GPU|^virtio[0-9]+: no matching child' \
    /var/run/dmesg.boot
rm -rf "$rig/in" "$rig/out" "$rig/go"
install -d -o tester -g tester -m 700 "$rig/in" "$rig/out"
for f in "$dir"/*; do
	case $(basename "$f") in
	job.sh) ;;
	*) install -o tester -g tester -m 600 "$f" "$rig/in/" ;;
	esac
done
ls -l "$rig/in"
install -o tester -g tester -m 600 /dev/null "$rig/go"
echo "test started through the launcher of the session"

waited=0
seen=
while [ ! -f "$rig/out/status" ] && [ $waited -lt $LIMIT ]; do
	for s in "$rig"/out/signal-*; do
		[ -f "$s" ] || continue
		what=${s##*/signal-}
		case " $seen " in *" $what "*) continue ;; esac
		seen="$seen $what"
		echo "RIGSIGNAL test $what"
	done
	sleep 1
	waited=$((waited + 1))
done

status=$(cat "$rig/out/status" 2>/dev/null || echo none)
echo "status of the test: $status"
echo "--- log of the test"
cat "$rig/out/test.log" 2>&1

out=$(mktemp -d /tmp/out.XXXXXXXX)
for f in "$rig"/out/*; do
	name=$(basename "$f")
	case $name in
	signal-*) continue ;;
	esac
	# Only regular files with plain names go out.
	[ -f "$f" ] && [ ! -h "$f" ] || continue
	case $name in
	*[!a-z0-9._-]*) echo "result file with another name not sent: $name"; continue ;;
	esac
	cp "$f" "$out/$name"
done
cp "$rig/session-environment" "$out/session-environment" 2>/dev/null
for f in "$out"/*; do
	echo "RIGFILE out $(sha256 -q "$f") $(basename "$f")"
done
(cd "$out" && tar -cf "$device" -- *) || { echo "=== job end 1"; exit 1; }
echo "archive of the results written to $device"
case $status in
0) echo "=== job end 0" ;;
*) echo "=== job end 1" ;;
esac
