#!/bin/sh
# VT-008, row I-2, first start: sysupgrade runs; the host removes the power
# while a set is retrieved (80-interrupt.py).
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
say cut
# the host watches the requests from this signal on
sleep 5
as_daemon "sysupgrade -n -R 8.0"
echo "sysupgrade ended with status $?"
end_run 0
