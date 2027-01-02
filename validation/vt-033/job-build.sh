#!/bin/sh
# VT-033, design items 7 and 8 of H-006-02, on vt033-b from its state with the
# keys: the three test packages of VT-010's working set are built from the
# ports of VT-009, with the version of the test image, and signed with the
# test keys of this task. For row R-3 also: the test package under an official
# name, one test package signed with the key of the following series, and one
# without a signature. The signed packages and the public keys leave the guest
# over the transfer of the rig; no private key does, and no checksum of a key.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/lib9.sh"
. "$DIR/lib9b.sh"
begin_run
ports_unpack
set_path "$FULL"
registry_line 60199
V=0.1.0
KEYS=/home/tester/keys
UNSIGNED=/home/tester/unsigned
SIGNED=/home/tester/signed
ALL=/usr/ports/packages/$A/all
install -d -o tester -g tester -m 755 $UNSIGNED $SIGNED

# kulea-test-config of VT-009 holds the packing list of the versions 80.0.0
# and 81.0.0. Every kulea package of one build carries the version of the
# build (ADR-0021, section 6, rule 4): the copy in this guest gets the packing
# list under the version of the test image.
CFG=$PROJ/kulea/kulea-test-config
cp $CFG/pkg/PLIST-80.0.0 $CFG/pkg/PLIST-$V
name=kulea-test-config-$V
mkdir -p /mnt/cfg/$name
for n in 80 81; do
	cp $KEYS/kuleatest-$n-media.pub $KEYS/kuleatest-$n-pkg.pub /mnt/cfg/$name/ || end_run 1
done
chmod 644 /mnt/cfg/$name/*.pub
install -d -o _pfetch -g _pfetch -m 755 /usr/ports/distfiles
(cd /mnt/cfg && tar -czf /usr/ports/distfiles/$name.tar.gz $name) || end_run 1
(cd /usr/ports/distfiles && sha256 -b $name.tar.gz &&
    echo "SIZE ($name.tar.gz) = $(stat -f %z $name.tar.gz)") >$CFG/distinfo-$V
chown _pfetch:_pfetch /usr/ports/distfiles/$name.tar.gz
(cd $PROJ/kulea/kulea-test-daemon && make fix-permissions >"$O/fix-permissions.txt" 2>&1)

# build PORT PACKAGE [MAKE VARIABLES]
build() {
	_port=$PROJ/kulea/$1 _pkg=$2
	shift 2
	su tester -c "cd $_port && make $* clean=packages && make $* clean=plist &&
	    make $* clean" >>"$O/clean.txt" 2>&1
	rm -f $ALL/$_pkg.tgz
	inv build-$_pkg "su tester -c 'cd $_port && make $* package'"
	# pkg_sign(1) takes a directory as its source: one for each package
	install -d -o tester -g tester -m 755 $UNSIGNED/$_pkg
	install -o tester -g tester -m 644 $ALL/$_pkg.tgz $UNSIGNED/$_pkg/
}
status=0
build kulea-test-daemon kulea-test-daemon-$V KULEA_VERSION=$V || status=1
build kulea-test-same kulea-test-same-$V KULEA_VERSION=$V || status=1
build kulea-test-config kulea-test-config-$V KULEA_VERSION=$V || status=1
build official-name xfce4-xkb-99.0 || status=1
[ $status = 0 ] || end_run 1

echo "=== signing"
# sign KEY PACKAGE...
sign() {
	_key=$1
	shift
	install -d -o tester -g tester -m 755 $SIGNED/$_key
	for _p in "$@"; do
		inv sign-$_key-$_p "su tester -c 'pkg_sign -v -s signify2 -s $KEYS/kuleatest-$_key.sec \
		    -o $SIGNED/$_key -S $UNSIGNED/$_p'"
		[ -f $SIGNED/$_key/$_p.tgz ] || status=1
	done
}
sign 80-pkg kulea-test-daemon-$V kulea-test-same-$V kulea-test-config-$V xfce4-xkb-99.0
sign 81-pkg kulea-test-same-$V
for k in 80-pkg 81-pkg; do
	for f in $SIGNED/$k/*.tgz; do
		cp $f "$O/s$k--${f##*/}" || status=1
	done
done
cp $UNSIGNED/kulea-test-daemon-$V/kulea-test-daemon-$V.tgz "$O/unsigned--kulea-test-daemon-$V.tgz" || status=1
cp $KEYS/kuleatest-80-*.pub $KEYS/kuleatest-81-*.pub "$O/" || status=1
registry_remove
ls -l "$O"/*.tgz
end_run $status
