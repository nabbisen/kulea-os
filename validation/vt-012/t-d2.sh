#!/bin/sh
# VT-012, row D-2: programs inside the graphical session send a request. Runs
# through in_session of job-lib.sh as a start entry of the session (the
# launcher of VT-032). usage: sh test.sh OUTDIR
# The request is OP-20 without authentication: the helper answers
# "authentication-required", performs nothing, and logs the user ID of the peer
# when the connection ends.
out=$1
dir=$HOME/.rig
# one TITLE: the process and its ancestors, and one request
cat >"$dir/d2-one.sh" <<'EOT'
echo "=== $1"
echo "date: $(date -u +%H:%M:%S)"
id
p=$$
while [ "$p" -gt 1 ]; do
	ps -ww -o pid,ppid,user,tt,args -p "$p" | tail -n 1 | cut -c1-130
	p=$(ps -o ppid= -p "$p" | tr -d ' ')
done
echo remote-login-off | /usr/local/bin/vt012-client
EOT
rm -f "$dir"/d2-key.txt "$dir"/d2-terminal.txt
cat >"$dir/d2-key.sh" <<'EOT'
d=$HOME/.rig
sh $d/d2-one.sh "a program that the desktop started for a keyboard shortcut" >$d/d2-key.txt 2>&1
xterm -e sh -c 'sh $HOME/.rig/d2-one.sh "a terminal of the session (a shell in xterm)" >$HOME/.rig/d2-terminal.txt 2>&1'
EOT

sh "$dir/d2-one.sh" "a start entry of the session" >"$out/d2-session.txt" 2>&1

# The desktop reads its shortcuts from "custom" once it has copied the defaults
# there, and from "default" before that; the shortcut is set in both.
for kind in default custom; do
	xfconf-query -c xfce4-keyboard-shortcuts -p "/commands/$kind/<Primary><Alt>j" \
	    -n -t string -s "sh $dir/d2-key.sh"
done
sleep 5
touch "$out/signal-d2-shortcut"
n=0
while [ ! -s "$dir/d2-terminal.txt" ] && [ "$n" -lt 90 ]; do sleep 1; n=$((n + 1)); done
sleep 3
cat "$dir/d2-key.txt" "$dir/d2-terminal.txt" >>"$out/d2-session.txt" 2>&1
echo "the files of the shortcut after $n s" >>"$out/d2-session.txt"
