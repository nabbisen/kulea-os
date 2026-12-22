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
if [ -f "$in/t-proto-inspect" ]; then
	# the build with the feature inspect (level 2), for the rows V
	mkdir -p -m 700 /tmp/vt017-bin
	cp "$in/t-proto-inspect" /tmp/vt017-bin/vt017-inspect
	chmod 700 /tmp/vt017-bin/vt017-inspect
	export VT017_INSPECT=/tmp/vt017-bin/vt017-inspect
fi
echo "program: $prog $(sha256 -q "$prog")"
if [ "$MODE" = s5 ]; then
	sleep 30
	echo "--- the autostart entries"
	for f in "$HOME"/.config/autostart/vt017-*.desktop; do echo "$f"; grep '^Exec' "$f"; done
	echo "--- instances of the program now"
	pgrep -lf vt017-proto || echo none
	echo "--- core files of the program"
	ls -l "$HOME"/vt017-proto.core /tmp/vt017-proto.core /vt017-proto.core 2>&1
	echo "--- files of the session in the home directory that name the program or a probe"
	ls -la "$HOME" | head -n 30
	for f in "$HOME"/.xsession-errors "$HOME"/.cache/xfce4/*.log "$HOME"/.cache/sessions/*; do
		[ -f "$f" ] || continue
		n=$(grep -a -c 'vt017\|probe \|Abort' "$f")
		echo "$f: $n lines"
		grep -a 'vt017\|probe \|Abort' "$f" | tail -n 10 | cut -c1-200
	done
	echo "--- dmesg and /var/log/messages"
	dmesg | grep -a 'vt017\|pledge' | tail -n 5
	grep -a 'vt017\|pledge' /var/log/messages 2>&1 | tail -n 5
	: >"$out/signal-capture-s5"
	i=0; while [ ! -e "$out/ack-capture-s5" ] && [ $i -lt 120 ]; do sleep 1; i=$((i+1)); done
	exit 0
fi
if [ "$MODE" = themediag ]; then
	echo "--- themes with a GTK 4 part"
	for d in /usr/local/share/themes /usr/share/themes "$HOME/.themes" "$HOME/.local/share/themes"; do
		echo "$d: $(ls "$d" 2>&1 | tr '\n' ' ')"
		for t in "$d"/*; do [ -d "$t/gtk-4.0" ] && echo "  $t has gtk-4.0"; done
	done
	echo "--- icon themes"
	for d in /usr/local/share/icons /usr/share/icons /usr/X11R6/share/icons; do echo "$d: $(ls "$d" 2>&1 | tr '\n' ' ')"; done
	echo "--- font directories"
	ls -d /usr/local/share/fonts/* /usr/X11R6/lib/X11/fonts/* 2>&1 | head -n 20
	echo "--- xfconf: xsettings"
	xfconf-query -c xsettings -l -v 2>&1 | head -n 40
	echo "--- gtk settings files"
	ls -l "$HOME/.config/gtk-4.0" "$HOME/.config/gtk-3.0" /usr/local/share/gtk-4.0 /etc/gtk-4.0 2>&1 | head -n 20
	echo "--- the processes of the settings daemon"
	ps -axo pid,command | grep -E "xfsettingsd|xfconfd" | grep -v grep | cut -c1-120
	echo "--- accessibility settings of xfce (xfconf)"
	xfconf-query -c xfce4-session -l 2>&1 | head
	xfconf-query -c xsettings -p /Net/EnableAnimations 2>&1
	xfconf-query -c xsettings -p /Gtk/FontName 2>&1
	xfconf-query -c xsettings -p /Xft/DPI 2>&1
	exit 0
fi
if [ "$MODE" = imdiag ]; then
	# Exploration of the input methods in the session: what IBus and fcitx5 need to run
	echo "--- packages of the input methods"
	pkg_info | grep -i "ibus\|fcitx\|anthy" | cut -c1-80
	echo "--- GTK input method modules"
	ls -l /usr/local/lib/gtk-4.0/4.0.0/immodules 2>&1 | cut -c1-120
	echo "--- the environment of the session that names input methods"
	env | grep -i "IM_MODULE\|XMODIFIERS\|ibus\|fcitx" 
	echo "--- gsettings: schemas of ibus and fcitx"
	gsettings list-schemas 2>&1 | grep -i 'ibus\|anthy\|fcitx' | head -n 20
	echo "--- gsettings: the keys of the engine anthy"
	gsettings list-recursively org.freedesktop.ibus.engine.anthy.common 2>&1 | cut -c1-160 | head -n 20
	gsettings list-recursively org.freedesktop.ibus.engine.anthy.shortcut 2>&1 | cut -c1-200 | head -n 40
	gsettings list-recursively org.freedesktop.ibus.general 2>&1 | cut -c1-160 | head -n 20
	echo "--- ibus-daemon (as tester, -d -x -r), 15 s"
	ibus-daemon -d -x -r >/tmp/ibus-out.txt 2>&1
	sleep 15
	cat /tmp/ibus-out.txt | head -n 10 | cut -c1-200
	echo "--- ibus list-engine"
	ibus list-engine 2>&1 | head -n 30 | cut -c1-160
	echo "--- ibus engine anthy"
	ibus engine anthy 2>&1 | head
	sleep 3
	echo "--- ibus engine (the current one)"
	ibus engine 2>&1 | head -n 3
	echo "--- processes"
	ps -axo pid,command | grep -i "ibus\|anthy" | grep -v grep | cut -c1-160
	echo "--- the files of ibus in the home and in the runtime directory"
	ls -laR "$HOME/.config/ibus" 2>&1 | head -n 20
	ls -la "$XDG_RUNTIME_DIR" 2>&1 | head -n 20
	pkill -x ibus-daemon; sleep 2
	echo "--- fcitx5 (fcitx5 -d), 15 s"
	which fcitx5 fcitx5-remote fcitx5-configtool 2>&1
	fcitx5 -d >/tmp/fcitx-out.txt 2>&1
	sleep 15
	head -n 12 /tmp/fcitx-out.txt | cut -c1-200
	ps -axo pid,command | grep -i "fcitx" | grep -v grep | cut -c1-160
	echo "--- fcitx5-remote"
	fcitx5-remote 2>&1 | head -n 3
	echo "--- the files of fcitx5 in the home and in the runtime directory"
	ls -laR "$HOME/.config/fcitx5" 2>&1 | head -n 20
	ls -la "$XDG_RUNTIME_DIR" 2>&1 | head -n 20
	ls -la /tmp | grep -i "fcitx\|ibus" | head
	pkill -x fcitx5; sleep 2
	exit 0
fi
if [ "$MODE" = orcadiag ]; then
	# Why does the log of Orca stay empty? Orca runs for 40 s under ktrace.
	echo "--- the session: DISPLAY=$DISPLAY DBUS_SESSION_BUS_ADDRESS=$DBUS_SESSION_BUS_ADDRESS XDG_RUNTIME_DIR=$XDG_RUNTIME_DIR"
	echo "--- processes of the session that name speech, at-spi, orca"
	ps -axo pid,user,command | grep -i "speech\|spd\|at-spi\|orca\|dbus" | grep -v grep | cut -c1-160
	rm -f /tmp/orca-d.txt /tmp/orca-k
	echo "--- orca --debug --debug-file /tmp/orca-d.txt, 40 s, under ktrace"
	( ktrace -di -f /tmp/orca-k orca --debug --debug-file /tmp/orca-d.txt >/tmp/orca-out.txt 2>&1 & )
	n=0
	while [ "$n" -lt 8 ]; do
		sleep 5
		n=$((n + 1))
		echo "after $((n * 5)) s: size of the debug file $(ls -l /tmp/orca-d.txt 2>&1 | awk '{print $5}'), lines with SPEECH: $(grep -c 'SPEECH' /tmp/orca-d.txt 2>/dev/null)"
	done
	pkill -x orca; pkill -f "python3.*orca"
	sleep 3
	echo "--- the debug file"
	ls -l /tmp/orca-d.txt 2>&1
	head -n 5 /tmp/orca-d.txt 2>&1 | cut -c1-200
	echo "--- lines of the debug file that name speech (first 25)"
	grep -i "speech" /tmp/orca-d.txt | head -n 25 | cut -c1-200
	echo "--- the output of orca"
	head -n 20 /tmp/orca-out.txt | cut -c1-200
	echo "--- ktrace of orca: the last calls (namei and errors)"
	kdump -f /tmp/orca-k 2>/dev/null | grep -E 'NAMI|errno' | tail -n 25 | cut -c1-170
	echo "--- orca in the debug directory of the home"
	ls -l "$HOME"/debug-* 2>&1 | head -n 3
	ls -la "$HOME/.local/share/orca" 2>&1 | head
	exit 0
fi
if [ "$MODE" = meansdiag ]; then
	# Row A-5: what the documentation in the guest names for a status message, and
	# the settings of Orca that concern such messages (from the files of the package).
	gir=$(find /usr/local/share -name 'Gtk-4.0.gir' 2>/dev/null | head -n 1)
	echo "--- documentation of GTK in the guest: ${gir:-no introspection file}; html: $(find /usr/local/share/doc /usr/local/share/gtk-doc -maxdepth 2 -name '*gtk4*' 2>/dev/null | tr '\n' ' ')"
	if [ -n "$gir" ]; then
		grep -n -i -E 'announc|live region|status message|role_(alert|log|status|timer|marquee|notification)' "$gir" | cut -c1-200 | head -n 70
	fi
	od=$(find /usr/local/lib/python3* -type d -name orca 2>/dev/null | head -n 1)
	echo "--- Orca in $od"
	echo "--- settings (settings.py)"
	grep -n -i -E 'live|announc|alert|status|notif|presentmessages|messagesaredetailed|verbosity' "$od/settings.py" | head -n 60
	echo "--- the places of the sources that handle announcements and live regions"
	grep -rn -i -E 'def .*(announcement|live_region|liveregion|alert|notification)|object:announcement|is_status_bar' "$od" | grep '\.py:' | cut -c1-200 | head -n 80
	echo "--- gsettings schemas of Orca"
	gsettings list-schemas 2>/dev/null | grep -i orca | head
	for s in $(gsettings list-schemas 2>/dev/null | grep -i orca); do gsettings list-recursively "$s" 2>/dev/null | grep -i -E 'live|announc|alert|status|notif|messages'; done | cut -c1-200 | head -n 40
	echo "--- the documentation of the call and of the roles in the introspection file"
	for r in 2235,2262 2991,3030 4375,4384 4647,4672 4945,4956 5028,5036; do echo "[lines $r]"; sed -n "${r}p" "$gir" | grep -v -E '<(type|source-position|doc-version)|c:(identifier|type)=|glib:' | cut -c1-200; done
	echo "--- Orca: the announcement handlers"
	sed -n '215,232p' "$od/script.py"
	sed -n '987,1010p' "$od/scripts/default.py"
	echo "--- Orca: settings of the live region presenter and of its test of an event"
	grep -n -E 'present_live_regions|PresentLiveRegions|presentLiveRegions|def is_presentable_live_region_event|_politeness|def get_present|default=' "$od/live_region_presenter.py" | cut -c1-180 | head -n 30
	sed -n '326,436p' "$od/live_region_presenter.py"
	echo "--- Orca: what a live region and an alert are, and the settings with their defaults"
	for f in is_live_region is_aria_alert is_alert; do grep -n -A14 "def $f(" "$od/ax_utilities_role.py" | head -n 18; done
	sed -n '185,200p;540,577p' "$od/live_region_presenter.py"
	grep -rn -E 'ROLE_ALERT|ROLE_NOTIFICATION|is_alert\(|is_notification\(' "$od/scripts/default.py" "$od/event_manager.py" "$od/script_manager.py" "$od/focus_manager.py" "$od/ax_utilities_event.py" | head
	grep -rn -E 'def .*showing_changed|def _on_window_created|def _on_children_added' "$od/scripts/default.py" | head
	echo "--- Orca: what is done with a text change in a status bar, and the role alert"
	sed -n '1075,1100p' "$od/ax_utilities_event.py"
	grep -rn -E 'is_alert\(|is_status_bar\(' "$od/scripts/default.py" "$od/script_utilities.py" "$od/focus_manager.py" 2>/dev/null | head
	echo "--- Orca: the help page on live regions and notifications (text)"
	for f in howto_live_regions howto_notifications; do sed -n 's/<[^>]*>//g;/^[[:space:]]*$/d;p' /usr/local/share/help/C/orca/$f.page | head -n 30; done
	echo "--- settings files of Orca in the home directory"
	ls "$HOME/.local/share/orca" 2>&1 | head
	echo "--- the help of Orca that names them"
	grep -rl -i -E 'live region|announcement' /usr/local/share/help/C/orca 2>/dev/null | head
	exit 0
fi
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
if [ "$MODE" = probeerror ]; then
	# Row S-5, one more variant: the sets of the package with the promise "error"
	# added, the probe network (the trial build).
	data=/tmp/vt017-probe-data
	rm -rf "$data"; mkdir -p "$data" "$out"
	k=$data/probe.ktrace
	command="env XDG_DATA_HOME=$data GSK_RENDERER=cairo VT017_FIXED=1 VT017_PROMISES='error stdio rpath wpath cpath unix prot_exec flock proc' $trialbin network"
	echo "command: $command"
	rm -f "$HOME"/vt017-proto.core
	(cd "$HOME" && ktrace -di -f "$k" sh -c "$command") >"$out/stdout" 2>&1
	echo "exit status of the program: $?"
	echo "--- what the program printed"
	grep -a -v 'vt017-proto: sets:' "$out/stdout" | cut -c1-200 | head -n 8
	grep -a 'vt017-proto: sets:' "$out/stdout" | cut -c1-200
	echo "--- ktrace: refusals, signals, and the socket calls"
	kdump -f "$k" | grep -E 'PLDG|PSIG|CALL +socket\(|RET +socket |CALL +connect' | tail -n 8 | cut -c1-160
	echo "--- core file: $(ls -l "$HOME"/vt017-proto.core 2>&1)"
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
sets) VT017_SCENE="${SETS_SCENE:-}" VT017_VARIANTS="${SETS_VARIANTS:-}" "$py" "$in/t-sets.py" "$out" "$prog" "$SETS_RENDERER" "$SETS_PLACE" "${SETS_ONLY:-both}" "${SETS_PROMISES:-stdio}" "${SETS_PATHS:-}" & ;;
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
