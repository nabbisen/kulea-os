#!/bin/sh
# VT-015, addition of the review of 2026-12-14, part B: run "notify", row V-3:
# the three trials of the log of notifications (t-notify.sh in the session).
# Root job (agent). The log is read as it is on disk and by the interface of
# the service; no source of the service is read.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run notify begin"
apply_overlay
fresh_home tester
echo "--- the package of the service"
pkg_info | grep -i notifyd
ask login-shown 600
in_session t-notify.sh 600
echo "--- the log file after the test, as root reads it"
ls -l /home/tester/.cache/xfce4/notifyd/ 2>&1
echo "=== run notify end"
finish 0
