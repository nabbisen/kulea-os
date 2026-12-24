#!/bin/sh
# VT-007: the states of the desktop guest from which rows M-1 to M-3 start.
# Installs every base patch. With REVERT=yes (the file "param" of the job) the
# last patch is then reverted, so that one patch is missing. The new state is
# recorded (40-rows.py, persist).
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/param"
begin_run
echo "=== state for rows M, REVERT=$REVERT"
wait_relink
inv m0-install 'syspatch'
_n=0
while [ "$_n" -lt 3 ] && [ -n "$(as_daemon 'syspatch -c' 2>/dev/null)" ]; do
	_n=$((_n + 1))
	wait_relink
	inv "m0-more-$_n" 'syspatch' || true
done
wait_relink
if [ "$REVERT" = yes ]; then
	inv m0-revert 'syspatch -r'
	wait_relink
fi
inv m0-check 'syspatch -c'
inv m0-list 'syspatch -l'
ls -l /usr/sbin/dbupdate
end_run 0
