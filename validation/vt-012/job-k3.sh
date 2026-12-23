#!/bin/sh
# VT-012, row K-3: OP-32 through the helper, many times, while a reader reads
# the configuration without a pause. Root job (agent). No session is ended.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
echo "=== run k3 begin"
sign_in_of tester
file=/etc/kulea/xenodm/xenodm-config
{
	echo "=== before"
	ls -li /etc/kulea/xenodm
	sha256 $file
	rm -f /tmp/stop
	$PY -I -B "$DIR/t-reader.py" $file /tmp/stop /tmp/reader.txt &
	sleep 2
	ktrace -di -t cnp -f /tmp/kt-k3 -p "$(helper_pid)"
	echo "=== OP-32, 20 times, for second and tester in turn (class C: each with authentication)"
	i=0
	while [ $i -lt 10 ]; do
		for name in second tester; do
			echo "auto-sign-in $name"
			echo authenticate
			echo "$PW_TESTER"
		done
		i=$((i + 1))
	done | client_as tester >/tmp/k3-client.txt 2>&1
	ktrace -C
	sleep 1
	touch /tmp/stop
	wait
	echo "--- answers of the helper, counted"
	sort /tmp/k3-client.txt | uniq -c
	echo "--- the reader"
	cat /tmp/reader.txt
	echo "--- the calls of the executor on the file, for one replacement"
	kdump -f /tmp/kt-k3 | grep -E "xenodm-config|CALL +(rename|unlink|fsync|fchmod)" | head -n 16
	echo "=== after"
	ls -li /etc/kulea/xenodm
	tail -n 2 $file
	echo "=== an account that does not exist, and one below 1000"
	{ echo "auto-sign-in nosuchname"; echo authenticate; echo "$PW_TESTER"; echo "auto-sign-in daemon"; echo authenticate; echo "$PW_TESTER"; } | client_as tester
	echo "=== a file that is not the packaged one with or without the setting"
	cp -p $file /tmp/config.saved
	echo "! a line of another program" >>$file
	{ echo "auto-sign-in second"; echo authenticate; echo "$PW_TESTER"; } | client_as tester
	tail -n 2 $file
	cp -p /tmp/config.saved $file
} 2>&1 | tee "$OUT/k3.txt"
echo "--- log of the helper"
helper_log | tee "$OUT/k3-log.txt"
finish 0
