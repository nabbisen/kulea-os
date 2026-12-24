#!/bin/sh
# VT-007, row K-5: applications to restart (KOS-ARC-06, section 4.5, item 2),
# carried out by hand. On vt007-d: tester signs in to the desktop, programs of
# the three cases run (t-k5.sh), pkg_add -u updates the packages, and root
# compares, for each updated package, the names of the files that it and the
# packages that depend on it install with the command names of the processes of
# the session. Beside it, what each process loads (ldd(1) of its program), the
# evidence of whether the process uses a file of an updated package.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
wait_relink
echo "=== row K-5"
pkg_info -q | sort >"$O/installed-before.txt"

session_hook() {
	[ "$1" = update ] || return 0
	ps -U tester -o pid=,comm=,args= >"$O/k5-processes.txt"
	# What each process loads, before the update: the program named by the
	# first word of its arguments, when it is a file.
	while read -r pid comm args; do
		prog=${args%% *}
		prog=${prog%:}
		case $prog in
		/*) ;;
		*) prog=$(PATH=$PATH:/usr/X11R6/bin command -v "$prog" 2>/dev/null) ;;
		esac
		[ -f "$prog" ] || { echo "$pid $comm: program not found: $args"; continue; }
		echo "$pid $comm $prog"
		{ echo "$prog"; ldd "$prog" 2>/dev/null | awk '$NF ~ /^\// {print $NF}'; } |
		    sed "s/^/  loads: /"
	done <"$O/k5-processes.txt" >"$O/k5-loads.txt"

	net_inv k5-update 'pkg_add -u -I -x'
	pkg_info -q | sort >"$O/installed-after.txt"
	diff "$O/installed-before.txt" "$O/installed-after.txt" | sed -n 's/^> //p' >"$O/k5-updated.txt"
	perl "$DIR/restart.pl" "$O/k5-updated.txt" "$O/k5-processes.txt" "$O/k5-loads.txt" >"$O/k5-result.txt"
	cat "$O/k5-result.txt"
}

ask signin 600
in_session t-k5.sh 900
end_run 0
