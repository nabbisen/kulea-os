#!/bin/sh
# VT-012, row H-2: what the package installs, and what is left after
# pkg_delete. Root job (agent) on the session guest before the stage install.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run h2 begin"
list() {
	find / \( -name '*vt012*' -o -name '*kulea_helperd*' -o -path '/var/run/kulea*' \) 2>/dev/null
}
echo "--- before"
getent passwd _kuleahelper; echo "account: $?"
grep _kuleahelper /etc/group; echo "group: $?"
list
echo "--- pkg_add (the local file is not signed)"
pkg_add -D unsigned "$DIR/vt012-helperd-0.1.0.tgz"; echo "status $?"
echo "--- installed"
pkg_info -L vt012-helperd
getent passwd _kuleahelper
grep _kuleahelper /etc/group
ls -l /etc/rc.d/kulea_helperd
cat /etc/rc.d/kulea_helperd
echo "--- the service starts and runs"
rcctl enable kulea_helperd && rcctl start kulea_helperd; echo "status $?"
ps -axww -o pid,user,pledge,args | grep '[v]t012-helperd'
rcctl check kulea_helperd; echo "status of rcctl check: $?"
ls -ld /var/run/kulea /var/run/kulea/*
echo "--- stop, disable, pkg_delete"
rcctl stop kulea_helperd; rcctl disable kulea_helperd
pkg_delete vt012-helperd; echo "status $?"
echo "--- left after pkg_delete"
getent passwd _kuleahelper; echo "account: $?"
grep _kuleahelper /etc/group; echo "group: $?"
ls -ld /var/run/kulea /var/run/kulea/* 2>&1
ls -ld /etc/rc.d/kulea_helperd /var/empty 2>&1
grep -E "kulea" /etc/rc.conf.local; echo "rc.conf.local lines: $?"
list
finish 0
