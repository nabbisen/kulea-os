#!/bin/sh
# VT-014: what a process of a session reads as its limits. usage: sh limits.sh
# The limits are read where they act: in this process, by ulimit(1) of the
# shell (the current "soft" and the upper "hard" value), not from the file of
# the class or the password file. Run by a test of the session, by an entry of
# the session start, by the terminal of the fallback session, and by the shell
# of the text console. The kilobytes are those of ksh(1) ulimit.
echo "moment: $(date '+%F %T') UTC"
echo "user and group: $(id -un) $(id -gn); login class (passwd file): $(userinfo "$(id -un)" 2>/dev/null | awk '$1 == "class" { print $2 }')"
echo "process: $$; parent chain:"
p=$$
while [ "$p" -gt 1 ]; do
	ps -o pid=,ppid=,user=,args= -p "$p" | cut -c1-110
	p=$(ps -o ppid= -p "$p" | tr -d ' ')
	[ -z "$p" ] && break
done
echo "data size (ulimit -d, kB):   current $(ulimit -S -d)   upper $(ulimit -H -d)"
echo "stack size (ulimit -s, kB):  current $(ulimit -S -s)   upper $(ulimit -H -s)"
echo "processes (ulimit -p):       current $(ulimit -S -p)   upper $(ulimit -H -p)"
echo "open files (ulimit -n):      current $(ulimit -S -n)   upper $(ulimit -H -n)"
echo "umask: $(umask)"
echo "KULEA_CLASS_FILE=${KULEA_CLASS_FILE:-(not set)}"
