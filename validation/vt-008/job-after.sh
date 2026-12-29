#!/bin/sh
# VT-008, rows U-5 and U-6, on a snapshot of a guest after the start that ran
# the upgrade: what the upgrade and the first start left, from the files of
# the system and the mail of root (the installer aliases root to the account
# that it set up, here tester). Lines that describe the processor are
# counted and left out before anything leaves the guest.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
# filter IN OUT: without the lines that describe the processor
filter() {
	grep -v -E -i 'cpu[0-9]|[0-9] ?[MG]Hz|vmx|svm|temperature' "$1" >"$2"
	echo "$2: $(grep -c . "$2") lines; left out: $(($(wc -l <"$1") - $(wc -l <"$2")))"
}

echo "release: $(sysctl -n kern.osrelease)"
echo "start of this system: $(date -r "$(sysctl -n kern.boottime)" -u '+%Y-%m-%dT%H:%M:%SZ')"
{
	ls -l /bsd /bsd.upgrade /auto_upgrade.conf /etc/rc.firsttime /etc/rc.firsttime.run \
	    /etc/rc.sysmerge /etc/rc.sysmerge.run
	ls -ld /home/_sysupgrade
	ls -l /home/_sysupgrade
} 2>&1 | tee "$O/after-files.txt"

# the mail of root: the outputs of rc.firsttime and the log of the upgrade
grep -E '^root:' /etc/mail/aliases
for box in root tester; do
	[ -f /var/mail/$box ] || continue
	echo "/var/mail/$box:"
	grep -E '^(Subject|Date):' /var/mail/$box
done
# of the mail of that account, the messages of the upgrade only: not those of
# the installation of 7.9
awk '/^From /{if (keep) printf "%s", msg; msg = ""; keep = 0}
    {msg = msg $0 "\n"}
    /^Subject:.*(upgrade|rc\.sysmerge)/{keep = 1; seen = 1}
    /^Subject:.*rc\.firsttime/{if (seen) keep = 1}
    END {if (keep) printf "%s", msg}' /var/mail/tester >/tmp/mail.upgrade
filter /tmp/mail.upgrade "$O/after-mail.txt"
ls -l /var/log/*.log* /var/sysmerge 2>&1 | tee "$O/after-logs.txt"
grep -E 'sysupgrade|reboot|savecore|fw_update|sysmerge|kulea|rc\.' /var/log/messages >/tmp/messages.pick
filter /tmp/messages.pick "$O/after-messages.txt"

if [ -f /var/db/kulea/helper/upgrade ]; then
	sed 's/^/  | /' /var/db/kulea/helper/upgrade | tee "$O/after-state.txt"
fi
ls /var/db/kulea/helper 2>&1
for f in /var/db/kulea/helper/upgrade-*; do
	[ -f "$f" ] && cp "$f" "$O/after-${f##*/}.txt"
done
rcctl ls failed >"$O/after-rcctl-failed.txt" 2>&1
cat "$O/after-rcctl-failed.txt"
end_run 0
