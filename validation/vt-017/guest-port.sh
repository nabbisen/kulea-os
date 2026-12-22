#!/bin/sh
# VT-017, B-2 to B-4: one build of the port of the prototype in the build host.
# Runs as root in the guest; 50-build.py delivers it with
#   /tmp/rig-mode        build, or unsafe (B-3)
#   /tmp/rig-port.tar    the port directory vt017-proto/
# and starts it (design rule 1 of H-001-04).
#
# The configuration is that of the run "privsep" of VT-032, step 3: the
# framework with privilege separation (PORTS_PRIVSEP in /etc/mk.conf, the rules
# of doas.conf(5) of bsd.port.mk(5), one rule for each of the two package tools
# that the framework runs as root), SITE_OPENBSD empty so that a file comes from
# the service of the rig only, and the release rules of pf(4), which block the
# TCP and UDP traffic of the build account. Root changes the configuration and
# runs "make fix-permissions"; every target of the build is run by the account
# tester through su(1); the framework changes to the fetch and build accounts.
# The crates come from the service of the rig: SITES.cargo is given on the
# command line, because the module devel/cargo sets it after /etc/mk.conf.
#
# Output goes to the serial port, between "=== guest-port begin" and
# "=== guest-port end STATUS". A line "RIGSTEP NAME SECONDS" marks the start of
# each step with the time of the guest. The package and the notes of the run
# go to the second disk at the end.

exec >/dev/cua00 2>&1
echo "=== guest-port begin"
MODE=$(cat /tmp/rig-mode 2>/dev/null)
PORT=/usr/ports/mystuff/x11/vt017-proto
WRK=/usr/ports/pobj/vt017-proto-0.1.0
PKG=/usr/ports/packages/amd64/all/vt017-proto-0.1.0.tgz
CRATES=http://10.0.2.100/vt-017/crates-io/
case $MODE in
build | unsafe | staff) echo "mode: $MODE" ;;
*) echo "unknown mode"; echo "=== guest-port end 2"; exit 2 ;;
esac

step() {
	echo "RIGSTEP $1 $(date -u +%s)"
	echo "--- $1"
}

# make TARGET... as tester in the port directory; prints the status.
tmake() {
	su tester -c "cd $PORT && make 'SITES.cargo=$CRATES' $*"
	st=$?
	echo "make $* as tester: status $st"
	return $st
}

disk() {
	df -k /usr /usr/obj /usr/local /tmp | sed 's/^/  | /'
}

step versions
echo "uname: $(uname -srm)"
rustc --version
cargo --version
pkg_info | grep -E '^(gtk\+4|rust|cargo|cargo-generate-vendor|pkgconf|glib2)-'
pkg-config --modversion gtk4 2>&1
echo "kernel limits of the class of tester and of pbuild:"
su tester -c 'ulimit -d; ulimit -n'
su -c pbuild tester -c 'ulimit -d; ulimit -n'

step setup
mkdir -p /usr/ports/mystuff/x11
tar -xf /tmp/rig-port.tar -C /usr/ports/mystuff/x11 || { echo "=== guest-port end 1"; exit 1; }
if [ "$MODE" = staff ]; then
	# H-003-05 14.4 item 4: the build of the program as tester in the class
	# staff as it is. No privilege separation, so that "make build" of the
	# port runs as tester with the command and the environment of the module;
	# tester owns the directories that the framework writes.
	printf '%s\n' "PROGRESS_METER=No" "SITE_OPENBSD=" >/etc/mk.conf
	for d in distfiles pobj packages plist; do mkdir -p /usr/ports/$d; chown -R tester /usr/ports/$d; done
