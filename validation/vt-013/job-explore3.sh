#!/bin/sh
# VT-013: third exploratory run, not evidence: what the entry "Shut Down" of
# the session menu shows (it is cancelled), and the entries of the list "Log
# notifications" of the settings dialog.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run explore3 begin"
fresh_home tester
ask login-shown 600
in_session t-explore3.sh 600
echo "=== run explore3 end"
finish 0
