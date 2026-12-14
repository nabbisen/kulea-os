#!/bin/sh
# VT-015, addition of the review of 2026-12-14, part C (row D-1): four trials,
# each a file in the directory of the profile. Test in the session (as the
# session user). Runs through in_session of job-lib.sh. usage: sh test.sh OUTDIR
#
#   trial 1  a file type association (mimeapps.list), read with gio mime
#   trial 2  a preferred application (helpers.rc): the terminal, started by
#            exo-open --launch TerminalEmulator
#   trial 3  one keyboard shortcut in the channel xfce4-keyboard-shortcuts: a
#            key press of the host runs a command that writes a mark (the root
#            job reads the system log)
#   trial 4  merge or replace: with a file of the profile for a channel, is a
#            property that only the file of the same channel under /etc/xdg
#            holds still in effect?
#
# Each trial has a control: the same reading with XDG_CONFIG_DIRS=/etc/xdg, the
# value that the packages alone give. Every wait has its end in its call.
out=$1
R=$out/more.txt
say() { echo "$@" >>"$R"; }
hostcall() {
	touch "$out/signal-$1"
	n=0
	while [ ! -f "$out/ack-$1" ] && [ "$n" -lt 100 ]; do sleep 1; n=$((n + 1)); done
}

n=0
until pgrep -x xfsettingsd >/dev/null && pgrep -x xfce4-panel >/dev/null || [ "$n" -ge 120 ]; do sleep 1; n=$((n + 1)); done
say "components found after $n s"
sleep 10
say "XDG_CONFIG_DIRS=$XDG_CONFIG_DIRS"

say "=== trial 1: file type association (mimeapps.list)"
say "with the profile:"
gio mime text/html 2>&1 | head -3 >>"$R"
say "control (XDG_CONFIG_DIRS=/etc/xdg):"
XDG_CONFIG_DIRS=/etc/xdg gio mime text/html 2>&1 | head -3 >>"$R"
say "another type that the file does not name (text/plain), with the profile:"
gio mime text/plain 2>&1 | head -1 >>"$R"

say "=== trial 2: preferred application (helpers.rc)"
say "control first (XDG_CONFIG_DIRS=/etc/xdg): exo-open --launch TerminalEmulator"
before=$(ps -U "$(id -un)" -o pid= -o comm= | grep -E "xterm|xfce4-terminal" | wc -l)
XDG_CONFIG_DIRS=/etc/xdg exo-open --launch TerminalEmulator >>"$R" 2>&1 &
sleep 8
say "processes after the control: $(ps -U "$(id -un)" -o pid= -o comm= | grep -E "xterm|xfce4-terminal" | tr '\n' ' ') (before: $before)"
pkill -U "$(id -u)" -x xfce4-terminal 2>/dev/null
pkill -U "$(id -u)" -x xterm 2>/dev/null
sleep 2
say "with the profile: exo-open --launch TerminalEmulator"
exo-open --launch TerminalEmulator >>"$R" 2>&1 &
sleep 8
say "processes after the trial: $(ps -U "$(id -un)" -o pid= -o comm= | grep -E "xterm|xfce4-terminal" | tr '\n' ' ')"
hostcall capture-terminal
pkill -U "$(id -u)" -x xfce4-terminal 2>/dev/null
pkill -U "$(id -u)" -x xterm 2>/dev/null
sleep 2

say "=== trial 3: keyboard shortcut (the channel xfce4-keyboard-shortcuts)"
xfconf-query -c xfce4-keyboard-shortcuts -p "/commands/default/<Primary><Alt>k" 2>&1 >>"$R"
say "the key is pressed by the host (Ctrl+Alt+K) at $(date +%s)"
hostcall press-shortcut
sleep 4
say "the mark is read from the system log by the job of root, after the test"

say "=== trial 4: merge or replace"
say "properties of xsettings that only /etc/xdg holds (the profile's file names Net/ThemeName and Gtk/FontName only):"
for p in /Net/IconThemeName /Net/DoubleClickTime /Net/CursorBlink /Xft/DPI /Gtk/MenuImages /Net/ThemeName /Gtk/FontName; do
	printf 'xsettings %s = ' "$p" >>"$R"
	xfconf-query -c xsettings -p "$p" 2>&1 | tr '\n' ' ' >>"$R"
	echo >>"$R"
done
say "properties of xfce4-keyboard-shortcuts that only /etc/xdg holds (the profile's file names one key):"
for p in "/commands/default/<Alt>F1" "/commands/default/<Primary><Alt>t" "/commands/default/<Primary><Alt>l" "/xfwm4/default/<Alt>Insert" "/commands/default/<Primary><Alt>k"; do
	printf 'xfce4-keyboard-shortcuts %s = ' "$p" >>"$R"
	xfconf-query -c xfce4-keyboard-shortcuts -p "$p" 2>&1 | tr '\n' ' ' >>"$R"
	echo >>"$R"
done
say "what a GTK 3 program sees (gtk-query-settings): the icon theme that only /etc/xdg names, the theme that the profile names:"
for k in gtk-icon-theme-name gtk-theme-name gtk-xft-dpi; do gtk-query-settings "$k" >>"$R" 2>&1; done
say "--- the end of the test"
