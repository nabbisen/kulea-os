#!/bin/sh
# VT-007, rows P-4, P-5 and B-1 on vt007-p (all patches installed, after a
# restart).
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
wait_relink
echo "=== row P-4"
boot_and_patches "after a restart" | tee "$O/p4-after-restart.txt"
echo "--- which patches hold files of the kernel relink"
url=$(cat /etc/installurl)/syspatch/8.0/amd64
for p in $(ls /var/syspatch); do
	f=$(mktemp /mnt/p.XXXXXXXX)
	ftp -Vo "$f" "$url/syspatch80-${p#80-}.tgz" >/dev/null 2>&1 || { echo "$p: not retrieved"; continue; }
	echo "$p: $(tar -tzf "$f" | grep -c '^usr/share/relink/kernel/') files of usr/share/relink/kernel, $(tar -tzf "$f" | grep -vc '^usr/share/relink/kernel/') other"
	rm -f "$f"
done | tee "$O/p4-relink.txt"
echo "=== row P-5"
for p in $(ls /var/syspatch); do
	id=${p#80-}
	ftp -Vo "/mnt/$id.patch.sig" "http://10.0.2.100/pub/OpenBSD/patches/8.0/common/$id.patch.sig" >/dev/null 2>&1 ||
	    { echo "$id: not retrieved"; continue; }
	if signify -Vep /etc/signify/openbsd-80-base.pub -x "/mnt/$id.patch.sig" -m "/mnt/$id.patch" >/dev/null 2>&1; then
		echo "$id: verified"
		# the description: the text before the lines on how to apply it
		sed -n '/^Apply by/q;p' "/mnt/$id.patch" | sed 's/^/  | /'
	else
		echo "$id: signature not verified"
	fi
done >"$O/p5.txt"
grep -c ': verified' "$O/p5.txt"
head -40 "$O/p5.txt"
echo "=== row B-1"
ls -l /usr/sbin/dbupdate /usr/share/man/man8/dbupdate.8
cp /usr/sbin/dbupdate "$O/dbupdate.sh"
ls -ld /var/dbupdate 2>&1
measure b1-a
net_inv b1-n 'dbupdate -n'
measure b1-b
inv b1-user 'su -fl -s /bin/sh tester -c "dbupdate -n"'
inv b1-help 'dbupdate -x'
console_inv b1 'dbupdate -n'
end_run 0
