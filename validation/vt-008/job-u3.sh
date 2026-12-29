#!/bin/sh
# VT-008, row U-3, on a snapshot of vt008-p after row P-2: sysupgrade when the
# signed list of 8.0 cannot be retrieved. The host takes the list from the
# service before the job goes on (signal "hide-list") and puts it back at the
# end (signal "show-list"). With -R first, then without it: the tool then
# tries the list of the running release, which the service offers.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
ask hide-list 120 || end_run 1

# one NAME COMMAND: the invocation with the measurement before and after
one() {
	measure $1-a
	net_inv $1 "$2"
	measure $1-b
	ls -ld /home/_sysupgrade /bsd.upgrade /auto_upgrade.conf /etc/rc.firsttime 2>&1 |
	    tee "$O/$1-files.txt"
	ls -l /home/_sysupgrade 2>&1 | tee -a "$O/$1-files.txt"
}
one u3r "sysupgrade -n -R 8.0"
one u3n "sysupgrade -n"

ask show-list 120 || end_run 1
end_run 0
