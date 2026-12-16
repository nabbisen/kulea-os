#!/bin/sh
# VT-013, review of Part 3, section 3.3, item 1: with the option ps2-kbd of
# 30-guest.sh, does a key that the rig sends reach the guest? Root job
# (agent). The sign-in screen is up and nobody signs in. The job prints the
# keyboards that the kernel names, then asks the host to type a word; the
# host captures the sign-in screen, which shows the word in the field of the
# account.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run keys begin"
echo "--- keyboards and pointers that the kernel names"
dmesg | grep -E '^(pckbc|pckbd|pms|wskbd|wsmouse|ukbd|ums|uhidev|umt|uhid)[0-9]+ '
ask login-shown 600
ask keys-ps2 120
echo "--- the keyboards as wsconsctl sees them (the multiplexer)"
wsconsctl keyboard 2>&1 | head -5
echo "=== run keys end"
finish 0
