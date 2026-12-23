#!/bin/sh
# VT-007, row P-2 at the console: syspatch without an option on vt007-s.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
wait_relink
console_inv p2 'syspatch'
inv p2t-list 'syspatch -l'
end_run 0
