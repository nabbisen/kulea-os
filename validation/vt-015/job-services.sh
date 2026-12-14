#!/bin/sh
# VT-015, addition of the review of 2026-12-14: the service settings of the
# default service set (KOS-ARC-07, sections 2.2 and 2.3), each written through
# rcctl(8): messagebus on, apmd on. Nothing else is changed. The job of root
# (agent) runs in the stage "services" (10-guest.py), which records the new
# state of the guest "vt015-d" (a copy of the recorded state of vt015-g).
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== guest-services begin"
echo "--- /etc/rc.conf.local before"
cat /etc/rc.conf.local
echo "--- rcctl ls on, before"
rcctl ls on
echo "--- rcctl get messagebus apmd, before"
rcctl get messagebus
rcctl get apmd
echo "--- the rc.d scripts that start them"
ls -l /etc/rc.d/messagebus /etc/rc.d/apmd /usr/local/etc/rc.d 2>&1
rcctl enable messagebus || echo "rcctl enable messagebus: status $?"
rcctl enable apmd || echo "rcctl enable apmd: status $?"
echo "--- /etc/rc.conf.local after"
cat /etc/rc.conf.local
echo "--- rcctl get messagebus apmd, after"
rcctl get messagebus
rcctl get apmd
echo "--- rcctl ls on, after"
rcctl ls on
sync
echo "=== guest-services end 0"
finish 0