else
printf '%s\n' "PORTS_PRIVSEP=Yes" "PROGRESS_METER=No" "SITE_OPENBSD=" >/etc/mk.conf
cat >/etc/doas.conf <<-'EOF'
permit nopass keepenv tester as _pbuild
permit nopass keepenv tester as _pfetch
permit nopass setenv { TRUSTED_PKG_PATH } tester as root cmd /usr/sbin/pkg_add
permit nopass tester as root cmd /usr/sbin/pkg_delete
EOF
(cd $PORT && make fix-permissions) || { echo "=== guest-port end 1"; exit 1; }
fi
echo "what the framework reports, as tester:"
su tester -c "cd $PORT && make show='PORTS_PRIVSEP FETCH_USER BUILD_USER DISTDIR WRKOBJDIR PACKAGE_REPOSITORY MODCARGO_TARGET_DIR'"
echo "SHA-256 of /etc/pf.conf: $(sha256 -q /etc/pf.conf)"
echo "pf: $(pfctl -s info 2>&1 | head -n 1)"
echo "the loaded rules (pfctl -s rules):"
pfctl -s rules 2>&1 | sed 's/^/  | /'
echo "counters of the rules before the build (pfctl -vvs rules):"
pfctl -vvs rules 2>&1 | sed 's/^/  | /'
echo "free space:"
disk
echo "packages of the build host, by name ($(ls /var/db/pkg | wc -l | tr -d ' ')):"
ls /var/db/pkg | sort | sed 's/^/  | /'

fail=0
if [ "$MODE" = build ]; then
	for target in fetch checksum extract build test fake package; do
		step "$target"
		if [ "$target" = build ]; then
			# the data size of every rustc process, read every 2 s (the same
			# way as in the cargo check runs of guest-dev.sh)
			: >/tmp/rig-sample.txt
			( while :; do ps -axww -o pid,vsz,dsiz,rss,args | sed -n 's/^ *\([0-9]*\) *\([0-9]*\) *\([0-9]*\) *\([0-9]*\) .*--crate-name \([a-z0-9_-]*\) .*/\1 \2 \3 \4 \5/p' >>/tmp/rig-sample.txt; sleep 2; done ) &
			sampler=$!
			tmake build || fail=1
			kill $sampler 2>/dev/null; wait $sampler 2>/dev/null
			echo "samples of rustc processes: $(wc -l </tmp/rig-sample.txt | tr -d ' ') (pid, vsz KB, data size KB, rss KB, crate); the highest data size of each crate, the six highest:"
			sort -k3,3nr /tmp/rig-sample.txt | awk '!seen[$5]++' | head -n 6 | sed 's/^/  | /'
			[ "$fail" = 0 ] || break
		else
			tmake "$target" || { fail=1; break; }
		fi
		case $target in
		fetch)
			echo "files in the distribution directory: $(ls /usr/ports/distfiles | wc -l | tr -d ' '); crates: $(ls /usr/ports/distfiles/cargo | wc -l | tr -d ' ')"
			ls -l /usr/ports/distfiles | head -n 20 ;;
		extract)
			echo "owners in $WRK (count, owner:group):"
			find $WRK -exec stat -f '%Su:%Sg' {} + | sort | uniq -c ;;
		build)
			disk
			echo "crates compiled (lines 'Compiling' of the build log are above); the program:"
			ls -l $WRK/build-*/target/release/vt017-proto 2>/dev/null || ls -l $WRK/*/target/release/vt017-proto ;;
		package)
			ls -l $PKG
			echo "owner of the package file: $(stat -f '%Su:%Sg' $PKG)" ;;
		esac
	done
	if [ "$fail" = 0 ]; then
		step checks
		su tester -c "cd $PORT && /usr/ports/infrastructure/bin/portcheck"
		echo "portcheck: status $?"
		tmake port-lib-depends-check
		tmake lib-depends-check
		echo "files of the package:"
		tar -tzvf $PKG | sed 's/^/  | /'
		echo "packing list in the package (+CONTENTS):"
		rm -rf /tmp/rig-pkg; mkdir -m 700 /tmp/rig-pkg
		tar -xzf $PKG -C /tmp/rig-pkg +CONTENTS
		sed 's/^/  | /' /tmp/rig-pkg/+CONTENTS
		echo "libraries of the program (ldd):"
		ldd $WRK/build-*/target/release/vt017-proto 2>&1 | sed 's/^/  | /'
	fi
