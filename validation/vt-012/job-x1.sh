#!/bin/sh
# VT-012, row X-1: a descriptor process (flavor "trial"). A key pair is made in
# the guest and a text is signed with it; httpd(8) serves it on the loopback
# interface. The account name "trialfetch" makes the executor start the
# process. The keys are in the snapshot of the run and are gone with it. Root
# job (agent).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
echo "=== run x1 begin"
use_trial || finish 1
sign_in_of tester

install -d -m 700 /root/x1
cd /root/x1 || finish 1
# signify(1) takes a pair of keys only when the two files have one name
signify -G -n -p /etc/signify/vt012.pub -s vt012.sec || finish 1
signify -G -n -p other.pub -s other.sec || finish 1
chmod 644 /etc/signify/vt012.pub || finish 1
served=/var/www/htdocs/vt012
install -d -m 755 $served
printf 'server "default" {\n\tlisten on 127.0.0.1 port 80\n}\n' >/etc/httpd.conf
rcctl -f start httpd
echo 'release 42' >text

# trial TITLE: one start of a descriptor process, with what is served now
trial() {
	echo "=== $1"
	ktrace -di -t cnpxXt -f /tmp/kt -p "$(helper_pid)"
	{ echo "auto-sign-in trialfetch"; } | client_as tester
	sleep 5
	ktrace -C
	kdump -f /tmp/kt >/tmp/kd
	echo "--- the changes of identity"
	grep -E "CALL +setresuid" /tmp/kd | sed 's/^ *//'
	echo "--- the programs executed (parser and descriptor process are vt012-helperd)"
	$PY -I -B "$DIR/t-exec.py" --calls /tmp/kd vt012-helperd ftp signify
	ls -ld /tmp/vt012-descriptor.* 2>&1
}

{
	signify -S -e -s vt012.sec -m text -x $served/descriptor.sig
	trial "a file signed with the key that is named"
	signify -S -e -s other.sec -m text -x $served/descriptor.sig
	trial "a file signed with another key"
	signify -S -e -s vt012.sec -m text -x $served/descriptor.sig
	sed -i 's/release 42/release 43/' $served/descriptor.sig
	trial "a signed file whose text was changed after signing"
	rm $served/descriptor.sig
	trial "no file on the server"
} 2>&1 | tee "$OUT/x1.txt"
echo "--- log of the helper"
helper_log | tee "$OUT/x1-log.txt"
finish 0
