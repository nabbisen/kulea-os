#!/bin/sh
# VT-010, H-005-04, design item 5: the changes of the guest vt010-s, a copy of
# vt007-s. The four public test keys of the series 80 and 81 into
# /etc/signify, as the site set places them (no content of a key is printed);
# /etc/installurl as the installation left it (design item 6; record of VT-027,
# O-13); and the agent of this task.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/lib10.sh"
begin_run
status=0
echo "--- before"
{
	echo "installed packages: $(pkg_info -q | wc -l | tr -d ' ')"
	echo "installed patches: $(syspatch -l | wc -l | tr -d ' ')"
	echo "/etc/installurl: $(cat /etc/installurl)"
	ls /etc/signify | tr '\n' ' '
	echo
} >"$O/before.txt"
cat "$O/before.txt"
for k in 80-pkg 80-media 81-pkg 81-media; do
	install -o root -g wheel -m 644 "$DIR/kuleatest-$k.pub" /etc/signify/ || status=1
	cmp -s "$DIR/kuleatest-$k.pub" /etc/signify/kuleatest-$k.pub || status=1
done
echo https://cdn.openbsd.org/pub/OpenBSD >/etc/installurl
install -o root -g wheel -m 600 "$DIR/agent.sh" /root/rig/agent.sh.new &&
    mv /root/rig/agent.sh.new /root/rig/agent.sh || status=1
{
	echo "installed packages: $(pkg_info -q | wc -l | tr -d ' ')"
	echo "/etc/installurl: $(cat /etc/installurl)"
	ls -l /etc/signify/kuleatest-* | awk '{print $1, $3, $4, $NF}'
	sha256 /root/rig/agent.sh
	df -k
} >"$O/after.txt"
cat "$O/after.txt"
sync
end_run $status