elif [ "$MODE" = staff ]; then
	echo "the login class of tester: $(userinfo tester | grep '^class')"
	echo "limits of tester (data size in KB, soft and hard): $(su tester -c 'ulimit -d; ulimit -Hd' | tr '\n' ' ')"
	for target in fetch checksum extract configure; do
		step "$target"
		tmake "$target" || { fail=1; break; }
	done
	echo "the command of the target build (make -n build):"
	su tester -c "cd $PORT && make -n build" | tr -s ' \t' ' ' | grep -E 'cargo|CARGO|RUSTFLAGS' | cut -c1-900 | head -n 5 | sed 's/^/  | /'
	step build
	: >/tmp/rig-sample.txt
	( while :; do ps -axww -o pid,vsz,dsiz,rss,args | sed -n 's/^ *\([0-9]*\) *\([0-9]*\) *\([0-9]*\) *\([0-9]*\) .*--crate-name \([a-z0-9_-]*\) .*/\1 \2 \3 \4 \5/p' >>/tmp/rig-sample.txt; sleep 2; done ) &
	sampler=$!
	tmake build >/tmp/rig-build.txt 2>&1
	st=$?
	kill $sampler 2>/dev/null; wait $sampler 2>/dev/null
	echo "make build as tester in the class staff: status $st"
	echo "lines of the output that name an error or memory:"
	grep -n -i -E 'error|memory|alloc|SIG|Compiling gtk4 |make: |\*\*\*' /tmp/rig-build.txt | cut -c1-300 | head -n 40 | sed 's/^/  | /'
	echo "the last lines of the output:"
	tail -n 25 /tmp/rig-build.txt | cut -c1-300 | sed 's/^/  | /'
	echo "the highest data size of each crate, the six highest (pid, vsz KB, data size KB, rss KB, crate):"
	sort -k3,3nr /tmp/rig-sample.txt | awk '!seen[$5]++' | head -n 6 | sed 's/^/  | /'
else
	# B-3: a line of unsafe code that a trial adds. The sources are extracted by
	# the framework; the line is appended as the build account; the build must
	# refuse it.
	step extract
	tmake extract || fail=1
	step trial-unsafe
	src=$(ls -d $WRK/vt017-proto-0.1.0)
	echo "the declaration in the source: $(grep -n 'forbid(unsafe_code)' $src/src/main.rs)"
	su -s /bin/sh _pbuild -c "printf '\nfn trial_unsafe() { unsafe { std::hint::unreachable_unchecked() } }\n' >>$src/src/ui.rs"
	echo "the line added to src/ui.rs:"; tail -n 2 $src/src/ui.rs
	tmake build
	echo "the build with the added line: status $? (a status other than 0 is the refusal)"
fi

step packet-filter
echo "counters of the rules after the build (pfctl -vvs rules):"
pfctl -vvs rules 2>&1 | sed 's/^/  | /'
echo "pf state counters (pfctl -s info):"
pfctl -s info 2>&1 | sed -n '1,/^$/p' | sed 's/^/  | /'
echo "the log of pf (tcpdump -n -e -ttt -r /var/log/pflog), lines: $(tcpdump -n -e -ttt -r /var/log/pflog 2>&1 | grep -c .)"
tcpdump -n -e -ttt -r /var/log/pflog 2>&1 | head -n 20 | sed 's/^/  | /'
echo "free space at the end:"
disk
step end

out=$(mktemp -d /tmp/out.XXXXXXXX)
[ -f $PKG ] && cp $PKG $out/vt017-proto-0.1.0.tgz
echo "$fail" >$out/status
disks=$(sysctl -n hw.disknames | tr ',' '\n' | sed 's/:.*//' | grep -v '^sd0$')
dev=/dev/r${disks}c
for f in $out/*; do echo "RIGFILE out $(sha256 -q $f) $(basename $f)"; done
(cd $out && tar -cf $dev -- *) && echo "archive written to $dev"
echo "=== guest-port end $fail"
