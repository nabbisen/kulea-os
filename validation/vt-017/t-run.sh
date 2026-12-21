#!/bin/sh
# VT-017: the test of one run in the session of the guest vt017-g, started by
# the launcher of the session (VT-032) as the session user: sh test.sh OUTDIR.
# The parameters of the run are in ~/.rig/in/t-params.sh (MODE, PROGRAM, PENV).
# PROGRAM is "package" (the program of the package, /usr/local/bin/vt017-proto)
# or "trial" (the program of the build with the feature trial, delivered with the
# run as t-proto-trial and copied to a scratch directory as vt017-proto).
out=$1
in=$HOME/.rig/in
. "$in/t-params.sh"
py=$(command -v python3 || command -v python3.14)
echo "python: $py; mode $MODE; program $PROGRAM; environment $PENV"
n=0
until pgrep -x xfce4-panel >/dev/null || [ "$n" -ge 120 ]; do sleep 1; n=$((n + 1)); done
sleep 10
case $PROGRAM in
package) prog=/usr/local/bin/vt017-proto ;;
trial)
	bin=/tmp/vt017-bin
	rm -rf "$bin"
	mkdir -m 700 "$bin"
	cp "$in/t-proto-trial" "$bin/vt017-proto"
	chmod 700 "$bin/vt017-proto"
	prog=$bin/vt017-proto ;;
esac
if [ -f "$in/t-proto-trial" ] && [ "$PROGRAM" != trial ]; then
	# the build with the feature trial, beside the package (row S-5 variants)
	bin=/tmp/vt017-bin
	rm -rf "$bin"
	mkdir -m 700 "$bin"
	cp "$in/t-proto-trial" "$bin/vt017-proto"
	chmod 700 "$bin/vt017-proto"
fi
trialbin=/tmp/vt017-bin/vt017-proto
echo "program: $prog $(sha256 -q "$prog")"
if [ "$MODE" = diag ]; then
	# Which library calls shmget(2)? Which switches does GTK know?
	echo "--- environment variables that libcairo, libgdk (in libgtk-4) and libX11 read"
	for l in /usr/local/lib/libcairo.so.* /usr/local/lib/libgtk-4.so.* /usr/X11R6/lib/libX11.so.*; do
		echo "$l:"
		strings "$l" | grep -E '^(CAIRO|GDK|GSK|GTK|XLIB|X)[A-Z_0-9]*$' | sort -u | tr '\n' ' '
		echo
	done
	echo "--- cairo: strings with xlib and shm"
	strings /usr/local/lib/libcairo.so.* | grep -i 'xlib.*shm\|shm.*xlib\|NO_SHM\|no-shm\|noshm' | head
	echo "--- tools for a screenshot"
	for c in xwd scrot import xdotool xwininfo xdpyinfo xrandr xprop; do printf '%s: ' "$c"; command -v "$c" || echo none; done
	echo "--- Xorg log: driver and acceleration"
	grep -E 'LoadModule|Loading|glamor|modesetting|Direct Rendering|AIGLX|dri|swrast|EGL' /var/log/Xorg.0.log 2>/dev/null | cut -c1-160 | head -30
	echo "--- script(1) with a command"
	script -c 'echo hello-from-script; id -un' /tmp/vt017-scripttest >/dev/null 2>&1
	ls -l /tmp/vt017-scripttest
	od -c /tmp/vt017-scripttest | head -8
	rm -f /tmp/vt017-scripttest
	echo "--- script(1) with the probe network of the package (what the terminal of a pledge abort receives)"
	mkdir -p /tmp/vt017-probe-data
	rm -f /tmp/vt017-scripttest2
	script -c "env XDG_DATA_HOME=/tmp/vt017-probe-data /usr/local/bin/vt017-proto network" /tmp/vt017-scripttest2 >/dev/null 2>&1
	echo "status of script: $?"
	ls -l /tmp/vt017-scripttest2
	od -c /tmp/vt017-scripttest2 | head -12
	rm -f /tmp/vt017-scripttest2
	rm -rf /tmp/vt017-probe-data
	echo "--- GTK_DEBUG=help"
	GTK_DEBUG=help VT017_ONLY=none timeout 8 "$prog" 2>&1 | grep -v 'Theme parser' | head -30
	echo "--- the renderer that GTK selects"
	GSK_DEBUG=renderer VT017_ONLY=none timeout 8 "$prog" 2>&1 | grep -v 'Theme parser' | head -10
	exit 0
