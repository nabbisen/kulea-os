#!/bin/sh
# VT-008, rows U-8 to U-10, on a copy of the guest that was upgraded with the
# completion script held back: the completion script is run once, as a daemon
# runs it, with no other change. A watcher beside it keeps, at each change of
# the state file, the state and the space of every file system, puts a mark
# into the log of the requests, and samples the space used every second. The
# results are read back afterwards from the system.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
SELF=/usr/local/libexec/kulea/kulea-upgrade
S=/var/db/kulea/helper

# scheduled: the number of lines of /etc/rc.firsttime that start the script.
scheduled() {
	cat /etc/rc.firsttime 2>/dev/null | grep -cxF "$SELF"
}

# daemon_state: the process of the test daemon, and whether the program that
# it runs is the file that is installed now (fstat(1) names the file of the
# program as "text").
BIN=/usr/local/libexec/kulea/kulea-test-daemon
daemon_state() {
	echo "installed: $(pkg_info -q | grep kulea-test-daemon)"
	_p=$(pgrep -U _kuleatest)
	echo "process $_p, started $(ps -o lstart= -p "$_p")"
	echo "file number of the program it runs: $(fstat -p "$_p" |
	    awk '$4 == "text" { print $6 }')"
	echo "file number of the installed program: $(ls -i $BIN | awk '{ print $1 }')"
}

# watch: until /mnt/watch-stop exists.
watch() {
	_n=0
	_last=
	while [ ! -f /mnt/watch-stop ]; do
		_now=$(cat $S/upgrade 2>/dev/null)
		if [ "$_now" != "$_last" ]; then
			_n=$((_n + 1))
			mark "state-$_n"
			{
				date -u '+%H:%M:%S'
				echo "$_now" | sed 's/^/  | /'
				echo "lines of the script in /etc/rc.firsttime: $(scheduled)"
				df -k
			} >"$O/u8-state-$_n.txt"
			_last=$_now
		fi
		echo "$(date '+%s') $_n $(df -k /usr /usr/local /var /home / |
		    awk 'NR > 1 { printf "%s=%s ", $6, $3 }')scheduled=$(scheduled)" >>"$O/u8-space.txt"
		sleep 1
	done
}

echo "release: $(sysctl -n kern.osrelease)"
cat /etc/installurl
sed 's/^/  | /' $S/upgrade
df -k | tee "$O/u8-df-before.txt"
pkg_info -q >"$O/u8-packages-before.txt"
{ echo "=== before the update"; daemon_state; } | tee "$O/u8-daemon.txt"

rm -f /mnt/watch-stop
watch &
watcher=$!
net_inv u8-run "$SELF"
: >/mnt/watch-stop
wait $watcher

echo "=== read back"
df -k | tee "$O/u8-df-after.txt"
sed 's/^/  | /' $S/upgrade | tee "$O/u8-state.txt"
for f in $S/upgrade-*; do
	[ -f "$f" ] && cp "$f" "$O/u8-${f##*/}.txt"
done
ls -l /etc/rc.firsttime 2>&1
grep -s . /etc/rc.firsttime | tee "$O/u8-rc.firsttime.txt"
pkg_info -q >"$O/u8-packages-after.txt"
for f in /var/db/pkg/*/+CONTENTS; do
	n=${f%/+CONTENTS}
	echo "${n##*/} $(sed -n 's/^@signer //p' $f | sed -n 1p)"
done >"$O/u8-signers.txt"
echo "installed: $(grep -c . "$O/u8-packages-after.txt")"
awk '{ print $2 }' "$O/u8-signers.txt" | sort | uniq -c
net_inv u8-dry "pkg_add -n -u"
rcctl check kulea_test_daemon
{ echo "=== after the update"; daemon_state; ps -U _kuleatest -o user,command; } | tee -a "$O/u8-daemon.txt"
end_run 0
