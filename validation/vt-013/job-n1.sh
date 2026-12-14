#!/bin/sh
# VT-013, row N-1 (an addition to VT-015, row V-3): the setting with which a
# displayed notification is logged, set in the settings dialog of the
# notification service. Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run n1 begin"
fresh_home tester
ask login-shown 600
in_session t-n1.sh 600
echo "=== run n1 end"
finish 0
