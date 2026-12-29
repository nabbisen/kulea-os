#!/bin/sh
# VT-008, rows P-2 and P-3, on vt008-p (OpenBSD 7.9 with the packages of the
# profile): the test packages of the series 79 are installed, and the apply
# script of that series makes the deviations (mode install, then check). The
# job stands where the installer of the product would stand: it places the
# public test key of the series 79 in /etc/signify before the first package of
# the series. Run a second time it would show a different thing: the job is
# run once.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
APPLY=/usr/local/libexec/kulea/kulea-apply
status=0
echo "$SERVICE/pub/OpenBSD" >/etc/installurl

# state NAME: what the deviations touch, read back.
state() {
	echo "=== state: $1"
	for f in /etc/pf.conf /etc/rc.conf.local /etc/login.conf.d/kulea /etc/doas.conf \
	    /etc/sysmerge.ignore /etc/hostname.* /etc/apm/suspend /etc/apm/hibernate \
	    /etc/apm/resume /etc/hotplug/attach /etc/hotplug/detach; do
		if [ -f "$f" ]; then
			echo "$(ls -l "$f" | awk '{print $1, $3, $4}') $(sha256 -q "$f") $f"
		else
			echo "absent $f"
		fi
	done
	ls /etc/signify | sed -n 's/^kuleatest-/key: kuleatest-/p'
	if grep -q '^root:\*\*\*\*\*\*\*\*\*\*\*\*\*:' /etc/master.passwd; then
		echo "password field of root: 13 asterisks"
	else
		echo "password field of root: another value (not copied)"
	fi
	grep '^wheel:' /etc/group
	echo "services on: $(rcctl ls on | tr '\n' ' ')"
	for f in /etc/rc.conf.local /etc/hostname.*; do
		[ -f "$f" ] && sed "s|^|$f: |" "$f"
	done
}

echo "=== the interfaces that the kernel attached"
ifconfig -a | sed -n -e '/^[a-z]*[0-9]*: /s/:.*//p' -e '/media:/p'

cp "$DIR/kuleatest-79-pkg.pub" /etc/signify/kuleatest-79-pkg.pub || end_run 1
chmod 644 /etc/signify/kuleatest-79-pkg.pub

echo "=== the test packages of the series 79"
net_inv pkg-add-79 "PKG_PATH=installpath:$SERVICE/vt-008/series79/ pkg_add -I kulea-test-config kulea-test-daemon" ||
    status=1
grep -E -h '^@(name|signer)' /var/db/pkg/kulea-*/+CONTENTS | tee "$O/signers-kulea.txt"
pkg_info -q | sort >"$O/packages-all.txt"
for f in /var/db/pkg/*/+CONTENTS; do
	n=${f%/+CONTENTS}
	echo "${n##*/} $(sed -n 's/^@signer //p' "$f" | sed -n 1p)"
done >"$O/signers.txt"
echo "packages by signer:"
awk '{print $2}' "$O/signers.txt" | sort | uniq -c
# what the installed packing lists record of a signature
{
	echo "installed packages: $(ls /var/db/pkg | wc -l | tr -d ' ')"
	echo "with a line @signer: $(grep -l '^@signer ' /var/db/pkg/*/+CONTENTS | wc -l | tr -d ' ')"
	echo "with a line @digital-signature: $(grep -l '^@digital-signature ' /var/db/pkg/*/+CONTENTS | wc -l | tr -d ' ')"
	grep -E '^@(name|signer|digital-signature)' /var/db/pkg/quirks-*/+CONTENTS
} | tee "$O/signature-record.txt"

state "before mode install" | tee "$O/state-before.txt"
inv apply-install "$APPLY install" || status=1
state "after mode install" | tee "$O/state-after.txt"
inv apply-check "$APPLY check" || status=1
[ -f /var/db/kulea/defaults/applied ] && cp /var/db/kulea/defaults/applied "$O/applied.txt"
cat "$O/applied.txt"

echo "=== P-3: the reference ruleset of the etc set of this release"
T=$(mktemp -d /tmp/ref.XXXXXXXXXX) || end_run 1
(cd "$T" && tar -xzpf /var/sysmerge/etc.tgz ./etc/pf.conf) || status=1
echo "$(sysctl -n kern.osrelease) $(sha256 -q "$T/etc/pf.conf") $(sed -n 1p "$T/etc/pf.conf")" |
    tee "$O/reference-pf.txt"
cp "$T/etc/pf.conf" "$O/reference-pf.ref"
df -k >"$O/df.txt"
cat "$O/df.txt"
end_run $status
