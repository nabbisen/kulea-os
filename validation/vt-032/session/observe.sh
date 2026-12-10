#!/bin/sh
# VT-032, step 2, WP-3, item 4, and WP-6, item 4: observations in the
# session. Runs as tester inside the session, started by the launcher
# (launcher.sh) as test.sh. Writes its results to the directory $1.
#
# 1. The groups of the session user, the device nodes that GiveConsole
#    names, the size of the display, the X server driver, glxinfo -B.
# 2. Signal "capture": the host captures the desktop.
# 3. Signal "pointer-ready": a recorder of pointer events runs; the host
#    sends pointer events (input-send-event) within RECORD seconds.

out=$1
RECORD=30
cd "$out" || exit 1

{
	echo "--- id"
	id
	echo "--- device nodes that /etc/X11/xenodm/GiveConsole names"
	for node in $(sed -n 's|.*\(/dev/[A-Za-z0-9/]*\).*|\1|p' /etc/X11/xenodm/GiveConsole | sort -u); do
		ls -l "$node" 2>&1
	done
	echo "--- DISPLAY"
	echo "$DISPLAY"
	echo "--- xdpyinfo: screen"
	xdpyinfo | grep -E 'dimensions|resolution|depth of root'
	echo "--- X server log: driver, modes, outputs"
	grep -E 'LoadModule|Loading /usr/X11R6/lib/modules/drivers|\(II\) [A-Za-z]+\([0-9]\):|Virtual size|Output|modeset|wsfb|efifb|Using' /var/log/Xorg.0.log 2>&1 | head -80
	echo "--- glxinfo -B"
	if command -v glxinfo >/dev/null; then glxinfo -B 2>&1; else echo "no glxinfo"; fi
	echo "--- accessibility bus"
	dbus-send --session --print-reply --dest=org.a11y.Bus /org/a11y/bus \
	    org.freedesktop.DBus.Properties.Get string:org.a11y.Status string:IsEnabled 2>&1
	echo "--- processor of the guest, as the kernel reports it (WP-10, item 1)"
	grep -E '^cpu0: ' /var/run/dmesg.boot
	echo "--- illegal instructions in the logs that the session user can read"
	grep -il -E 'illegal instruction|SIGILL' "$HOME/.xsession-errors" /var/log/Xorg.0.log \
	    /var/log/messages 2>&1 || echo "none found"
	echo "--- processes of the session user"
	ps -U tester -o pid,command 2>&1 | cut -c1-160
} >observations.txt 2>&1

touch signal-capture
sleep 10

if command -v xinput >/dev/null; then
	xinput list >pointer-devices.txt 2>&1
	xinput test-xi2 --root >pointer.txt 2>&1 &
	recorder=$!
	echo "recorder: xinput test-xi2 --root" >pointer-recorder.txt
else
	xev -root -event mouse -event button >pointer.txt 2>&1 &
	recorder=$!
	echo "recorder: xev -root" >pointer-recorder.txt
fi
sleep 2
touch signal-pointer-ready
sleep "$RECORD"
kill "$recorder"
exit 0
