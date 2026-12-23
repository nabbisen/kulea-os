#!/bin/sh
# VT-012, row K-5: a program of the session user, started in the session as a
# start entry, runs passwd(1) for its own account with the passwords on standard
# input. Runs through in_session of job-lib.sh. usage: sh test.sh OUTDIR
# The passwords are written in two parts (job-accounts.sh); echo is a builtin,
# so that they are in no argument list.
out=$1
exec >"$out/k5.txt" 2>&1
cur=Quern7; cur=${cur}Lattice          # PW_TESTER
new=Gannet6; new=${new}Thistle         # PW_SECOND_NEW
bad=Murrey5; bad=${bad}Anvil           # PW_WRONG
echo "=== the process"
id
ps -ww -o pid,ppid,tt,args -p $$
if (: </dev/tty) 2>/dev/null; then echo "controlling terminal: yes"; else echo "controlling terminal: no"; fi
try() { # try TITLE: standard input is the lines of the standard input of the call
	echo "=== $1"
	/usr/bin/passwd
	echo "status $?"
}
{ echo "$bad"; echo "$new"; echo "$new"; } | try "wrong current password"
{ echo "$cur"; echo "31415926535"; } | try "a new password of digits only, given once"
{ echo "$cur"; echo "ab"; echo "ab"; } | try "a new password of two characters, given twice"
{ echo "$cur"; echo "$new"; echo "$bad"; } | try "the repetition differs"
{ echo "$cur"; echo "$new"; echo "$new"; } | try "current and new password"
{ echo "$new"; echo "ab"; echo "ab"; echo "ab"; echo "ab"; echo "ab"; } | try "a new password of two characters, given three times and then twice more"
