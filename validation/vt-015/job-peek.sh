#!/bin/sh
# VT-015: exploratory run "peek" (not evidence): what the guest holds for the
# defaults that the addition of the review of 2026-12-14 tries (part C): the
# preferred-application file, the helpers, the tools that read the
# associations. Root job (agent), no session. The output decides which
# values the added files of the prototype hold.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run peek begin"
echo "--- /etc/xdg/xfce4/helpers.rc"
cat /etc/xdg/xfce4/helpers.rc
echo "--- helpers of the packages"
ls /usr/local/share/xfce4/helpers/ 2>&1
echo "--- tools"
for t in exo-open gio xfce4-terminal xterm mousepad firefox-esr xdg-open update-desktop-database; do
	printf '%s: ' "$t"; command -v "$t" || echo "none"
done
echo "--- desktop entries that name a mime type for text/html and text/plain"
grep -l -E "text/html|text/plain" /usr/local/share/applications/*.desktop 2>/dev/null | head -20
echo "--- mimeapps.list files that exist"
find /etc /usr/local/share /usr/local/etc /usr/share -name 'mimeapps.list' -o -name 'defaults.list' 2>/dev/null | head
echo "--- gio mime text/html, text/plain (no session)"
gio mime text/html 2>&1 | head -6
gio mime text/plain 2>&1 | head -6
echo "--- the line of xfce4-keyboard-shortcuts for the key chosen: Primary Alt k"
grep -n -i "Alt&gt;k\|Alt&gt;K" /etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-keyboard-shortcuts.xml
echo "=== run peek end"
finish 0
