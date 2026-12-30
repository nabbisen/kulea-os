#!/bin/sh
# VT-008, design item 8: "sysmerge -b" without a terminal and then at a text
# console (65-again.py console), on a snapshot of vt008-hu, the state after
# the first start with the completion held back.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
inv d-sysmerge "sysmerge -b"
console_inv c-sysmerge "sysmerge -b"
end_run 0
