#!/bin/sh
# VT-012, rows H-1: one build of the port of the prototype in the build host.
# Runs as root in the guest; 50-build.py delivers it with
#   /tmp/rig-mode        build, or unsafe
#   /tmp/rig-port.tar    the port directory vt012-helperd/
# and starts it (design rule 1 of H-001-04).
#
# The configuration is that of VT-017 (validation/vt-017/guest-port.sh): the
# ports framework with privilege separation, SITE_OPENBSD empty, and the rules
# of pf(4) of the release, which block the traffic of the build account. The
# crate and the distribution file come from the service of the rig.
#
# Output goes to the serial port, between "=== guest-port begin" and
# "=== guest-port end STATUS". The two packages (the prototype, and the flavor
# "trial") go to the second disk at the end.

exec >/dev/cua00 2>&1
echo "=== guest-port begin"
MODE=$(cat /tmp/rig-mode 2>/dev/null)
PORT=/usr/ports/mystuff/sysutils/vt012-helperd
WRK=/usr/ports/pobj/vt012-helperd-0.1.0
PKGS=/usr/ports/packages/amd64/all
CRATES=http://10.0.2.100/vt-012/crates-io/
case $MODE in
build | unsafe) echo "mode: $MODE" ;;
*) echo "unknown mode"; echo "=== guest-port end 2"; exit 2 ;;
esac

step() {
	echo "RIGSTEP $1 $(date -u +%s)"
	echo "--- $1"
}

# make WORDS... as tester in the port directory; prints the status.
tmake() {
	su tester -c "cd $PORT && make 'SITES.cargo=$CRATES' $*"
	st=$?
	echo "make $* as tester: status $st"
	return $st
}

step versions
echo "uname: $(uname -srm)"
rustc --version
cargo --version

step setup
mkdir -p /usr/ports/mystuff/sysutils
tar -xf /tmp/rig-port.tar -C /usr/ports/mystuff/sysutils || { echo "=== guest-port end 1"; exit 1; }
printf '%s\n' "PORTS_PRIVSEP=Yes" "PROGRESS_METER=No" "SITE_OPENBSD=" >/etc/mk.conf
cat >/etc/doas.conf <<-'EOT'
permit nopass keepenv tester as _pbuild
permit nopass keepenv tester as _pfetch
permit nopass setenv { TRUSTED_PKG_PATH } tester as root cmd /usr/sbin/pkg_add
permit nopass tester as root cmd /usr/sbin/pkg_delete
EOT
(cd $PORT && make fix-permissions) || { echo "=== guest-port end 1"; exit 1; }
# The ports tree of the build environment registers each account of the project
# by one line in its account registry (ADR-0021, section 6, rule 7); without
# the line pkg_create(1) refuses the package. The run is a snapshot.
USERLIST=/usr/ports/infrastructure/db/user.list
if grep -E '^60100[[:space:]]|_kuleahelper' $USERLIST; then
	echo "the account registry holds the name or the identifier already"
	echo "=== guest-port end 1"
	exit 1
fi
printf '60100 _kuleahelper\t_kuleahelper\tsysutils/vt012-helperd\n' >>$USERLIST
echo "the line added to $USERLIST:"
tail -n 1 $USERLIST
su tester -c "cd $PORT && make show='PORTS_PRIVSEP FETCH_USER BUILD_USER WRKOBJDIR FLAVORS'"
echo "pf: $(pfctl -s info 2>&1 | head -n 1)"
echo "the loaded rules (pfctl -s rules):"
pfctl -s rules 2>&1 | sed 's/^/  | /'

fail=0
if [ "$MODE" = build ]; then
	for target in fetch checksum extract build test fake package; do
		step "$target"
		case $target in
		build | test)
			tmake "$target" >/tmp/rig-make.txt 2>&1 || fail=1
			grep -E "^(warning|error)|^ +--> |Compiling|Finished|^test |^running|test result|^make |status " /tmp/rig-make.txt | cut -c1-200 ;;
		*) tmake "$target" || fail=1 ;;
		esac
		if [ "$fail" != 0 ]; then
			echo "the last lines of the failed target:"
			tail -n 60 /tmp/rig-make.txt 2>/dev/null | cut -c1-200
			break
		fi
		case $target in
		fetch)
			echo "files in the distribution directory, and in cargo/:"
			ls -l /usr/ports/distfiles /usr/ports/distfiles/cargo ;;
		package)
			ls -l $PKGS/vt012-helperd-0.1.0.tgz ;;
		esac
	done
	if [ "$fail" = 0 ]; then
		step checks
		su tester -c "cd $PORT && /usr/ports/infrastructure/bin/portcheck"
		echo "portcheck: status $?"
		tmake port-lib-depends-check
		echo "files of the package:"
		tar -tzvf $PKGS/vt012-helperd-0.1.0.tgz | sed 's/^/  | /'
		echo "libraries of the programs (ldd):"
		ldd $WRK/build-*/target/release/vt012-helperd $WRK/build-*/target/release/vt012-client 2>&1 | sed 's/^/  | /'
		step flavor-trial
		su tester -c "cd $PORT && env FLAVOR=trial make 'SITES.cargo=$CRATES' package" >/tmp/rig-trial.txt 2>&1
		st=$?
		echo "env FLAVOR=trial make package as tester: status $st"
		grep -E "^(warning|error)|^ +--> |features|Finished" /tmp/rig-trial.txt | cut -c1-200
		[ "$st" = 0 ] || { fail=1; tail -n 40 /tmp/rig-trial.txt; }
		ls -l $PKGS/
	fi
else
	# Row H-1: a line of unsafe code outside the platform library. The sources
	# are extracted by the framework; the line is appended as the build account;
	# the build must refuse it.
	step extract
	tmake extract || fail=1
	step trial-unsafe
	src=$WRK/vt012-helperd-0.1.0/vt012-helperd/src
	su -s /bin/sh _pbuild -c "printf '\npub fn trial_unsafe() { unsafe { std::hint::unreachable_unchecked() } }\n' >>$src/grammar.rs"
	echo "the line added to vt012-helperd/src/grammar.rs:"; tail -n 1 $src/grammar.rs
	tmake build >/tmp/rig-make.txt 2>&1
	echo "the build with the added line: status $? (a status other than 0 is the refusal)"
	grep -E -A8 "^error" /tmp/rig-make.txt | head -n 30 | cut -c1-200
fi
step end

out=$(mktemp -d /tmp/out.XXXXXXXX)
for p in vt012-helperd-0.1.0.tgz vt012-helperd-0.1.0-trial.tgz; do
	[ -f $PKGS/$p ] && cp $PKGS/$p $out/
done
echo "$fail" >$out/status
disks=$(sysctl -n hw.disknames | tr ',' '\n' | sed 's/:.*//' | grep -v '^sd0$')
dev=/dev/r${disks}c
for f in $out/*; do echo "RIGFILE out $(sha256 -q $f) $(basename $f)"; done
(cd $out && tar -cf $dev -- *) && echo "archive written to $dev"
echo "=== guest-port end $fail"
