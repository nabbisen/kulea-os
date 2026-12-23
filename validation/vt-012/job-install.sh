#!/bin/sh
# VT-012, WP-2: the package, the accounts, and the profile entries in the
# session guest (a copy of vt015-d). Root job (agent). The new state of the
# guest is recorded when the job ends well.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
echo "=== run install begin"
fail=0

echo "--- the package (the local file is not signed)"
pkg_add -D unsigned "$DIR/vt012-helperd-0.1.0.tgz" || fail=1

echo "--- accounts"
# set_password NAME PASSWORD: the hash is made by encrypt(1) from standard
# input; the password is in no argument list (echo is a builtin).
set_password() {
	_hash=$(echo "$2" | encrypt -b a) && usermod -p "$_hash" "$1"
}
id tester
useradd -m -s /bin/ksh -c "VT-012 second administrator" -G wheel adm2 || fail=1
useradd -m -s /bin/ksh -c "VT-012 standard account" std1 || fail=1
useradd -m -s /bin/ksh -c "VT-012 second session user" second || fail=1
set_password tester "$PW_TESTER" || fail=1
set_password adm2 "$PW_ADM2" || fail=1
set_password std1 "$PW_STD1" || fail=1
set_password second "$PW_SECOND" || fail=1
for a in tester adm2 std1 second; do id $a; done

echo "--- the profile: the packaged display manager configuration and setup program"
install -o root -g wheel -m 644 /usr/local/share/vt012/xenodm-config /etc/kulea/xenodm/xenodm-config || fail=1
install -o root -g wheel -m 755 /usr/local/share/vt012/Xsetup_0 /etc/kulea/xenodm/Xsetup_0 || fail=1
ls -l /etc/kulea/xenodm
rcctl get xenodm flags

echo "--- the service"
rcctl enable kulea_helperd || fail=1
rcctl get kulea_helperd
grep -E "pkg_scripts|kulea|sshd" /etc/rc.conf.local
finish $fail
