#!/bin/sh
# VT-012, row K-1: in the session. usage: sh test.sh OUTDIR
# The file t-case holds "sleep-k1", "hib-k1", or "silent-k1".
out=$1
R=$out/k1.txt
case_=$(cat "$HOME/.rig/in/t-case")
say() { echo "$@" >>"$R"; }
hostcall() {
	touch "$out/signal-$1"
	n=0
	while [ ! -f "$out/ack-$1" ] && [ "$n" -lt 100 ]; do sleep 1; n=$((n + 1)); done
}
snap() {
	say "--- state $1 (time $(date -u +%s))"
	say "screensaver: $(xfce4-screensaver-command --query 2>&1 | head -n 2 | tr '\n' ' ')"
	say "lock state file: mtime $(stat -f '%m' "$XDG_RUNTIME_DIR/kulea-lock-state" 2>&1) content $(cat "$XDG_RUNTIME_DIR/kulea-lock-state" 2>&1)"
}
case $case_ in hib-*) command=hibernate ;; *) command=suspend ;; esac
resumes=$(grep -c "apmd: system resumed" /var/log/messages)
sleep 30
snap "before the request"
hostcall "$case_"
say "--- the client sends OP-05 $command (time $(date -u +%s))"
echo "$command" | /usr/local/bin/vt012-client >>"$R" 2>&1
say "the client ended (time $(date -u +%s))"
# stated end: 900 s from the request; 120 s for a guest that cannot suspend
case $case_ in silent-*) end=120 ;; *) end=900 ;; esac
n=0
while [ "$(grep -c 'apmd: system resumed' /var/log/messages)" -le "$resumes" ] && [ "$n" -lt "$end" ]; do
	sleep 1
	n=$((n + 1))
done
say "resume logged by apmd(8): $([ "$n" -lt "$end" ] && echo yes || echo no)"
sleep 20
snap "20 s after the resume"
