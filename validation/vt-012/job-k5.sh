#!/bin/sh
# VT-012, row K-5: passwd(1) not through the helper. Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
echo "=== run k5 begin"
fresh_home tester
sign_in_of tester
userinfo tester | grep -E "^class"
in_session t-k5.sh 180
cat "$OUT/k5.txt"
finish 0
