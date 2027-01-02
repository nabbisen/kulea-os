# VT-033: a command at the console (H-005-01, design item 4). Read by
# job-prepare.sh and job-assemble.sh of a run that has the file "at-console".
#
#   console_run NAME 'COMMAND'
#
# root signs in at the text console of the guest and runs COMMAND under
# script(1); 30-run.py types that. NAME.tty holds the transcript with both
# outputs, NAME.tty-status the status, which the command writes itself. The
# functions of the earlier tasks wait for an answer over the network, and the
# assembly machine has its interface down: the job waits 30 s for the host to
# sign out instead. The wait for the command ends after 1800 s.
console_run() {
	rm -f "/tmp/console-done-$1"
	echo "$2" >"$O/$1.cmd"
	cat >"/tmp/console-$1.sh" <<END
cd /root
script -c '$2; echo \$? >$O/$1.tty-status' $O/$1.tty >/dev/null
: >/tmp/console-done-$1
END
	say "console-$1"
	_w=0
	while [ ! -f "/tmp/console-done-$1" ] && [ "$_w" -lt 1800 ]; do
		sleep 2
		_w=$((_w + 2))
	done
	[ -f "/tmp/console-done-$1" ] && echo "CONSOLE-DONE $1"
	sleep 30
	rm -f "/tmp/console-$1.sh" "/tmp/console-done-$1"
	echo "--- at the console: $2"
	echo "exit status $(cat "$O/$1.tty-status" 2>/dev/null)"
	tail -30 "$O/$1.tty" | tr '\r' '\n'
}
