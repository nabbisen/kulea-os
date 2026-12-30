#!/bin/sh
# VT-008, rows I-1 to I-4: what a guest holds after an interruption, on a
# snapshot: the running release, the state of the completion script, the files
# of the upgrade, the packages with their signers, the output of
# /etc/rc.firsttime that arrived by mail, and a measurement, which is compared
# with that of an uninterrupted state (85-paths.py).
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
S=/var/db/kulea/helper
measure i-end
{
	echo "release: $(sysctl -n kern.osrelease)"
	ls -ld /bsd.upgrade /auto_upgrade.conf /etc/rc.firsttime /home/_sysupgrade 2>&1
	ls -l /home/_sysupgrade 2>&1
	sed 's/^/  | /' $S/upgrade 2>&1
	echo "lines of /etc/rc.firsttime:"
	sed 's/^/  | /' /etc/rc.firsttime 2>/dev/null
} | tee "$O/i-state.txt"
for f in /var/db/pkg/*/+CONTENTS; do
	n=${f%/+CONTENTS}
	echo "${n##*/} $(sed -n 's/^@signer //p' $f | sed -n 1p)"
done >"$O/i-signers.txt"
echo "installed: $(grep -c . "$O/i-signers.txt")"
echo "partial installations: $(grep -c '^partial-' "$O/i-signers.txt")"
awk '{ print $2 }' "$O/i-signers.txt" | sort | uniq -c
# the lines of the completion script in the mails of the first account
grep -E '^Subject:|^kulea-upgrade:' /var/mail/tester | grep -B1 '^kulea-upgrade:' |
    tee "$O/i-mail.txt"
rcctl ls failed >"$O/i-rcctl-failed.txt" 2>&1
# the mails of rc.firsttime whole, and the consistency check of pkg_add(1),
# which changes nothing with -n
awk '/^From /{if (keep) printf "%s", msg; msg = ""; keep = 0}
    {msg = msg $0 "\n"}
    /^Subject:.*rc\.firsttime/{keep = 1}
    END {if (keep) printf "%s", msg}' /var/mail/tester >"$O/i-mail-full.txt"
pkg_check -n -x >"$O/i-pkg_check.txt" 2>&1
echo "pkg_check -n ended with status $?"
end_run 0
