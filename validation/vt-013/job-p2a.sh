#!/bin/sh
# VT-013, answer to Q1 (review, section 1.2): row P-2 once again, with the target
# disk on the AHCI controller (option ahci of 30-guest.sh) and the memory of
# the guest set below the swap area. The same job as job-p2.sh, except for the
# steps after the resume: they do not wait for an answer of the host (the
# network device of the guest has no resume function; the capture is taken at
# the signal, and the job waits a stated 15 s instead). Row P-2 of WP-1: ZZZ(8) (hibernation) with a session of the test
# account, and no hook script. Root job (agent). The guest powers off; the
# host resets the machine; the guest resumes and the job goes on.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run p2a begin"
echo "--- hook scripts present before the run (there must be none): $(ls /etc/apm 2>&1 | tr '\n' ' ')"
fresh_home tester
ask login-shown 600
w=0
until pgrep -u tester -x xfce4-panel >/dev/null || [ "$w" -ge 300 ]; do sleep 1; w=$((w + 1)); done
echo "panel of the session after $w s"
sleep 30
echo "--- the preparation for hibernation: swap, memory, the disk"
date
sysctl kern.boottime hw.physmem hw.usermem hw.ncpu
swapctl -l
swapctl -s
df -h /
disklabel sd0 2>&1 | grep -E "^ +[a-p]:|^#|total sectors|bytes/sector" | head -20
sysctl kern | grep -i hibern
grep -i -E "swap|hibern" /etc/fstab
echo "--- dmesg: the disk, the memory"
dmesg | grep -E "^(ahci|sd[0-9]|real mem|avail mem)" | head
echo "--- the state before"
rcctl ls started
ps -axww -o user,comm | sort >"$OUT/ps-before.txt"
wc -l <"$OUT/ps-before.txt"
ask capture-p2a-before 60
echo "--- ZZZ"
echo "before ZZZ: $(date +%s)"
logger -t vt013 "before ZZZ"
ask hib-p2a 120
ZZZ >/tmp/ZZZ.out 2>&1
echo "--- the job goes on after the resume (this line is written by the resumed guest)"
echo "after the resume: $(date +%s)"
cat /tmp/ZZZ.out
logger -t vt013 "after ZZZ"
sleep 5
ps -axww -o user,comm | sort >"$OUT/ps-after.txt"
wc -l <"$OUT/ps-after.txt"
if diff "$OUT/ps-before.txt" "$OUT/ps-after.txt" >/tmp/ps.diff; then echo "the processes after are the ones before (user and name): yes"; else echo "the processes differ:"; cat /tmp/ps.diff; fi
say capture-p2a-after
sleep 15
echo "--- log lines of the hibernation and the resume"
grep -E "apmd|vt013|hibern|resume" /var/log/messages /var/log/daemon 2>/dev/null | tail -30
dmesg | grep -i -E "acpi|apm|suspend|resume|hibernate|sleep" | tail -30
echo "=== run p2a end"
finish 0
