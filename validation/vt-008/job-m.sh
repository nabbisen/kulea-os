#!/bin/sh
# VT-008, rows M-1 to M-5, the configuration merge. With READONLY=1
# (job-mread.sh) it only reads what a state holds of the files of the
# deviations and of the merge: used on vt008-p, before the upgrade.
#
# Without it, on a snapshot of a guest after the start that ran the upgrade,
# with the completion script held back:
#   1. reads the state and the report of the first "sysmerge -b" (mail);
#   2. runs "sysmerge -b" again;
#   3. runs the completion script once, as a daemon runs it;
#   4. reads the state again, and runs "sysmerge -b" once more.
# With MADE=1 (job-mmade.sh) the reference /etc/pf.conf of the installed etc
# set is changed before step 2, since it is the same file in 7.9 and in 8.0
# (row P-3; H-005-05, section 11, item 5). THIS CASE IS MADE: the copy of the
# set is put in the place of /var/sysmerge/etc.tgz, which only sysmerge(8)
# reads after the installation. Its CVS Id has a higher revision, as a change
# by OpenBSD would have. Step 2 then runs twice.
#
# No key, no checksum of a key, and no field of /etc/master.passwd is printed.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
SELF=/usr/local/libexec/kulea/kulea-upgrade
S=/var/db/kulea/helper

# entry PATH: mode, owner, group, checksum, and path; or that it is absent.
entry() {
	if [ -f "$1" ]; then
		echo "$(stat -f '%Sp %Su %Sg' "$1") $(sha256 -q "$1") $1"
	else
		echo "absent $1"
	fi
}

# files: the files of the deviations, DEV-01 to DEV-09, and of the merge.
files() {
	echo "=== DEV-01"
	entry /etc/pf.conf
	sed -n '1,2p' /etc/pf.conf
	grep -n -E 'port (9|25)$' /etc/pf.conf
	echo "=== DEV-02"
	entry /etc/rc.conf.local
	sed 's/^/  | /' /etc/rc.conf.local
	echo "rcctl ls on: $(rcctl ls on | tr '\n' ' ')"
	echo "xenodm flags: $(rcctl get xenodm flags)"
	echo "=== DEV-03"
	entry /etc/login.conf.d/kulea
	echo "=== DEV-04"
	entry /etc/doas.conf
	sed 's/^/  | /' /etc/doas.conf
	echo "=== DEV-05"
	for _f in /etc/signify/kuleatest-*; do
		echo "$(stat -f '%Sp %Su %Sg' "$_f") $_f"
	done
	echo "=== DEV-06, DEV-07"
	for _f in /etc/apm/suspend /etc/apm/hibernate /etc/apm/resume \
	    /etc/hotplug/attach /etc/hotplug/detach; do
		entry $_f
	done
	echo "=== DEV-08"
	if grep -q '^root:\*\*\*\*\*\*\*\*\*\*\*\*\*:' /etc/master.passwd; then
		echo "the password field of root holds 13 asterisks"
	else
		echo "the password field of root holds another value"
	fi
	echo "=== DEV-09"
	entry /etc/sysmerge.ignore
	sed 's/^/  | /' /etc/sysmerge.ignore 2>/dev/null
	echo "=== interface files"
	for _f in /etc/hostname.*; do
		entry "$_f"
		sed 's/^/  | /' "$_f"
	done
	echo "=== further files of the etc set"
	entry /etc/ssl/cert.pem
	entry /etc/ssh/sshd_config
	grep -n '^MaxAuthTries' /etc/ssh/sshd_config
	entry /etc/login.conf
}

