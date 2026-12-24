#!/bin/sh
# VT-007, rows M-1 to M-3: the complete check of KOS-ARC-06, section 4.2,
# with the commands that the rows before selected, twelve times, with
# the measurement of VT-027 before and after. Of each command the first five
# runs are used whose duration no pause of the heat guard interrupted
# (50-evidence.py). Then the commands as an
# administrator types them, timed with time(1) at the console, and as a user
# who is not root. STATE (file "param"): updates (vt007-dm) or none (vt007-dn).
# Steps 4 and 5 of section 4.2 have no subject: the rig holds no kulea
# package and no release descriptor. Step 2, dbupdate(8), is left out: the
# tool takes no source of the rig (H-005-01, section 12, item 2).
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/param"
begin_run
wait_relink
echo "=== rows M, STATE=$STATE"
FWURL=http://10.0.2.100/firmware/8.0
echo "installed packages: $(pkg_info -q | wc -l | tr -d ' ')" | tee "$O/m-state.txt"
ls -l /usr/sbin/dbupdate 2>&1 | tee -a "$O/m-state.txt"
df -k >"$O/m-df-before.txt"
measure m-a
for i in 1 2 3 4 5 6 7 8 9 10 11 12; do
	net_inv "m$i-syspatch" 'syspatch -c'
	net_inv "m$i-pkg-add" 'pkg_add -u -s -I -x'
	net_inv "m$i-fw-update" "fw_update -n -p $FWURL"
done
measure m-b
df -k >"$O/m-df-after.txt"

# A pause of the heat guard during a keystroke of the rig makes the keyboard
# of the guest repeat the key: the repeat is delayed to an hour.
wsconsctl keyboard.repeat.del1=3600000 | tee -a "$O/m-state.txt"

# M-3: as typed in a terminal. The source of the firmware of the rig takes -p.
console_inv m-syspatch 'time syspatch -c'
console_inv m-pkg-add 'time pkg_add -u -s'
console_inv m-fw-update "time fw_update -n -p $FWURL"
inv m-user-syspatch 'su -fl -s /bin/sh tester -c "syspatch -c"'
inv m-user-pkg-add 'su -fl -s /bin/sh tester -c "pkg_add -u -s -I -x"'
inv m-user-fw-update "su -fl -s /bin/sh tester -c \"fw_update -n -p $FWURL\""
end_run 0
