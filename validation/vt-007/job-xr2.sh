#!/bin/sh
# VT-007, second part, row XR-2: the consistency check of the packages on a
# state after a removal of power, without a further removal. The check that is
# to change nothing, whether it changes a path, the check that repairs, and the
# first one again.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/xlib.sh"
. "$DIR/param"
begin_run
wait_relink
readback state
measure state
inv check-n 'pkg_check -n -I'
measure after-check-n
inv check-f 'pkg_check -f -I'
measure after-check-f
inv check-again 'pkg_check -n -I'
readback repaired
end_run 0
