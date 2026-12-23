#!/bin/sh
# VT-012, row K-6: during authentications, OP-14, and passwd(1), no test
# password is in an argument list or an environment of a process, in a log, or
# in a file other than the password database. Three observers: ps(1) again and
# again; ktrace(1) of the path, arguments, and environment of every execve(2) below
# xenodm and below the helper; and a search of the filesystems afterwards.
# A control word, which is no password, shows that each observer finds what it
# looks for. Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
echo "=== run k6 begin"
CONTROL=Control-word; CONTROL=${CONTROL}-k6
# the words, in this order, numbered from 1: the control word, then the seven
# passwords of job-accounts.sh
words() {
	for w in "$CONTROL" "$PW_TESTER" "$PW_ADM2" "$PW_STD1" "$PW_SECOND" "$PW_STD1_NEW" "$PW_SECOND_NEW" "$PW_WRONG"; do
		echo "$w"
	done
}
fresh_home tester
ktrace -di -t cnxX -f /tmp/kt-xenodm -p "$(pgrep -o -x xenodm)"
ktrace -di -t cnxX -f /tmp/kt-helper -p "$(helper_pid)"

# the sampler of the process list; the control word is in the environment of
# one process
: >/tmp/ps-hits
(
	n=0
	while [ ! -f /tmp/stop ]; do
		all=$(ps -axeww -o pid,args 2>/dev/null)
		i=0
		for w in $(words); do
			i=$((i + 1))
			case $all in *"$w"*) echo "word $i" >>/tmp/ps-hits ;; esac
		done
		n=$((n + 1))
		echo $n >/tmp/ps-samples
		sleep 0.2
	done
) &
K6_VALUE=$CONTROL sleep 30 &
echo "$CONTROL" >/tmp/k6-control

sign_in_of tester
{
	{ echo remote-login-off; echo authenticate; echo "$PW_WRONG"; echo authenticate; echo "$PW_ADM2"; echo authenticate; echo "$PW_TESTER"; } | client_as tester
	{ echo "set-password std1"; echo "$PW_STD1_NEW"; } | client_as tester
	{ echo "auto-sign-in second"; echo authenticate; echo "$PW_TESTER"; } | client_as tester
} 2>&1 | tee "$OUT/k6-client.txt"
in_session t-k5.sh 180
cat "$OUT/k5.txt"
sleep 5
touch /tmp/stop
wait
ktrace -C
kdump -f /tmp/kt-xenodm >/tmp/kd-xenodm.txt
kdump -f /tmp/kt-helper >/tmp/kd-helper.txt
{
	echo "the words: 1 the control word, 2 to 8 the passwords tester, adm2, std1, second, std1 new, second new, wrong"
	echo "--- ps: samples taken, and words seen in an argument list or an environment"
	cat /tmp/ps-samples
	sort /tmp/ps-hits | uniq -c
	echo "--- programs of the traces that received or checked a password"
	for f in /tmp/kd-xenodm.txt /tmp/kd-helper.txt; do
		echo "$f: $(grep -c ' ARGS ' $f) argument lists, $(grep -c ' ENV ' $f) environments"
		$PY -I -B "$DIR/t-exec.py" --no-environment $f passwd login_passwd
	done
	echo "--- the search of the filesystems and of the swap area"
	words | $PY -I -B "$DIR/t-search.py" /dev/rsd0b
} 2>&1 | tee "$OUT/k6.txt"
finish 0
