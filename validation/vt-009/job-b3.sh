#!/bin/sh
# VT-009, row B-3, on vt009-b from its recorded state: every test package is
# built with the framework, then signed with pkg_sign(1) by tester, who holds
# the private keys. The signed packages, and one unsigned one for row S-2,
# leave the guest over the transfer of the rig; no key leaves it, and no
# listing that holds a checksum of a key file is written out.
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
KEYS=/home/tester/keys
UNSIGNED=/home/tester/unsigned
SIGNED=/home/tester/signed
ALL=/usr/ports/packages/$A/all
install -d -o tester -g tester -m 755 $UNSIGNED $SIGNED

echo "=== the distribution files of kulea-test-config, with the public keys"
for spec in 80.0.0:80:81 81.0.0:81:82; do
	v=${spec%%:*}
	s=${spec#*:}
	name=kulea-test-config-$v
	mkdir -p /mnt/cfg/$name
	for n in ${s%:*} ${s#*:}; do
		cp $KEYS/kuleatest-$n-media.pub $KEYS/kuleatest-$n-pkg.pub /mnt/cfg/$name/ || end_run 1
	done
	chmod 644 /mnt/cfg/$name/*.pub
	install -d -o _pfetch -g _pfetch -m 755 /usr/ports/distfiles
	(cd /mnt/cfg && tar -czf /usr/ports/distfiles/$name.tar.gz $name) || end_run 1
	(cd /usr/ports/distfiles && sha256 -b $name.tar.gz &&
	    echo "SIZE ($name.tar.gz) = $(stat -f %z $name.tar.gz)") \
	    >$PROJ/kulea/kulea-test-config/distinfo-$v
	chown _pfetch:_pfetch /usr/ports/distfiles/$name.tar.gz
done
(cd $PROJ/kulea/kulea-test-daemon && make fix-permissions >"$O/fix-permissions.txt" 2>&1)

# build LABEL PORT PACKAGE [MAKE VARIABLES]: the port is cleaned, built, and
# the package copied to the directory LABEL of the unsigned packages
build() {
	_label=$1 _port=$PROJ/kulea/$2 _pkg=$3
	shift 3
	# the framework refuses a package whose packing list differs from the
	# registered one of the same name without a new revision
	su tester -c "cd $_port && make $* clean=packages && make $* clean=plist &&
	    make $* clean" >>"$O/clean.txt" 2>&1
	rm -f $ALL/$_pkg.tgz
	inv build-$_label "su tester -c 'cd $_port && make $* package'" || return 1
	install -d -o tester -g tester -m 755 $UNSIGNED/$_label
	install -o tester -g tester -m 644 $ALL/$_pkg.tgz $UNSIGNED/$_label/
}
status=0
build d1 kulea-test-daemon kulea-test-daemon-0.1.0 KULEA_VERSION=0.1.0 || status=1
# the framework resolves the dependency through the package path of the port
# that it names, so that port keeps its own path for this build
build d4 kulea-test-daemon kulea-test-daemon-0.1.0 KULEA_VERSION=0.1.0 KULEA_SHADOW=Yes \
    KULEA_OWN_PKGPATH=Yes || status=1
# 0.2.0 after every build of 0.1.0: the framework refuses a version older
# than one that it has registered
build d2 kulea-test-daemon kulea-test-daemon-0.2.0 KULEA_VERSION=0.2.0 || status=1
build same1 kulea-test-same kulea-test-same-0.1.0 KULEA_VERSION=0.1.0 || status=1
build same2 kulea-test-same kulea-test-same-0.2.0 KULEA_VERSION=0.2.0 || status=1
build clash kulea-test-clash kulea-test-clash-0.1.0 || status=1
build off official-name xfce4-xkb-99.0 || status=1
build own official-name xfce4-xkb-99.0 KULEA_OWN_PKGPATH=Yes || status=1
build cfg80 kulea-test-config kulea-test-config-80.0.0 KULEA_VERSION=80.0.0 || status=1
build cfg81 kulea-test-config kulea-test-config-81.0.0 KULEA_VERSION=81.0.0 || status=1
[ $status = 0 ] || end_run 1

# The content of the built programs and data files: the two builds of the
# daemon hold the same program, the two builds of kulea-test-same the same
# data.
{
	for l in d1 d2 d4 same1 same2; do
		rm -rf /mnt/x && mkdir /mnt/x
		tar -xzf $UNSIGNED/$l/*.tgz -C /mnt/x 2>/dev/null
		(cd /mnt/x && find . -type f ! -name '+*' | sort | while read f; do
			echo "$l $f $(sha256 -q "$f")"; done)
	done
} >"$O/content.txt"

echo "=== signing"
# sign LABEL KEY: every package of the directory LABEL with the key KEY
sign() {
	inv sign-$2-$1 "su tester -c 'pkg_sign -v -s signify2 -s $KEYS/kuleatest-$2.sec \
	    -o $SIGNED/$2/$1 -S $UNSIGNED/$1'"
}
for k in 80-pkg 81-pkg 00-pkg 80-media 82-pkg; do
	install -d -o tester -g tester -m 755 $SIGNED/$k
done
for l in d1 d2 d4 same1 same2 clash off own cfg80; do
	sign $l 80-pkg || status=1
done
sign d1 81-pkg || status=1
sign cfg81 81-pkg || status=1
sign d1 00-pkg || status=1
sign d1 80-media || status=1
sign d1 82-pkg || status=1

echo "=== the signer and the date that pkg_info reads from a signed file"
# pkg_info(1) verifies the file and reads nothing from one whose key it does
# not trust: the media-key file is read first as it is, then the two package
# keys are placed in /etc/signify of this run's snapshot for the two reads
for k in 80-media 80-pkg-untrusted 80-pkg 81-pkg; do
	[ $k = 80-pkg ] && cp $KEYS/kuleatest-80-pkg.pub $KEYS/kuleatest-81-pkg.pub /etc/signify/
	f=$SIGNED/${k%-untrusted}/d1/kulea-test-daemon-0.1.0.tgz
	inv info-$k "pkg_info -f $f"
	cat "$O/info-$k.err"
	inv info-list-$k "pkg_info -C $f"
	cat "$O/info-list-$k.out" "$O/info-list-$k.err"
done
rm -f /etc/signify/kuleatest-80-pkg.pub /etc/signify/kuleatest-81-pkg.pub
# pkg_add(1) takes the signer and the date from the comment of the gzip
# header of the file: its lines, without the line of the signature
perl -MIO::Uncompress::Gunzip -e '
	my $z = IO::Uncompress::Gunzip->new($ARGV[0]) or die;
	for (split /\n/, $z->getHeaderInfo->{Comment}) {
		print "$_\n" if /^(untrusted comment|key=|date=)/;
	}' $SIGNED/80-pkg/d1/kulea-test-daemon-0.1.0.tgz >"$O/header-80-pkg.txt"
cat "$O/header-80-pkg.txt"

ls -lR /usr/ports/packages /usr/ports/plist >"$O/package-directory.txt" 2>&1
registry_remove

echo "=== the packages for the test repository"
for k in 80-pkg 81-pkg 00-pkg 80-media 82-pkg; do
	for d in $SIGNED/$k/*; do
		for f in $d/*.tgz; do
			cp $f "$O/s$k-${d##*/}-${f##*/}" || status=1
		done
	done
done
cp $UNSIGNED/d1/kulea-test-daemon-0.1.0.tgz "$O/unsigned-d1-kulea-test-daemon-0.1.0.tgz" ||
    status=1
ls -l "$O"/*.tgz
end_run $status
