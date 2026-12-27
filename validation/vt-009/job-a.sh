#!/bin/sh
# VT-009, rows A-1 to A-6, on vt009-d from its recorded state: one case in one
# run (file "param": CASE). Every package command and every rcctl(8) command
# of a case runs as a daemon runs it. PKG_PATH is a test repository ("test",
# or "updated" for the update) followed by the package directory of the
# release.
#   install                                 A-1
#   other-id, id-taken, other-group         A-2
#   update-unchanged, update-changed        A-3
#   delete-unchanged, delete-changed,
#   purge-unchanged, purge-changed          A-4
#   needed                                  A-5
#   amount                                  A-6
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/lib9.sh"
. "$DIR/lib9d.sh"
. "$DIR/param"
begin_run
wait_relink
echo "=== case $CASE"

SERVICENAME=kulea_test_daemon
CONF=/etc/kulea/test-daemon.conf
SAMPLE=/usr/local/share/examples/kulea-test-daemon/test-daemon.conf
PROGRAM=/usr/local/libexec/kulea/kulea-test-daemon
first="PKG_PATH=$(repository test):$OFFICIAL"
later="PKG_PATH=$(repository updated):$OFFICIAL"

# state NAME: the account, the group, the service script and its setting, the
# two configuration files, and the process
state() {
	{
		echo "-- account and group"
		grep -E '^(_kuleatest|kuleaother):' /etc/passwd /etc/group
		awk -F: '$1 == "_kuleatest" { print "login class: \"" $5 "\"" }' /etc/master.passwd
		echo "-- service script"
		ls -l /etc/rc.d/$SERVICENAME 2>&1
		sha256 /etc/rc.d/$SERVICENAME 2>/dev/null
		echo "-- enabled services of kulea, and rc.conf.local"
		rcctl ls on | grep kulea || echo "none enabled"
		grep -n kulea /etc/rc.conf.local || echo "no line in rc.conf.local"
		echo "-- files"
		ls -l $CONF $SAMPLE $PROGRAM 2>&1
		for _f in $CONF $SAMPLE; do
			[ -f $_f ] && echo "== $_f" && cat $_f
		done
		cmp -s $CONF $SAMPLE && echo "configuration equals the sample" ||
		    echo "configuration differs from the sample, or one is absent"
		echo "-- process"
		_pid=$(pgrep -f kulea-test-daemon)
		if [ -n "$_pid" ]; then
			ps -o pid= -o user= -o lstart= -o command= -p "$_pid"
			fstat -p "$_pid" | awk '$4 == "text" { print "text: inode " $6 " size " $9 }'
			[ -f $PROGRAM ] && stat -f 'program file: inode %i size %z' $PROGRAM
		else
			echo "not running"
		fi
	} >"$O/$1.state.txt" 2>&1
	echo "--- state $1"
	cat "$O/$1.state.txt"
}

# written NAME PACKAGE: inode and change time of each file of a package
written() {
	pkg_info -qL "$2" | while read -r _f; do
		stat -f '%i %c %z %N' "$_f"
	done >"$O/$1.files.txt" 2>&1
}

install_running() {
	inv setup-add "$first $add kulea-test-daemon-0.1.0" || end_run 1
	inv setup-enable "rcctl enable $SERVICENAME" || end_run 1
	inv setup-start "rcctl start $SERVICENAME" || end_run 1
}

change_conf() {
	echo "# changed by the administrator" >>$CONF
}

list_before
case $CASE in
install)					# A-1
	measure $CASE-a
	net_inv add "$first $add kulea-test-daemon-0.1.0"
	measure $CASE-b
	state after
	;;
other-id | id-taken | other-group)		# A-2
	case $CASE in
	other-id) useradd -u 60100 -g nogroup -d /var/empty -s /sbin/nologin _kuleatest ;;
	id-taken) useradd -u 60199 -g nogroup -d /var/empty -s /sbin/nologin kuleaother ;;
	other-group) groupadd -g 60100 _kuleatest ;;
	esac || end_run 1
	state before
	measure $CASE-a
	net_inv add "$first $add kulea-test-daemon-0.1.0"
	measure $CASE-b
	state after
	;;
update-unchanged | update-changed)		# A-3
	install_running
	[ $CASE = update-changed ] && change_conf
	state before
	written before kulea-test-daemon-0.1.0
	sleep 2
	measure $CASE-a
	net_inv update "$later $add -u kulea-test-daemon"
	measure $CASE-b
	state after
	written after kulea-test-daemon-0.2.0
	inv check "rcctl check $SERVICENAME"
	;;
delete-unchanged | delete-changed | purge-unchanged | purge-changed)	# A-4
	install_running
	case $CASE in *-changed) change_conf ;; esac
	state before
	measure $CASE-a
	flag=
	case $CASE in purge-*) flag=-c ;; esac
	net_inv delete "pkg_delete -I -x $flag kulea-test-daemon"
	measure $CASE-b
	state after
	;;
needed)						# A-5
	inv setup-add "$first $add kulea-test-daemon-0.1.0" || end_run 1
	measure $CASE-a
	inv delete-jsonc "pkg_delete -I -x json-c"
	inv delete-atspi "pkg_delete -I -x py3-atspi"
	measure $CASE-b
	pkg_info -q | grep -E '^(json-c|py3-atspi|kulea-test-daemon)-' >"$O/still.txt"
	cat "$O/still.txt"
	;;
amount)						# A-6
	inv setup-add "$first $add kulea-test-daemon-0.1.0 kulea-test-same-0.1.0" || end_run 1
	written same-before kulea-test-same-0.1.0
	written daemon-before kulea-test-daemon-0.1.0
	sleep 2
	measure $CASE-a
	net_inv update-same "$later $add -u kulea-test-same"
	measure $CASE-b
	net_inv update-daemon "$later $add -u kulea-test-daemon"
	measure $CASE-c
	written same-after kulea-test-same-0.2.0
	written daemon-after kulea-test-daemon-0.2.0
	;;
*) end_run 1 ;;
esac
read_back
end_run 0
