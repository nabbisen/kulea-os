#!/bin/sh
# VT-014, row C-4: test in the session. usage: sh test.sh OUTDIR
# The class kulea takes the authentication styles and the password hashing
# from the class default. This test locks the session, which the host
# unlocks by typing the password (the screen locker asks the authentication
# styles of the class of the user), and then sets a password with passwd(1)
# in a terminal of the session, first under the class kulea and then under
# default; the job (root) reads scheme and cost of the hash after each (the
# part of the hash that is not scheme and cost is never printed).
out=$1
R=$out/auth.txt
say() { echo "$@" >>"$R"; }
hostcall() {
	touch "$out/signal-$1"
	n=0
	while [ ! -f "$out/ack-$1" ] && [ "$n" -lt 100 ]; do sleep 1; n=$((n + 1)); done
}
n=0
until pgrep -x xfce4-panel >/dev/null && pgrep -x xidle >/dev/null || [ "$n" -ge 120 ]; do sleep 1; n=$((n + 1)); done
sleep 20
say "$(date '+%T') the session is up; class $(userinfo "$(id -un)" | awk '$1 == "class" { print $2 }')"
hostcall hash-before
say "--- lock"
xfce4-screensaver-command --lock >>"$R" 2>&1
sleep 5
say "$(date '+%T') after the lock request: $(xfce4-screensaver-command --query 2>&1 | head -2 | tr '\n' ' ')"
hostcall unlock-password
sleep 5
say "$(date '+%T') after the password: $(xfce4-screensaver-command --query 2>&1 | head -2 | tr '\n' ' ')"
for step in 1 2; do
	rm -f "$out/passwd-$step.done"
	xterm -geometry 60x8+100+120 -e sh -c "passwd; echo \"exit status of passwd: \$?\" >'$out/passwd-$step.done'; sleep 10" >/dev/null 2>&1 &
	sleep 4
	hostcall "passwd-$step"
	n=0
	while [ ! -f "$out/passwd-$step.done" ] && [ "$n" -lt 60 ]; do sleep 1; n=$((n + 1)); done
	say "step $step: $(cat "$out/passwd-$step.done" 2>&1) (waited $n s)"
	hostcall "hash-after-$step"
done
echo ended >"$out/auth-ended"
