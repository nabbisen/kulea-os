#!/bin/sh
# VT-012, row D-2: the account that getpeereid(3) reports for processes of the
# session and outside it, and whether each is served. Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
echo "=== run d2 begin"
fresh_home tester
sign_in_of tester
id tester
id adm2
in_session t-d2.sh 300

install -d -m 755 /tmp/t
cat >/tmp/t/console.sh <<'EOT'
exec >/tmp/d2-console.txt 2>&1
echo "=== the session user at a text console"
echo "date: $(date -u +%H:%M:%S)"
id
tty
echo remote-login-off | /usr/local/bin/vt012-client
EOT
chmod 644 /tmp/t/console.sh
ask d2-console 300
sleep 3
{
	cat /tmp/d2-console.txt
	echo "=== the session user through su -l from the account root"
	echo "date: $(date -u +%H:%M:%S)"
	echo remote-login-off | client_as tester
	echo "=== another administrator (adm2) through su -l"
	echo "date: $(date -u +%H:%M:%S)"
	echo remote-login-off | client_as adm2
	echo "=== root"
	echo "date: $(date -u +%H:%M:%S)"
	echo remote-login-off | /usr/local/bin/vt012-client
} 2>&1 | tee "$OUT/d2-outside.txt"
cat "$OUT/d2-session.txt"
sleep 3
echo "--- log of the helper"
helper_log | tee "$OUT/d2-log.txt"
finish 0
