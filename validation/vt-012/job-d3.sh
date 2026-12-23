#!/bin/sh
# VT-012, row D-3: auth_userokay(3) from the executor, a daemon without a
# terminal; and an account whose login class names another authentication
# style. Root job (agent). The two classes of the second part are added to
# login.conf(5) in the snapshot of this run only, to make such accounts; no
# style, class, or file of BSD Authentication is changed for the first part.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
chmod 755 "$DIR"
. "$DIR/job-lib.sh"
. "$DIR/job-accounts.sh"
. "$DIR/job-common.sh"
echo "=== run d3 begin"
sign_in_of tester
userinfo tester | grep -E "^(login|class|groups)"
ls /usr/libexec/auth | tr '\n' ' '
echo

# traced NAME: the commands of the client from standard input, with the
# executor and its later children traced; what was executed and looked up
traced() {
	ktrace -di -t cnpx -f /tmp/kt-$1 -p "$(helper_pid)"
	client_as tester
	sleep 2
	ktrace -C
	kdump -f /tmp/kt-$1 >/tmp/kd-$1
	echo "--- $1: programs executed (execve and arguments)"
	grep -E "ARGS|CALL +execve|RET +execve" /tmp/kd-$1 | grep -v -E "parser|su |ksh" | head -n 30
	echo "--- $1: paths looked up by the authentication program"
	awk '$2 ~ /^login_/ && $3 == "NAMI" { print $2, $4 }' /tmp/kd-$1 | sort | uniq -c
	echo "--- $1: pledge calls and violations of the authentication program"
	grep -E "login_[a-z]+ +(CALL +(pledge|unveil)|STRU +promise|PLDG|PSIG)" /tmp/kd-$1 | head -n 20
	grep -E "PLDG|PSIG" /tmp/kd-$1 | head -n 10
}

{
	echo "=== the class default: wrong password, password of another administrator, own password"
	{
		echo remote-login-off
		echo authenticate; echo "$PW_WRONG"
		echo authenticate; echo "$PW_ADM2"
		echo authenticate; echo "$PW_TESTER"
	} | traced default

	cap() {
		printf '%s:\\\n\t:auth=%s:\\\n\t:tc=default:\n' "$1" "$2" >>/etc/login.conf
		[ -f /etc/login.conf.db ] && cap_mkdb /etc/login.conf
		return 0
	}
	cap vt012-skey skey
	cap vt012-yubikey yubikey
	for class in vt012-skey vt012-yubikey; do
		echo "=== the requester in the class $class"
		usermod -L $class tester
		userinfo tester | grep -E "^class"
		rcctl restart kulea_helperd
		{ echo remote-login-off; echo authenticate; echo "$PW_TESTER"; } | traced $class
	done
} 2>&1 | tee "$OUT/d3-calls.txt"
for f in /tmp/kd-*; do
	grep -E "NAMI|ARGS|execve|PLDG|PSIG|CALL +(pledge|unveil)|STRU +promise" $f >"$OUT/d3-$(basename $f).txt"
done
echo "--- log of the helper and of the authentication programs"
{ helper_log; grep -h -E "login_(passwd|skey|yubikey)" /var/log/secure /var/log/authlog /var/log/messages; } | tee "$OUT/d3-log.txt"
finish 0