# reference: the sum file of the last comparison, and the installed etc set.
reference() {
	T=$(mktemp -d /tmp/ref.XXXXXXXXXX) || return 1
	(cd "$T" && tar -xzpf /var/sysmerge/etc.tgz)
	for _f in ./etc/pf.conf ./etc/ssl/cert.pem ./etc/ssh/sshd_config ./etc/login.conf; do
		echo "$_f"
		echo "  installed file: $(cd / && sha256 -q $_f 2>/dev/null)"
		echo "  etcsum:         $(sed -n "s|^SHA256 ($_f) = ||p" /var/sysmerge/etcsum)"
		echo "  etc.tgz:        $(sha256 -q "$T/$_f")"
		echo "  its CVS Id:     $(sed -n '/[$]OpenBSD:.*Exp [$]/{p;q;}' "$T/$_f")"
	done
	rm -rf "${T:?}"
	echo "=== backups of sysmerge"
	ls /var/sysmerge/backups/etc /var/sysmerge/backups/etc/* 2>/dev/null
}

# read_state NAME: the files, the reference, and the records of the
# completion script.
read_state() {
	files | tee "$O/$1-files.txt"
	reference | tee "$O/$1-reference.txt"
	if [ -d $S ]; then
		for _f in $S/upgrade $S/upgrade-unmerged $S/upgrade-apply $S/upgrade-sysmerge; do
			[ -f "$_f" ] || continue
			echo "--- $_f"
			sed 's/^/  | /' "$_f"
		done | tee "$O/$1-records.txt"
	fi
}

# merge NAME: "sysmerge -b", its report, and what it leaves for later.
merge() {
	inv "$1" "sysmerge -b"
	{
		sed 's/^/  | /' "$O/$1.out"
		echo "=== left for later"
		find /tmp/sysmerge.* -type f 2>/dev/null |
		    sed 's|^/tmp/sysmerge\.[^/]*|/tmp/sysmerge.XXXXXXXXXX|'
		echo "=== lines of /var/sysmerge/etcsum for these files"
		for _f in ./etc/pf.conf ./etc/ssl/cert.pem ./etc/ssh/sshd_config; do
			echo "$_f: $(grep -cF "($_f)" /var/sysmerge/etcsum)"
		done
	} | tee "$O/$1-report.txt"
	rm -rf /tmp/sysmerge.*
}

# the mail of the first account: the reports of rc.sysmerge
mail_report() {
	awk '/^From /{if (keep) printf "%s", msg; msg = ""; keep = 0}
	    {msg = msg $0 "\n"}
	    /^Subject:.*rc\.sysmerge/{keep = 1}
	    END {if (keep) printf "%s", msg}' /var/mail/tester |
	    grep -E '^(From|To|Date|Subject):|^(===>|----|\*\*\*\*|!!!!)'
}

echo "release: $(sysctl -n kern.osrelease)"
read_state m-before
if [ "${READONLY:-0}" = 1 ]; then
	end_run 0
fi
echo "=== the report of the first start"
mail_report | tee "$O/m-mail.txt"
echo "/root/.forward: $(cat /root/.forward 2>/dev/null)"

if [ "${MADE:-0}" = 1 ]; then
	echo "=== THE MADE CASE: a changed reference of /etc/pf.conf"
	T=$(mktemp -d /tmp/made.XXXXXXXXXX) || end_run 1
	(cd "$T" && tar -xzpf /var/sysmerge/etc.tgz) || end_run 1
	sed '1s/v 1\.55 /v 1.56 /' "$T/etc/pf.conf" >"$T/pf.new" &&
	    echo "# VT-008: a change of the reference, made for this case" >>"$T/pf.new" &&
	    cat "$T/pf.new" >"$T/etc/pf.conf" && rm "$T/pf.new" || end_run 1
	_sum=$(sha256 -q "$T/etc/pf.conf")
	sed -i "s|^SHA256 (./etc/pf.conf) = .*|SHA256 (./etc/pf.conf) = $_sum|" \
	    "$T/var/sysmerge/etcsum" || end_run 1
	(cd "$T" && tar -czpf /var/sysmerge/etc.tgz .) || end_run 1
	rm -rf "${T:?}"
	reference | tee "$O/m-made-reference.txt"
	merge m-made-run1
	merge m-made-run2
else
	merge m-second-run
fi

echo "=== the completion script"
net_inv m-completion "$SELF"
read_state m-after
merge m-run-after
end_run 0
