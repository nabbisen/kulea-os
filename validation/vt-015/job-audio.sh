#!/bin/sh
# VT-015: run "audio": rows A-1 to A-5 and A-7, and the facts for A-6 and A-8.
# Root job (agent). The host reads audio.wav (QEMU writes what the guest plays)
# and types the volume keys when the test asks. session_hook: the administrator
# turns recording on (A-7) when the test asks for it.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
session_hook() {
	case $1 in
	record-on) sysctl kern.audio.record=1 ;;
	esac
}
echo "=== run audio begin"
apply_overlay
fresh_home tester
echo "--- A-6, A-8: the devices of the guest"
dmesg | grep -E "^(azalia|uaudio|audio|uvideo|video)[0-9]" | cut -c1-120
ls -l /dev/audio* /dev/audioctl* /dev/video* /dev/mixer* 2>&1 | cut -c1-100
sysctl kern.audio 2>&1
ask login-shown 600
in_session t-audio.sh 1100
echo "=== run audio end"
finish 0
