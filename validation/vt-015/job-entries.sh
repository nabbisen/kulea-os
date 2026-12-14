#!/bin/sh
# VT-015: run "entries": row V-7, the entries of variant A for Suspend and
# Hibernate (test t-entries.sh in the session). The effect of a click is read
# from the system log by the root job after the test: the session action
# command of the prototype logs "requested: ACTION" with logger(1), and
# syslog.conf of the release writes user.notice to /var/log/messages.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== run entries begin"
apply_overlay
fresh_home tester
echo "--- the line of syslog.conf that takes user.notice"
grep -E "user.none|user.info" /etc/syslog.conf
echo "--- the last line of the log before the test"
tail -1 /var/log/messages
ask login-shown 600
in_session t-entries.sh 600
echo "--- the lines of kulea-session-action in /var/log/messages after the test"
grep kulea-session-action /var/log/messages
echo "--- the last lines of the log"
tail -4 /var/log/messages
echo "=== run entries end"
finish 0
