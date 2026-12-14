#!/bin/sh
# VT-015: run "defaults". Root job (agent): clean home of tester, sign-in by the
# host, test t-defaults.sh in the session. Rows D-1 to D-4, V-1 (panel).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run defaults begin"
apply_overlay
fresh_home tester
ask login-shown 600
in_session t-defaults.sh 400
echo "=== run defaults end"
finish 0
