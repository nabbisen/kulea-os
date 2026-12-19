#!/bin/sh
# VT-014, WP-2: the programs of the reference workload, started in the session.
# usage: sh test.sh OUTDIR  (through the launcher of the rig, an entry of the
# session start: every program below is a process of the session and has the
# limits that the session has). The host acts through the signals
# (hostcall): after everything is open it starts the video and the sound, and
# for twenty minutes it performs a step every 30 s. This program writes what
# each program printed (the logs), the windows, and whether each program is
# still there at the end.
#
# The order of the start is fixed: the buttons of the window list of the
# panel stand in the order of the start, and the host clicks them.
out=$1
R=$out/workload.txt
L=$out/logs
mkdir -p "$L"
say() { echo "$(date -u '+%T') $*" >>"$R"; }
hostcall() {
	touch "$out/signal-$1"
	n=0
	while [ ! -f "$out/ack-$1" ] && [ "$n" -lt "${2:-100}" ]; do sleep 1; n=$((n + 1)); done
}
# windows: the windows of the session that the window manager lists (the
# property _NET_CLIENT_LIST of the root window), each with its title
# (_NET_WM_NAME, or WM_NAME) and its class, one line per window.
windows() {
	for w in $(xprop -root _NET_CLIENT_LIST 2>/dev/null | sed 's/.*# //; s/,//g'); do
		title=$(xprop -id "$w" _NET_WM_NAME WM_NAME 2>/dev/null | sed -n 's/^[_A-Z]* *([A-Z0-9_]*) = //p; s/^[_A-Z]*(.*) = //p' | head -1)
		class=$(xprop -id "$w" WM_CLASS 2>/dev/null | sed 's/^.* = //')
		echo "$w $title $class"
	done
}
# wait_window TITLE LIMIT: a window whose title has the words TITLE appears
# in the list of windows, at most LIMIT s (the end of the wait).
wait_window() {
	n=0
	until windows | grep -q -F "$1"; do
		sleep 2
		n=$((n + 2))
		if [ "$n" -ge "$2" ]; then say "NO WINDOW \"$1\" within $2 s"; return 1; fi
	done
	say "window \"$1\" after $n s"
	return 0
}
WL=$HOME/workload
DW=$HOME/Downloads/workload
n=0
until pgrep -x xfce4-panel >/dev/null && pgrep -x xidle >/dev/null || [ "$n" -ge 120 ]; do sleep 1; n=$((n + 1)); done
sleep 20
say "the session is up; limits of this program: data $(ulimit -S -d) kB (upper $(ulimit -H -d)), stack $(ulimit -S -s) (upper $(ulimit -H -s)), processes $(ulimit -S -p) (upper $(ulimit -H -p)), open files $(ulimit -S -n) (upper $(ulimit -H -n))"

sh "$HOME/.rig/limits.sh" >"$out/limits-session.txt" 2>&1

# 1. the browser: one window, eight tabs, files only (no network in this guest)
FF=$HOME/.mozilla/firefox/vt014
firefox-esr -profile "$FF" \
	"file://$DW/text-1.html" "file://$DW/text-2.html" "file://$DW/text-3.html" "file://$DW/text-4.html" \
	"file://$DW/script-1.html" "file://$DW/script-2.html" "file://$DW/video.html" "file://$DW/document.pdf" \
	>"$L/firefox.log" 2>&1 &
echo $! >"$L/firefox.pid"
wait_window "Firefox" 240
sleep 40

# 2. the office suite: a text document and a spreadsheet (one soffice.bin)
soffice --writer "$WL/office/text-document.odt" >"$L/soffice-writer.log" 2>&1 &
echo $! >"$L/soffice-writer.pid"
wait_window "text-document.odt" 300
sleep 20
soffice --calc "$WL/office/spreadsheet.ods" >"$L/soffice-calc.log" 2>&1 &
echo $! >"$L/soffice-calc.pid"
wait_window "spreadsheet.ods" 300
sleep 20

# 3. the file manager on the home directory's folder of 1,000 files, the text
#    editor with the file of 1 MB, one terminal shell, one sound file in a loop
thunar "$WL/folder" >"$L/thunar.log" 2>&1 &
echo $! >"$L/thunar.pid"
wait_window "folder" 120
mousepad "$WL/edit/large.txt" >"$L/mousepad.log" 2>&1 &
echo $! >"$L/mousepad.pid"
wait_window "large.txt" 120
xterm -geometry 70x10+60+60 >"$L/xterm.log" 2>&1 &
echo $! >"$L/xterm.pid"
wait_window "xterm" 60
mpv --no-video --loop=inf --really-quiet --no-terminal "$WL/sound.ogg" >"$L/mpv.log" 2>&1 &
echo $! >"$L/mpv.pid"
sleep 10
say "all programs started; windows:"
windows | cut -c1-150 >>"$R"
hostcall workload-open 300
say "the programs after the opening:"
ps -U "$(id -un)" -o pid,ppid,comm,dsiz,rss | cut -c1-100 >>"$R"

# the activity: the host performs a step every 30 s for twenty minutes
hostcall activity 3000
say "the activity ended; windows:"
windows | cut -c1-150 >>"$R"
# the programs by their process: the file manager and the second call of the
# office suite hand their window to the process that runs already
for p in firefox-esr soffice.bin thunar mousepad xterm mpv; do
	if pgrep -u "$(id -un)" -x "$p" >/dev/null; then say "$p: running ($(pgrep -u "$(id -un)" -x "$p" | wc -l | tr -d ' ') processes)"; else say "$p: NOT running"; fi
done
say "processes of the account after the activity:"
ps -U "$(id -un)" -o pid,ppid,comm,dsiz,rss | cut -c1-100 >>"$R"
echo ended >"$out/workload-ended"
