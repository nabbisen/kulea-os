#!/bin/sh
# VT-015: run "measure": rows R-1 (memory in use after sign-in) and R-2
# (processor time of the idle session). Root job (agent); the figures are read
# with the base tools of the guest and belong to this guest of the rig: they
# are no typical value and no budget. The run is repeated five times from the
# recorded state; the record gives each reading and the range.
#
# The moment of the reading: the session is ready when the launcher of the
# session (an autostart entry of the home directory) has written
# ~tester/.rig/ready, which is after the session manager has started its
# start entries. R-1 is read 60 s after that file appeared. R-2 is the
# vmstat(8) interval of 60 s, ten of them (600 s) after the reading of R-1;
# nothing is typed and nothing is started in that time. The ends of the waits:
# the file ready within 300 s, the ten intervals within 660 s.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run measure begin"
apply_overlay
fresh_home tester
ask login-shown 600
rig=/home/tester/.rig
n=0
while [ ! -f "$rig/ready" ] && [ "$n" -lt 300 ]; do sleep 1; n=$((n + 1)); done
if [ ! -f "$rig/ready" ]; then echo "the session was not ready within 300 s"; finish 1; fi
echo "ready file found $n s after the end of the sign-in screen wait (uptime $(sysctl -n kern.boottime | head -1) boot time; now $(date +%s))"
echo "R-ready: $(date +%s)"
sleep 60
echo "R-1 reading at $(date +%s), 60 s after the ready file"
echo "--- top"
top -b -d1 2>/dev/null | head -8
echo "--- vmstat"
vmstat 2>&1 | tail -2
echo "--- memory by sysctl (pages and page size)"
sysctl -n hw.physmem hw.pagesize 2>&1 | tr '\n' ' '; echo
sysctl vm.uvmexp 2>&1 | tr ' ' '\n' | grep -E "^(npages|free|active|inactive|wired|swpginuse)=" | tr '\n' ' '; echo
echo "--- processes of the session and their resident size (kB, sum counts shared pages more than once)"
ps -U tester -o rss= | awk '{s+=$1} END {print "tester processes:", NR, "resident sum kB:", s}'
ps -axo rss= | awk '{s+=$1} END {print "all processes:", NR, "resident sum kB:", s}'
cpu_seconds() {
	# cumulative processor time (the TIME column of ps, M:SS.hh) of the
	# processes of the user $1, in seconds, and of all processes
	ps -axo user,time | awk -v u="$1" '$1 == u || u == "all" {
		n = split($2, t, ":"); s = 0
		for (i = 1; i <= n; i++) s = s * 60 + t[i]
		sum += s } END { printf "%.2f", sum }'
}
echo "R-2 begin at $(date +%s)"
echo "cpu seconds before: tester $(cpu_seconds tester), all processes $(cpu_seconds all)"
vmstat 60 11 2>&1 | head -14
echo "cpu seconds after: tester $(cpu_seconds tester), all processes $(cpu_seconds all)"
echo "R-2 end at $(date +%s)"
echo "--- the processes with the most processor time since their start, at the end"
ps -axo time,pcpu,args | sort -r | head -12 | cut -c1-110
echo "--- the screen lock at the end"
su tester -c "export DISPLAY=:0; xfce4-screensaver-command --query" 2>&1 | head -2
echo "=== run measure end"
finish 0
