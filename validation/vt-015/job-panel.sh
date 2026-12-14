#!/bin/sh
# VT-015: run "panel". Root job: clean home, sign-in by the host, the test
# t-panel.sh in the session (AT-SPI). Rows V-1, V-7.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run panel begin"
apply_overlay
fresh_home tester
ask login-shown 600
in_session t-panel.sh 400
echo "=== run panel end"
finish 0
