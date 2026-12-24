# VT-007: functions of the jobs of the rows (job-*.sh), read after
# validation/vt-015/job-lib.sh. Not run by itself.
#
# The conditions of an invocation (H-005-01, section 5, design item 4;
# RFC 005, section 5.8, rule 1). "inv" runs a command in the way rc_exec of
# /etc/rc.d/rc.subr runs a daemon:
#     su -fl -c daemon -s /bin/sh root -c "COMMAND"
# as root, without a controlling terminal (the job of the agent has none),
# with standard input from /dev/null, and standard output and standard error
# into two files.
#
# Every file of a run is written to a memory filesystem on /mnt. It is not of
# the type ffs, so the measurement of VT-027 does not walk it, and the files of
# the rig do not appear among the paths that a tool changed.
#
#   begin_run                mounts /mnt and makes the directory $O
#   inv NAME 'COMMAND'       one invocation: NAME.cmd, NAME.out, NAME.err,
#                            NAME.status, NAME.time (seconds)
#   net_inv NAME 'COMMAND'   the same, with the traffic of port 80 captured:
#                            NAME.net lists each request of the invocation with
#                            the bytes that the guest received for it
#   mark NAME                a request to the service that marks a point in
#                            the log of its requests (answered with 404)
#   measure LABEL            the measurement of VT-027 (measure.pl) into
#                            LABEL.measure; the program is a file of the job
#   end_run STATUS           packs $O into one archive and ends the job

SERVICE=http://10.0.2.100

begin_run() {
	mount | grep -q ' on /mnt ' || mount_mfs -s 512m swap /mnt || exit 1
	O=/mnt/o
	OUT=/mnt/out
	mkdir -p "$O" "$OUT"
	echo "--- conditions"
	date -u '+%Y-%m-%dT%H:%M:%SZ'
	uname -a | sed 's/^\([^ ]* [^ ]* [^ ]* [^ ]*\).*/\1/'
	echo "controlling terminal of the job: $(ps -o tty= -p $$)"
	echo "/etc/installurl: $(cat /etc/installurl 2>/dev/null)"
}

mark() {
	ftp -Vo /dev/null "$SERVICE/vt-007-mark/$1" >/dev/null 2>&1 || true
}

# as_daemon 'COMMAND': the form of rc_exec of rc.subr.
as_daemon() {
	su -fl -c daemon -s /bin/sh root -c "$1"
}

# seconds since the epoch, with fractions
clock() {
	perl -MTime::HiRes=time -e 'printf "%.2f\n", time'
}

inv() {
	_name=$1
	printf '%s\n' "$2" >"$O/$_name.cmd"
	mark "$_name-begin"
	_start=$(clock)
	as_daemon "$2" </dev/null >"$O/$_name.out" 2>"$O/$_name.err"
	_status=$?
	_end=$(clock)
	mark "$_name-end"
	_dur=$(echo "$_end $_start" | awk '{printf "%.1f", $1 - $2}')
	echo "$_status" >"$O/$_name.status"
	echo "$_dur" >"$O/$_name.time"
	echo "--- $_name: $2"
	echo "exit status $_status after $_dur s"
	echo "standard output:"
	head -60 "$O/$_name.out"
	echo "standard error:"
	head -40 "$O/$_name.err"
	return "$_status"
}

net_inv() {
	_cap=$1
	# the capture loses fewer packets with the largest buffer of bpf(4); a
	# setting of the running system, not a file
	sysctl net.bpf.bufsize="$(sysctl -n net.bpf.maxbufsize)" >/dev/null
	tcpdump -n -i vio0 -s 512 -w "/mnt/$_cap.pcap" tcp and host 10.0.2.100 >/dev/null 2>"/mnt/$_cap.tcpdump" &
	_tcpdump=$!
	sleep 2
	inv "$1" "$2"
	_inv=$?
	sleep 2
	kill -INT "$_tcpdump" 2>/dev/null
	wait "$_tcpdump" 2>/dev/null
	perl "$DIR/net.pl" "/mnt/$_cap.pcap" >"$O/$_cap.net"
	echo "requests with the bytes received:"
	head -60 "$O/$_cap.net"
	grep -i 'dropped' "/mnt/$_cap.tcpdump"
	rm -f "/mnt/$_cap.pcap"
	return "$_inv"
}

measure() {
	echo "--- measurement $1"
	perl "$DIR/measure.pl" "$1" >"$O/$1.measure" 2>"$O/$1.measure-err"
	tail -3 "$O/$1.measure"
}

# console_inv NAME 'COMMAND': the same command at the console (design item 4):
# root signs in at a text console and runs it under script(1), so that it has
# a terminal. The transcript is NAME.tty, its status NAME.tty-status. The
# serial port is held by the agent of the rig, so the run at the console says
# that it has ended with a file, and the job passes that on to the host.
console_inv() {
	rm -f "/tmp/console-done-$1"
	cat >"/tmp/console-$1.sh" <<EOF
cd /root
# script(1) exits with 0 whatever the command returns, so the command writes
# its status itself.
script -c '$2; echo \$? >/mnt/o/$1.tty-status' /mnt/o/$1.tty >/dev/null
: >/tmp/console-done-$1
EOF
	mark "$1-tty-begin"
	say "console-$1"
	_w=0
	while [ ! -f "/tmp/console-done-$1" ] && [ "$_w" -lt 1800 ]; do
		sleep 2
		_w=$((_w + 2))
	done
	[ -f "/tmp/console-done-$1" ] && echo "CONSOLE-DONE $1"
	ask "console-$1" 600
	mark "$1-tty-end"
	rm -f "/tmp/console-$1.sh" "/tmp/console-done-$1"
	echo "--- at the console: $2"
	echo "exit status $(cat /mnt/o/$1.tty-status 2>/dev/null)"
	dd if="/mnt/o/$1.tty" bs=4000 count=1 2>/dev/null | tr '\r' '\n' | tail -30
	# a transcript with progress meters may not end its last line, and the
	# rig reads a signal of the job only at the start of a line
	echo
}

# wait_relink: until no relinking of the kernel runs, the test of syspatch(8).
relinking() {
	pgrep -U 0 -qxf '/bin/ksh .*reorder_kernel$'
}
wait_relink() {
	_w=0
	while relinking && [ "$_w" -lt 1800 ]; do
		sleep 5
		_w=$((_w + 5))
	done
	echo "relinking of the kernel: ended (waited $_w s)"
}

# state NAME: the read-back of the tools, into the output and into a file.
boot_and_patches() {
	echo "--- $1"
	echo "start of the system: $(sysctl -n kern.boottime) ($(date -r "$(sysctl -n kern.boottime)" -u '+%Y-%m-%dT%H:%M:%SZ'))"
	ls -lnT /var/syspatch 2>/dev/null
}

end_run() {
	(cd "$O" && tar -czf "$OUT/run.tgz" -- *) || echo "the archive of the run failed"
	finish "$1"
}
