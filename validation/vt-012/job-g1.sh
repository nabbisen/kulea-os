#!/bin/sh
# VT-012, row G-1: the parser accepts each request of the grammar and closes
# the connection for every other message. Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
echo "=== run g1 begin"
sign_in_of tester
install -d -m 755 /tmp/t
install -m 644 "$DIR/t-g1.py" /tmp/t/
{ echo "$PW_TESTER"; echo "$PW_WRONG"; } | su -l tester -c "$PY -I -B /tmp/t/t-g1.py" 2>&1 | tee "$OUT/g1-cases.txt"
sleep 2
echo "--- log of the helper"
helper_log | tee "$OUT/g1-log.txt"
finish 0
