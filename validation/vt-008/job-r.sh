#!/bin/sh
# VT-008, rows U-6, U-9, and U-11 read again, in the start that ran the
# upgrade (65-again.py start): the job runs as soon as /etc/rc of that start
# has ended. It reads: the state; the program that the test daemon executes;
# the failed services; /etc/rc.firsttime; the start times of the processes
# that the package services, rc.local, and xenodm started; the lines of
# /etc/rc and /etc/rc.local that set their order; and the lines of the mail of
# rc.firsttime that the script and the installer's lines wrote.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
S=/var/db/kulea/helper
BIN=/usr/local/libexec/kulea/kulea-test-daemon

{
	echo "release: $(sysctl -n kern.osrelease)"
	echo "start of this system: $(date -r "$(sysctl -n kern.boottime)" -u '+%H:%M:%S')"
	echo "read at: $(date -u '+%H:%M:%S')"
	TZ=UTC stat -f '%Sm %N' -t '%H:%M:%S' $S/upgrade
} | tee "$O/r-start.txt"
sed 's/^/  | /' $S/upgrade | tee "$O/r-state.txt"
ls -l /etc/rc.firsttime /etc/rc.firsttime.run /etc/rc.sysmerge /bsd.upgrade \
    /home/_sysupgrade 2>&1 | tee "$O/r-files.txt"

{
	_p=$(pgrep -U _kuleatest)
	echo "installed: $(pkg_info -q | grep kulea-test-daemon)"
	echo "process $_p"
	echo "file number of the program it runs: $(fstat -p "$_p" |
	    awk '$4 == "text" { print $6 }')"
	echo "file number of the installed program: $(ls -i $BIN | awk '{ print $1 }')"
} | tee "$O/r-daemon.txt"
rcctl ls failed 2>&1 | tee "$O/r-rcctl-failed.txt"
echo "failed services: $(grep -c . "$O/r-rcctl-failed.txt")"

# one line for each of the three: the time at which the process started
{
	for p in "$(pgrep -U _kuleatest)" "$(pgrep -f '^sh /root/rig/agent.sh' | sed -n 1p)" \
	    "$(pgrep -U 0 -x xenodm | sed -n 1p)"; do
		[ -n "$p" ] && ps -ww -p "$p" -o lstart= -o command=
	done
} | tee "$O/r-process-starts.txt"
grep -n -E 'run_upgrade_script (sysmerge|firsttime)|starting network daemons|starting package daemons|pkg_scripts|sh /etc/rc\.local|starting local daemons|xenodm' /etc/rc |
    tee "$O/r-rc-lines.txt"
sed 's/^/  | /' /etc/rc.local | tee "$O/r-rc-local.txt"
sed -n 1,4p /var/log/xenodm.log | tee "$O/r-xenodm.txt"

awk '/^From /{p = 0} /^Subject:.*rc\.firsttime/{p = 1} p' /var/mail/tester |
    grep -E '^(Subject:|kulea-upgrade: (running|route|U6|state: step complete|complete)|fw_update|Checking for|Run syspatch)' |
    tee "$O/r-mail-lines.txt"
end_run 0
