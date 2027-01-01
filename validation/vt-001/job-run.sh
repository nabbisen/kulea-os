# VT-001: one run of the installation by the prototype (rows N-1 to N-8 and
# E-1 to E-3). Run by root in the environment guest by the agent of the rig.
#
# The files of the job: backend.sh, response.conf, template, and param, which
# sets CIPHER (plain or encrypt), STANDIN (empty, or the word "standin": the
# prototype replaces the one name sbin/mknod of the tree, and mknod-standin.sh
# is a file of the job), and PART:
#   daemon    the prototype is invoked as design item 4 of H-005-01 fixes it
#   console   the same invocation at a console
#   control   the script is not started; the job waits CONTROL seconds, so
#             that what the running system writes by itself is known
#
# In every part the packets of the network interface are captured. The
# invocation runs under ktrace(1), which records the argument vector and the
# environment of every program that it and its descendants start (trace.pl).
# While the invocation as a daemon runs, the files of the changed root are
# searched for the marker values at each step that the prototype names.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/param"
TARGET=sd1
begin_run
wait_relink
echo "=== part $PART, cipher $CIPHER, stand-in: ${STANDIN:-no}"
echo "securelevel: $(sysctl -n kern.securelevel)"
mkdir -p /mnt/in /mnt/res
cp "$DIR/backend.sh" "$DIR/response.conf" "$DIR/template" /mnt/in/ || end_run 1
chmod 600 /mnt/in/response.conf
if [ -n "$STANDIN" ]; then
	cp "$DIR/mknod-standin.sh" /mnt/in/ || end_run 1
fi
disks() {
	echo "--- $1"
	sysctl -n hw.disknames | sed 's/:[0-9a-f]*/:DUID/g'
	mount
	swapctl -l
	bioctl softraid0 2>&1
}
disks "disks before" >"$O/disks-before.txt" 2>&1
# every packet of the one interface; the service of the rig is 10.0.2.100
tcpdump -n -s 256 -i vio0 -w /mnt/net.pcap >/dev/null 2>&1 &
_tcpdump=$!

# the files of the changed root that hold a marker value, or the hash of the
# account password; the filesystems that the script mounted are not walked
in_the_tree() {
	[ -d /vt001/tree ] || return 0
	echo "--- at the step $1"
	find /vt001/tree -xdev -type f 2>/dev/null | while IFS= read -r f; do
		for m in $MARKERS; do
			grep -q -a -F "$m" "$f" 2>/dev/null && echo "$m in ${f#/vt001/tree}"
		done
		grep -q -a -F "$HASH" "$f" 2>/dev/null && echo "the hash in ${f#/vt001/tree}"
	done
}
HASH=$(sed -n 's/^Password for user vt001user = //p' /mnt/in/response.conf)
MARKERS="vt001-password-marker-Zw4 vt001-passphrase-marker-Kq7"
# row E-4: ASSEMBLE is empty; or "yes", the volume on the target (sd1a) is
# attached before the run with the test passphrase; or "further", the volume on
# the further disk (sd3a). ANYWAY is empty, or the prototype starts the script
# although a volume is assembled
if [ -n "${ASSEMBLE:-}" ]; then
	case $ASSEMBLE in
	yes) _chunk=sd1a ;;
	further) _chunk=sd3a ;;
	*) end_run 1 ;;
	esac
	print -r -- vt001-passphrase-marker-Kq7 | bioctl -s -c C -l $_chunk softraid0 || end_run 1
	echo "assembled before the run:"
	bioctl softraid0
fi
# STOPAT is empty, or the step at which the request to stop is sent
INVOCATION="${STOPAT:+env VT001_STOP_AT=$STOPAT }${ANYWAY:+env VT001_ANYWAY=1 }ktrace -i -t xX -f /mnt/ktrace.out ksh /mnt/in/backend.sh install sd2a 8.0/amd64 /mnt/in/response.conf /mnt/in/template $TARGET $CIPHER /mnt/res${STANDIN:+ $STANDIN}"
# row N-5: two settings of the running system that the script can set
outside() {
	echo "--- $1"
	ifconfig lo0
	wsconsctl keyboard.encoding
}
outside before >"$O/outside.txt" 2>&1
_encoding=$(wsconsctl -n keyboard.encoding)
measure before
_log=$(wc -l </var/log/messages | tr -d ' ')

case $PART in
console)
	console_inv install "$INVOCATION"
	;;
control)
	sleep "$CONTROL"
	;;
daemon)
	inv install "$INVOCATION" >"$O/invocation.txt" 2>&1 &
	_pid=$!
	_marked=
	# each step that the prototype names is marked in the log of the
	# service, whose times the host compares with the pauses of the guard
	while kill -0 $_pid 2>/dev/null; do
		for s in $(sed -n 's/^backend: step //p' "$O/install.out" 2>/dev/null); do
			case " $_marked " in
			*" $s "*) ;;
			*)	mark "vt001-step-$s"
				in_the_tree "$s" >>"$O/tree-markers.txt"
				_marked="$_marked $s"
				;;
			esac
		done
		sleep 1
	done
	wait $_pid
	cat "$O/invocation.txt"
	;;
esac

outside after >>"$O/outside.txt" 2>&1
wsconsctl keyboard.encoding="$_encoding" >/dev/null 2>&1
measure after
# the lines that the system logged during the invocation, on disks only
tail -n +$((_log + 1)) /var/log/messages | grep -E ' /bsd: (sd|softraid|vnd|scsibus)' |
    cut -d' ' -f5- >"$O/messages.txt"
kill $_tcpdump
wait $_tcpdump
{
	echo "packets captured on vio0 during the invocation: $(tcpdump -n -r /mnt/net.pcap 2>/dev/null | wc -l | tr -d ' ')"
	echo "--- of them, those that are not with the service of the rig"
	tcpdump -n -r /mnt/net.pcap 'not host 10.0.2.100' 2>/dev/null | cut -d' ' -f2-
	echo "--- end"
} >"$O/network.txt"
rm -f /mnt/net.pcap
if [ -f /mnt/ktrace.out ]; then
	kdump -f /mnt/ktrace.out | perl "$DIR/trace.pl" "$O/execs.txt" $MARKERS "$HASH" >"$O/trace.txt"
	rm -f /mnt/ktrace.out
fi
disks "disks after" >"$O/disks-after.txt" 2>&1
for f in /mnt/res/*; do
	[ -f "$f" ] && cp "$f" "$O/"
done
status=0
if [ "$PART" != control ]; then
	grep -q '^outcome: completed$' "$O/report.txt" || status=1
fi
end_run $status
