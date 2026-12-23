#!/bin/sh
# VT-012, row L-1: a request of each kind and result, then the records of the
# system log. Root job (agent). The lines "request N" of the output name what
# was sent, in order.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
echo "=== run l1 begin"
sign_in_of tester
rcctl restart kulea_helperd
start=$(wc -l </var/log/secure)
{
	echo "--- connection 1: OP-05 suspend, OP-05 hibernate (class A)"
	{ echo suspend; echo hibernate; } | client_as tester
	echo "--- connection 2: OP-20 with three wrong passwords"
	{ echo remote-login-off; echo authenticate; echo "$PW_WRONG"; echo authenticate; echo "$PW_WRONG"; echo authenticate; echo "$PW_WRONG"; } | client_as tester
	echo "--- connection 3: OP-20 and no authentication (dropped)"
	echo remote-login-off | client_as tester
	echo "--- connection 4: OP-14 for adm2 (an administrator) after one wrong password; then within the period: OP-14 of 7 characters, OP-14 for std1, OP-20"
	{ echo "set-password adm2"; echo "$PW_STD1_NEW"; echo authenticate; echo "$PW_WRONG"; echo authenticate; echo "$PW_TESTER"; echo "set-password std1"; echo Ab3defg; echo "set-password std1"; echo "$PW_STD1_NEW"; echo remote-login-off; } | client_as tester
	echo "--- connection 5: OP-32 for second (class C), and for an account that does not exist"
	{ echo "auto-sign-in second"; echo authenticate; echo "$PW_TESTER"; echo "auto-sign-in nosuchname"; echo authenticate; echo "$PW_TESTER"; } | client_as tester
	echo "--- connection 6: an account that is not the session user"
	echo remote-login-off | client_as adm2
	echo "--- connection 7: tester, no longer a member of wheel"
	usermod -S '' tester
	echo remote-login-off | client_as tester
} 2>&1 | tee "$OUT/l1-requests.txt"
sleep 3
echo "--- the records of the helper for these requests"
tail -n +$((start + 1)) /var/log/secure | grep kulea-helperd | tee "$OUT/l1-log.txt"
echo "--- any test password in the log"
for w in "$PW_TESTER" "$PW_STD1_NEW" "$PW_WRONG"; do
	case $(cat /var/log/secure /var/log/messages /var/log/authlog) in *"$w"*) echo found ;; *) echo none ;; esac
done
finish 0
