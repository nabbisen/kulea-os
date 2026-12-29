#!/bin/sh
# VT-008, design item 4, on vt008-b: the packages of the test series that are
# built here. kulea-test-config 79.0.0 and 80.0.0 (architecture "*") and
# kulea-test-daemon 0.2.0 (series 80) are built with the ports framework of
# OpenBSD 8.0 from validation/vt-008/ports and signed by tester, who holds the
# private keys: 79.0.0 with kuleatest-79-pkg, the two of the series 80 with
# kuleatest-80-pkg. The distribution files of kulea-test-config are made here,
# because they hold the public test keys. The daemon of the series 79 is built
# on OpenBSD 7.9 (job-build79.sh) and signed by job-sign79.sh.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
PROJ=/home/kulea-ports
KEYS=/home/tester/keys
ALL=/usr/ports/packages/$(uname -m)/all
status=0
rm -rf /home/kulea-ports
mkdir -p $PROJ
tar -xf "$DIR/ports.tar" -C $PROJ || end_run 1
chown -R root:wheel $PROJ
chmod -R a+rX $PROJ
mkdir -p /mnt/src
tar -xf "$DIR/source.tar" -C /mnt/src || end_run 1
sed '/^PORTSDIR_PATH=/d' /etc/mk.conf >/tmp/mk.conf.new
cat /tmp/mk.conf.new >/etc/mk.conf
echo "PORTSDIR_PATH=/usr/ports:/usr/ports/mystuff:$PROJ" >>/etc/mk.conf
grep -q _kuleatest /usr/ports/infrastructure/db/user.list ||
    printf '60199 _kuleatest\t\t_kuleatest\t\tkulea/kulea-test-daemon\n' \
    >>/usr/ports/infrastructure/db/user.list

# The framework keeps the packing list of the newest version that it built
# (/usr/ports/plist) and refuses to build an older one: the lists of the test
# configuration package of an earlier run of this job are removed.
rm -f /usr/ports/plist/*/kulea-test-config-*

# The scripts of the package are read by the shell of the guest before they
# are packed: a shell of the host accepts words that ksh(1) does not.
echo "=== the shell reads the scripts of the package"
for f in /mnt/src/kulea-apply /mnt/src/kulea-upgrade /mnt/src/apm-* /mnt/src/hotplug-*; do
	sh -n "$f" || { echo "parse error: $f"; end_run 1; }
	echo "read: ${f##*/}"
done

echo "=== the distribution files of kulea-test-config"
install -d -o _pfetch -g _pfetch -m 755 /usr/ports/distfiles
for s in 79 80; do
	v=$s.0.0
	name=kulea-test-config-$v
	d=/mnt/cfg/$name
	rm -rf "${d:?}"
	mkdir -p $d/defaults
	cp /mnt/src/kulea-apply /mnt/src/kulea-upgrade /mnt/src/apm-* /mnt/src/hotplug-* $d/
	cp /mnt/src/pf.conf-$s $d/defaults/pf.conf
	cp /mnt/src/login.conf.d-kulea /mnt/src/doas.conf $d/defaults/
	for n in pf.conf login.conf.d-kulea doas.conf; do
		: >$d/defaults/$n.earlier
		if [ $s = 80 ]; then
			sha256 -q /mnt/cfg/kulea-test-config-79.0.0/defaults/$n >$d/defaults/$n.earlier
		fi
	done
	echo $s >$d/release
	echo $v >$d/version
	echo "http://10.0.2.100/vt-008/series$((s + 1))/" >$d/repository-next
	cp $KEYS/kuleatest-$s-pkg.pub $KEYS/kuleatest-$((s + 1))-pkg.pub $d/ || end_run 1
	chmod -R a+rX $d
	ls -R $d
	(cd /mnt/cfg && tar -czf /usr/ports/distfiles/$name.tar.gz $name) || end_run 1
	(cd /usr/ports/distfiles && sha256 -b $name.tar.gz &&
	    echo "SIZE ($name.tar.gz) = $(stat -f %z $name.tar.gz)") \
	    >$PROJ/kulea/kulea-test-config/distinfo-$v
	chown _pfetch:_pfetch /usr/ports/distfiles/$name.tar.gz
done

# build PORT PACKAGE MAKE-VARIABLES
build() {
	_port=$PROJ/kulea/$1 _pkg=$2
	shift 2
	(cd $_port && make "$@" fix-permissions) >>"$O/fix-permissions.txt" 2>&1
	su tester -c "cd $_port && make $* clean=packages && make $* clean=plist &&
	    make $* clean" >>"$O/clean.txt" 2>&1
	rm -f "${ALL:?}"/"${_pkg:?}".tgz
	inv build-$_pkg "su tester -c 'cd $_port && make $* package'" || status=1
	ls -l $ALL/$_pkg.tgz || status=1
}
build kulea-test-config kulea-test-config-79.0.0 KULEA_VERSION=79.0.0
build kulea-test-config kulea-test-config-80.0.0 KULEA_VERSION=80.0.0
build kulea-test-daemon kulea-test-daemon-0.2.0 KULEA_VERSION=0.2.0
[ $status = 0 ] || end_run 1

echo "=== signing"
# sign KEY PACKAGE
sign() {
	_u=/home/tester/unsigned/$1 _s=/home/tester/signed/$1
	install -d -o tester -g tester -m 755 /home/tester/unsigned /home/tester/signed $_u $_s
	rm -f "${_u:?}"/*.tgz
	install -o tester -g tester -m 644 $ALL/$2.tgz $_u/
	inv sign-$1-$2 "su tester -c 'pkg_sign -v -s signify2 -s $KEYS/kuleatest-$1.sec -o $_s -S $_u'"
	cp $_s/$2.tgz "$O/s$1-$2.tgz" || status=1
}
sign 79-pkg kulea-test-config-79.0.0
sign 80-pkg kulea-test-config-80.0.0
sign 80-pkg kulea-test-daemon-0.2.0
ls -l "$O"/*.tgz
end_run $status
