#!/bin/sh
# VT-014, rows C-1 and C-3: test in the session. usage: sh test.sh OUTDIR
# This program is started by the launcher of the rig, an entry of the session
# start (autostart): a process of the session that xenodm started. It reads
# its limits (limits.sh) and writes them to the result.
out=$1
sh "$HOME/.rig/limits.sh" >"$out/limits-session-test.txt" 2>&1
