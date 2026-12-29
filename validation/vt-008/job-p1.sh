#!/bin/sh
# VT-008, rows K-3 and P-1, on the installed guest of OpenBSD 7.9: the keys of
# /etc/signify, every base patch of 7.9, the packages that the profile of
# VT-015 requests (those of VT-032 and of VT-015), and the files of the
# prototype of the profile. The files of profile.tar are unpacked only: the
# service settings are deviations, which the apply script makes in row P-2.
# The test packages of the series 79 follow in job-p2.sh.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
PACKAGES="xfce mousepad py3-atspi firefox-esr mpv vlc parole xfce4-power-manager xfce4-xkb"
status=0

keys() {
	ls -l /etc/signify
	(cd /etc/signify && sha256 -b openbsd-79-* openbsd-80-* 2>/dev/null) |
	    sed 's/ = .*/ = (not copied)/'
}
space() { df -k; }

sysctl kern.osrelease kern.version | sed -n 1p
echo "=== the routes of the guest"
route -n show -inet | tee "$O/routes.txt"
echo "=== K-3: /etc/signify of the installed release"
keys | tee "$O/signify-installed.txt"
space >"$O/df-installed.txt"
pkg_info -q | sort >"$O/packages-installed.txt"
cat /etc/installurl >"$O/installurl-installed.txt"
echo "$SERVICE/pub/OpenBSD" >/etc/installurl

echo "=== base patches"
n=1
while :; do
	net_inv syspatch-check-$n "syspatch -c" || status=1
	cp "$O/syspatch-check-$n.out" "$O/syspatch-wanted.txt"
	[ -s "$O/syspatch-wanted.txt" ] || break
	[ $n -le 3 ] || { status=1; break; }
	net_inv syspatch-$n "syspatch"
	n=$((n + 1))
done
wait_relink
syspatch -l >"$O/syspatch-installed.txt"
echo "patches installed: $(grep -c . "$O/syspatch-installed.txt")"

echo "=== the packages of the profile"
net_inv pkg-add-profile "pkg_add -I $PACKAGES" || status=1
pkg_info -q | sort >"$O/packages-profile.txt"
pkg_info -mz >"$O/packages-requested.txt"

echo "=== the files of the profile"
tar -xpf "$DIR/profile.tar" -C / || status=1
tar -tf "$DIR/profile.tar"

echo "=== K-3, after the patches"
keys >"$O/signify-patched.txt"
diff "$O/signify-installed.txt" "$O/signify-patched.txt" && echo "unchanged"
space >"$O/df-profile.txt"
cat "$O/df-profile.txt"
end_run $status
