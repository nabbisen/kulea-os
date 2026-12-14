#!/bin/sh
# VT-015, addition of the review of 2026-12-14, part B: run "confirm", the
# repeat of V-3 with the setting of trial 2 (t-confirm.sh in the session).
# Root job (agent); the host clicks the bell of the panel when the test asks.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run confirm begin"
apply_overlay
fresh_home tester
ask login-shown 600
in_session t-confirm.sh 600
echo "=== run confirm end"
finish 0