fi
if [ "$MODE" = probes ]; then
	# Row S-5: each probe of the fixed design with the sets of the program, with
	# both calls (the package), and with one of them (the trial build, the same
	# sets). The refusal appears as the line that the program prints, or as the end
	# of the program by a signal; the system's messages of a refusal by pledge(2) go
	# to the terminal of the process, so each run has a pseudo-terminal (script(1))
	# and a record of ktrace(1).
	lines=$(dirname "$out")
	mkdir -p "$out"
	: "${PROBE_PACKAGE:=/usr/local/bin/vt017-proto}"
	sets_env="VT017_PLACE=start VT017_PROMISES='stdio rpath wpath cpath unix prot_exec flock'"
	paths="/etc/fonts/fonts.conf:r,/etc/fonts/conf.d:r,/etc/fonts/conf.avail:r,/usr/X11R6/lib:r,/usr/local/share/themes/Greybird:r"
	paths="$paths,/tmp/.X11-unix/X0:rw,$HOME/.Xauthority:r,$XDG_RUNTIME_DIR/at-spi:rw"
	data=/tmp/vt017-probe-data
	kdir=/tmp/vt017-probe-k
	rm -rf "$data" "$kdir"
	mkdir -p "$data" "$kdir"
	for variant in package both unveil pledge; do
		for probe in read write exec network; do
			name=$variant-$probe
			k=$kdir/$name.ktrace
			t=$kdir/$name.tty
			rm -f /tmp/vt017-probe "$k" "$t"
			case $variant in
			package) command="env XDG_DATA_HOME=$data $PROBE_PACKAGE $probe" ;;
			*)
				only=$variant
				[ "$variant" = both ] && only=
				command="env XDG_DATA_HOME=$data GSK_RENDERER=cairo VT017_ONLY=$only VT017_PATHS=$paths,$data/vt017-proto:rwc $sets_env $trialbin $probe" ;;
			esac
			echo "=== probe $name"
			echo "command: $command"
			# 1. under ktrace: what the program printed, how it ended, and its calls
			rm -f /tmp/vt017-probe
			ktrace -di -f "$k" sh -c "$command" >"$kdir/$name.stdout" 2>&1
			echo "exit status of the program: $? (128 + the number of a signal, when a signal ended it)"
			echo "--- what the program printed"
			cut -c1-200 "$kdir/$name.stdout" | head -n 5
			echo "--- ktrace: the refusal by pledge(2) and the signal, if any"
			kdump -f "$k" 2>/dev/null | tr -d '\\' | grep -E 'PLDG|PSIG' | cut -c1-160
			echo "--- ktrace: the calls with the path or the address of the probe, with the result"
			kdump -f "$k" 2>/dev/null | tr -d '\\' | grep -E -A1 'NAMI +"(/etc/hosts|/tmp/vt017-probe|/usr/bin/id)"|CALL +connect\(.*(sockaddr)' | grep -v '^--' | cut -c1-160 | tail -n 8
			kdump -f "$k" 2>/dev/null | tr -d '\\' | grep -E 'struct sockaddr \{ AF_INET' | cut -c1-160 | tail -n 2
			echo "--- file /tmp/vt017-probe: $(ls -l /tmp/vt017-probe 2>&1 | cut -c1-100)"
			# 2. in a terminal (script(1)): what the system writes to the terminal of the process
			rm -f /tmp/vt017-probe "$t"
			script -c "$command" "$t" >/dev/null 2>&1
			sleep 6	# script -c returns before the command ends: the diagnostic run showed an empty typescript read at once
			echo "--- what the terminal of the process received (script(1), a second run)"
			tr -d '\r' <"$t" | cut -c1-200 | head -n 8
		done
	done
	rm -rf "$kdir"
	exit 0
fi
# The test ends itself after its hard limit; from outside after OUTSIDE s.
case $MODE in
sets) "$py" "$in/t-sets.py" "$out" "$prog" "$SETS_RENDERER" "$SETS_PLACE" "${SETS_ONLY:-both}" "${SETS_PROMISES:-stdio}" "${SETS_PATHS:-}" & ;;
*) "$py" "$in/t-vt017.py" "$MODE" "$out" "$prog" $PENV & ;;
esac
pid=$!
( sleep "${OUTSIDE:-900}"; kill -KILL $pid 2>/dev/null ) &
watch=$!
wait $pid
status=$?
kill $watch 2>/dev/null
echo "t-vt017.py status $status"
exit $status
