#!/bin/sh
# VT-008, design item 8: the completion script started by the test user
# through doas(1) at a text console (65-again.py console ... nolink), on a
# snapshot of the state of row I-1 after its first start: "pending network".
# This start too had no link until the job began; the link is up now.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
S=/var/db/kulea/helper
# the script is run at the console only when the address can be reached
w=0
until ftp -Vo /dev/null "$SERVICE/rig/go" >/dev/null 2>&1 || [ $w -ge 60 ]; do
	sleep 2
	w=$((w + 2))
done
{
	echo "release: $(sysctl -n kern.osrelease)"
	sed 's/^/  | /' $S/upgrade
	echo "lines of /etc/rc.firsttime:"
	sed 's/^/  | /' /etc/rc.firsttime 2>/dev/null
} | tee "$O/c-upgrade-before.txt"
console_inv c-upgrade "/usr/local/libexec/kulea/kulea-upgrade"
{
	echo "release: $(sysctl -n kern.osrelease)"
	sed 's/^/  | /' $S/upgrade
	ls -l /etc/rc.firsttime 2>&1
} | tee "$O/c-upgrade-after.txt"
for f in /var/db/pkg/*/+CONTENTS; do
	n=${f%/+CONTENTS}
	echo "${n##*/} $(sed -n 's/^@signer //p' $f | sed -n 1p)"
done >"$O/c-upgrade-signers.txt"
echo "installed: $(grep -c . "$O/c-upgrade-signers.txt")"
awk '{ print $2 }' "$O/c-upgrade-signers.txt" | sort | uniq -c
end_run 0
