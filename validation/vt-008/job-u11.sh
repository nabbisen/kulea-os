#!/bin/sh
# VT-008, rows U-11 and U-13, on a snapshot of the guest that went from the
# state "Armed" to the sign-in screen in one start without input
# (60-boot.py): what that start left, read from the system, then the keys,
# the check for base patches, and a sign-in. The host signs in at the sign-in
# screen when the job asks for it. Lines of the mail that describe the
# processor are counted and left out before anything leaves the guest.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
S=/var/db/kulea/helper
BIN=/usr/local/libexec/kulea/kulea-test-daemon

echo "release: $(sysctl -n kern.osrelease)"
echo "start of this system: $(date -r "$(sysctl -n kern.boottime)" -u '+%H:%M:%S')"

echo "=== the state of the upgrade"
sed 's/^/  | /' $S/upgrade | tee "$O/u11-state.txt"
ls -l /etc/rc.firsttime /etc/rc.firsttime.run /etc/rc.sysmerge /bsd.upgrade \
    /home/_sysupgrade 2>&1 | tee "$O/u11-files.txt"
# the times of the files that the steps wrote
for f in $S/upgrade $S/upgrade-* /var/db/pkg/quirks-*/+CONTENTS \
    /var/db/pkg/nettle-*/+CONTENTS /var/db/pkg/kulea-*/+CONTENTS; do
	[ -f "$f" ] && TZ=UTC stat -f '%Sm %N' -t '%H:%M:%S' "$f"
done | sort | tee "$O/u11-times.txt"
for f in $S/upgrade-*; do
	[ -f "$f" ] && cp "$f" "$O/u11-${f##*/}.txt"
done

echo "=== the mail of the first account, the messages of the upgrade"
awk '/^From /{if (keep) printf "%s", msg; msg = ""; keep = 0}
    {msg = msg $0 "\n"}
    /^Subject:.*(upgrade|rc\.sysmerge)/{keep = 1; seen = 1}
    /^Subject:.*rc\.firsttime/{if (seen) keep = 1}
    END {if (keep) printf "%s", msg}' /var/mail/tester >/tmp/mail.upgrade
grep -E '^(Subject|Date):' /tmp/mail.upgrade
# the message of rc.firsttime, which holds what the completion script printed
awk '/^From /{p = 0} /^Subject:.*rc\.firsttime/{p = 1} p' /tmp/mail.upgrade |
    grep -v -E -i 'cpu[0-9]|[0-9] ?[MG]Hz|(^|[^a-z])(vmx|svm)([^a-z]|$)|temperature' >"$O/u11-mail-firsttime.txt"
grep -c . "$O/u11-mail-firsttime.txt"

echo "=== packages"
pkg_info -q >"$O/u11-packages.txt"
for f in /var/db/pkg/*/+CONTENTS; do
	n=${f%/+CONTENTS}
	echo "${n##*/} $(sed -n 's/^@signer //p' $f | sed -n 1p)"
done >"$O/u11-signers.txt"
echo "installed: $(grep -c . "$O/u11-packages.txt")"
awk '{ print $2 }' "$O/u11-signers.txt" | sort | uniq -c

echo "=== the test daemon, started by this start"
{
	_p=$(pgrep -U _kuleatest)
	echo "installed: $(pkg_info -q | grep kulea-test-daemon)"
	echo "process $_p"
	echo "file number of the program it runs: $(fstat -p "$_p" |
	    awk '$4 == "text" { print $6 }')"
	echo "file number of the installed program: $(ls -i $BIN | awk '{ print $1 }')"
} | tee "$O/u11-daemon.txt"
rcctl ls failed 2>&1 | tee "$O/u11-rcctl-failed.txt"

echo "=== U-13: the keys, and the check for base patches"
ls /etc/signify | tee "$O/u13-signify.txt"
cat /etc/installurl
net_inv u13-syspatch "syspatch -c"

echo "=== U-13: the session that xenodm starts"
pgrep -q -x xenodm && echo "xenodm runs"
ask sign-in 600
w=0
until pgrep -q -U tester -x xfce4-session || [ $w -ge 120 ]; do
	sleep 2
	w=$((w + 2))
done
if pgrep -q -U tester -x xfce4-session; then
	echo "xfce4-session of tester runs after $w s"
else
	echo "no xfce4-session of tester within $w s"
fi
sleep 30
ps -U tester -o command | tee "$O/u13-processes.txt"
say capture-session
sleep 5
tail -20 /home/tester/.xsession-errors 2>/dev/null | tee "$O/u13-session-errors.txt"
end_run 0
