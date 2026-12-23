#!/bin/sh
# VT-012, row K-4: OP-14 through the helper; and what passwd(1) reads, in which
# order, and writes, without a controlling terminal. Root job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
echo "=== run k4 begin"
sign_in_of tester
entry() { grep '^std1:' /etc/master.passwd | sha256; }
changed() { if [ "$(entry)" = "$1" ]; then echo "entry of std1 in master.passwd changed: no"; else echo "entry of std1 in master.passwd changed: yes"; fi; }
{
	echo "=== OP-14 for std1 with a new password"
	before=$(entry)
	ktrace -di -t cnpx -f /tmp/kt-k4 -p "$(helper_pid)"
	{ echo "set-password std1"; echo "$PW_STD1_NEW"; echo authenticate; echo "$PW_TESTER"; } | client_as tester
	ktrace -C
	changed "$before"
	echo "--- programs started by the executor, and by them"
	kdump -f /tmp/kt-k4 >/tmp/kd-k4.txt
	$PY -I -B "$DIR/t-exec.py" /tmp/kd-k4.txt passwd pwd_mkdb login_passwd
	echo "--- paths that passwd(1) and pwd_mkdb(8) looked up"
	kdump -f /tmp/kt-k4 | awk '($2 == "passwd" || $2 == "pwd_mkdb") && $3 == "NAMI" { print $2, $4 }' | uniq
	echo "--- the descriptors 0 to 2: calls of passwd(1) that read or write them"
	kdump -f /tmp/kt-k4 | awk '$2 == "passwd" && $3 == "CALL" && /(read|write)\((0|1|2|0x0|0x1|0x2),/ ' | awk '{ sub(/,0x[0-9a-f]+,/, ",BUF,"); print $4 }' | uniq -c
	echo "=== OP-14 with a new password that the rules of the class refuse (all digits)"
	before=$(entry)
	{ echo "set-password std1"; echo "31415926535"; } | client_as tester
	changed "$before"
	echo "=== OP-14 with a new password of 7 characters, for an administrator, and for root"
	{ echo "set-password std1"; echo "Ab3defg"; echo "set-password adm2"; echo "$PW_STD1_NEW"; echo "set-password root"; echo "$PW_STD1_NEW"; } | client_as tester
	changed "$before"
} 2>&1 | tee "$OUT/k4.txt"
{
	echo "=== passwd(1) run by root without a controlling terminal, with words that are not the test passwords"
	before=$(entry)
	cat >/tmp/noctty.py <<'EOT'
import os, sys
os.setsid()
os.execv(sys.argv[1], sys.argv[1:])
EOT
	for words in "Trace-word-one7 Trace-word-one7" "31415926535 31415926535" "31415926535 31415926535 31415926535 31415926535 31415926535" "Trace-word-two7 Trace-word-other7"; do
		echo "--- lines on standard input: $words"
		for w in $words; do echo "$w"; done | ktrace -i -t ci -f /tmp/kt-pw $PY -I -B /tmp/noctty.py /usr/bin/passwd std1 >/tmp/pw.out 2>/tmp/pw.err
		echo "status $?"
		echo "standard output:"; cat /tmp/pw.out
		echo "standard error:"; cat /tmp/pw.err
		changed "$before"
		before=$(entry)
		echo "reads and writes of passwd(1) on the descriptors 0 to 2, in their order:"
		kdump -f /tmp/kt-pw | awk '
		    function reads() { if (c) printf "fd 0: read %d octets in %d calls\n", r, c; r = c = 0 }
		    $2 == "passwd" && $3 == "GIO" && $5 <= 2 {
		        if ($5 == 0 && $6 == "read") { r += $7; c++; next }
		        reads(); printf "fd %s: %s %s octets\n", $5, $6, $7
		    }
		    END { reads() }'
	done
} 2>&1 | tee -a "$OUT/k4.txt"
echo "--- log of the helper"
helper_log | tee "$OUT/k4-log.txt"
finish 0
