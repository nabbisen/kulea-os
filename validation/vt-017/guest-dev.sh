#!/bin/sh
# VT-017: development builds of the prototype with cargo in the guest "vt017-d"
# (a copy of the build host whose disk keeps what a stage writes). These builds
# find the errors of the source; they are not row B-2, which builds the package
# through the ports framework. Runs as root in the guest; 25-dev.py delivers it
# with
#   /tmp/rig-mode        check, test, or trial
#   /tmp/rig-source.tar  the files of source/ (Cargo.toml, Cargo.lock, src/)
#   /tmp/rig-crates.txt  name, version, SHA-256 in base64 of each crate of the lock file
# The crates are retrieved from the service of the rig and compared with the
# checksums once (the file /home/tester/dev/.ready records it), and put in a
# directory of crates as the module devel/cargo does. cargo runs offline as
# tester. Output goes to the serial port, between "=== guest-dev begin" and
# "=== guest-dev end STATUS".

exec >/dev/cua00 2>&1
echo "=== guest-dev begin"
MODE=$(cat /tmp/rig-mode)
W=/home/tester/dev
URL=http://10.0.2.100/vt-017/crates
if [ "$MODE" = x ]; then
	# B-5: which means of a display without a screen the build host has.
	echo "mode: x"
	echo "X programs in /usr/X11R6/bin:"; ls /usr/X11R6/bin | grep -E '^X' | sed 's/^/  | /'
	echo "Xvfb, Xephyr, Xnest, Xorg: $(ls /usr/X11R6/bin/Xvfb /usr/X11R6/bin/Xephyr /usr/X11R6/bin/Xnest /usr/X11R6/bin/Xorg 2>&1 | tr '\n' ' ')"
	echo "sets of X: $(ls /var/db/sets 2>/dev/null | tr '\n' ' ')"
	echo "packages with xvfb, xserver, atspi, at-spi: $(pkg_info | grep -E -i 'xvfb|xserver|at-spi|atspi' | tr '\n' ';')"
	echo "gtk4 backends: $(ls /usr/local/lib/gtk-4.0 2>&1 | tr '\n' ' ')"
	pkg-config --variable=targets gtk4
	echo "=== guest-dev end 0"
	exit 0
fi
case $MODE in
limits) CMD=":" ;;
check) CMD="cargo check --offline --locked --color never" ;;
test) CMD="cargo test --offline --locked --color never" ;;
trial) CMD="cargo build --offline --locked --release --features trial --color never" ;;
inspect) CMD="cargo build --offline --locked --release --features inspect --color never" ;;
*) echo "unknown mode"; echo "=== guest-dev end 2"; exit 2 ;;
esac
echo "mode: $MODE"
mkdir -p "$W/crates" "$W/src-archives" "$W/home" "$W/.cargo" "$W/target" || exit 1
if [ ! -f "$W/.ready" ]; then
	bad=0
	n=0
	while read -r name version sum; do
		file=$name-$version.tar.gz
		ftp -Vo "$W/src-archives/$file" "$URL/$file" >/dev/null 2>&1 || { echo "not retrieved: $file"; bad=$((bad+1)); continue; }
		got=$(sha256 -b "$W/src-archives/$file" | sed 's/.*= //')
		[ "$got" = "$sum" ] || { echo "checksum differs: $file"; bad=$((bad+1)); continue; }
		tar -xzf "$W/src-archives/$file" -C "$W/crates" &&
		    cargo-generate-vendor -e "$W/src-archives/$file" "$W/crates/$name-$version" >/dev/null 2>&1 ||
		    { echo "no metadata: $file"; bad=$((bad+1)); continue; }
		n=$((n+1))
	done </tmp/rig-crates.txt
	echo "crates retrieved, checked, and put in the directory: $n; failed: $bad"
	[ "$bad" -eq 0 ] || { echo "=== guest-dev end 1"; exit 1; }
	cat >"$W/.cargo/config.toml" <<EOF
[net]
offline = true
[source.modcargo]
directory = '$W/crates'
[source.crates-io]
replace-with = 'modcargo'
EOF
	touch "$W/.ready"
fi
rm -rf "$W/prototype"
mkdir -p "$W/prototype"
tar -xf /tmp/rig-source.tar -C "$W/prototype" || { echo "=== guest-dev end 1"; exit 1; }
# The archive gives every file the time 0; cargo compares the times of the files
# with those of its last build, so the files get the time of now.
find "$W/prototype" -type f -exec touch {} +
chown -R tester "$W"
if [ "$MODE" = limits ]; then
	# Row B-2, the data size: the same compilation (cargo check, the default
	# profile dev, which writes debug information) in four ways, each in a target
	# directory of its own. (a) as tester, in the class staff, as it is; (a2) the
	# same without debug information; (b) as tester after ulimit -d with a number;
	# (c) in the class pbuild. The data size of every rustc process is read every
	# 2 seconds, with the crate it compiles.
	echo "login.conf of the release, the stanzas of the classes:"
	for c in staff pbuild; do awk -v c="$c" '$0 ~ "^" c ":" {p=1} p {print "  | " $0} p && !/\\$/ {p=0}' /etc/login.conf; done
	trial() {
		label=$1; shift
		rm -rf "$W/limits-$label"
		: >"$W/sample-$label.txt"
		( while :; do ps -axww -o pid,vsz,dsiz,rss,args | sed -n 's/^ *\([0-9]*\) *\([0-9]*\) *\([0-9]*\) *\([0-9]*\) .*--crate-name \([a-z0-9_-]*\) .*/\1 \2 \3 \4 \5/p' >>"$W/sample-$label.txt"; sleep 2; done ) &
		sampler=$!
		echo "--- $label: start $(date -u +%s)"
		"$@"
		echo "--- $label: end $(date -u +%s)"
		kill $sampler 2>/dev/null; wait $sampler 2>/dev/null
		echo "samples of rustc processes: $(wc -l <"$W/sample-$label.txt" | tr -d ' ') (pid, vsz KB, data size KB, rss KB, crate)"
		echo "the highest data size per crate (the 6 highest, KB):"
		sort -k3,3nr "$W/sample-$label.txt" | awk '!seen[$5]++' | head -n 6 | sed 's/^/  | /'
	}
	CARGO="CARGO_HOME=$W/home"
	run_a() { su tester -c "cd $W/prototype && ulimit -Sd; ulimit -Hd; $CARGO CARGO_TARGET_DIR=$W/limits-a cargo check --offline --locked --color never 2>&1 | tail -n 12"; }
	run_a2() { su tester -c "cd $W/prototype && ulimit -Sd; ulimit -Hd; $CARGO CARGO_PROFILE_DEV_DEBUG=0 CARGO_TARGET_DIR=$W/limits-a2 cargo check --offline --locked --color never 2>&1 | tail -n 12"; }
	run_b() { su tester -c "cd $W/prototype && ulimit -d 16777216; ulimit -Sd; ulimit -Hd; $CARGO CARGO_TARGET_DIR=$W/limits-b cargo check --offline --locked --color never 2>&1 | tail -n 12"; }
	run_c() { su -c pbuild tester -c "cd $W/prototype && ulimit -Sd; ulimit -Hd; $CARGO CARGO_TARGET_DIR=$W/limits-c cargo check --offline --locked --color never 2>&1 | tail -n 12"; }
	trial a run_a
	trial a2 run_a2
	trial b run_b
	trial c run_c
	echo "=== guest-dev end 0"
	exit 0
fi
case $MODE in
limits) CMD=":" ;;
check) CMD="cargo check --offline --locked --color never" ;;
test) CMD="cargo test --offline --locked --color never" ;;
trial) CMD="cargo build --offline --locked --release --features trial --color never" ;;
inspect) CMD="cargo build --offline --locked --release --features inspect --color never" ;;
*) echo "unknown mode"; echo "=== guest-dev end 2"; exit 2 ;;
esac
echo "mode: $MODE"
mkdir -p "$W/crates" "$W/src-archives" "$W/home" "$W/.cargo" "$W/target" || exit 1
if [ ! -f "$W/.ready" ]; then
	bad=0
	n=0
	while read -r name version sum; do
		file=$name-$version.tar.gz
		ftp -Vo "$W/src-archives/$file" "$URL/$file" >/dev/null 2>&1 || { echo "not retrieved: $file"; bad=$((bad+1)); continue; }
		got=$(sha256 -b "$W/src-archives/$file" | sed 's/.*= //')
		[ "$got" = "$sum" ] || { echo "checksum differs: $file"; bad=$((bad+1)); continue; }
		tar -xzf "$W/src-archives/$file" -C "$W/crates" &&
		    cargo-generate-vendor -e "$W/src-archives/$file" "$W/crates/$name-$version" >/dev/null 2>&1 ||
		    { echo "no metadata: $file"; bad=$((bad+1)); continue; }
		n=$((n+1))
	done </tmp/rig-crates.txt
	echo "crates retrieved, checked, and put in the directory: $n; failed: $bad"
	[ "$bad" -eq 0 ] || { echo "=== guest-dev end 1"; exit 1; }
	cat >"$W/.cargo/config.toml" <<EOF
[net]
offline = true
[source.modcargo]
directory = '$W/crates'
[source.crates-io]
replace-with = 'modcargo'
EOF
	touch "$W/.ready"
fi
rm -rf "$W/prototype"
mkdir -p "$W/prototype"
tar -xf /tmp/rig-source.tar -C "$W/prototype" || { echo "=== guest-dev end 1"; exit 1; }
# The archive gives every file the time 0; cargo compares the times of the files
# with those of its last build, so the files get the time of now.
find "$W/prototype" -type f -exec touch {} +
chown -R tester "$W"
if [ "$MODE" = limits ]; then
	# Row B-2, the data size: the same compilation (cargo check, the default
	# profile dev, which writes debug information) in four ways, each in a target
	# directory of its own. (a) as tester, in the class staff, as it is; (a2) the
	# same without debug information; (b) as tester after ulimit -d with a number;
	# (c) in the class pbuild. The data size of every rustc process is read every
	# 2 seconds, with the crate it compiles.
	echo "login.conf of the release, the stanzas of the classes:"
	for c in staff pbuild; do awk -v c="$c" '$0 ~ "^" c ":" {p=1} p {print "  | " $0} p && !/\\$/ {p=0}' /etc/login.conf; done
	trial() {
		label=$1; shift
		rm -rf "$W/limits-$label"
		: >"$W/sample-$label.txt"
		( while :; do ps -axww -o pid,vsz,dsiz,rss,args | sed -n 's/^ *\([0-9]*\) *\([0-9]*\) *\([0-9]*\) *\([0-9]*\) .*--crate-name \([a-z0-9_-]*\) .*/\1 \2 \3 \4 \5/p' >>"$W/sample-$label.txt"; sleep 2; done ) &
		sampler=$!
		echo "--- $label: start $(date -u +%s)"
		"$@"
		echo "--- $label: end $(date -u +%s)"
		kill $sampler 2>/dev/null; wait $sampler 2>/dev/null
		echo "samples of rustc processes: $(wc -l <"$W/sample-$label.txt" | tr -d ' ') (pid, vsz KB, data size KB, rss KB, crate)"
		echo "the highest data size per crate (the 6 highest, KB):"
		sort -k3,3nr "$W/sample-$label.txt" | awk '!seen[$5]++' | head -n 6 | sed 's/^/  | /'
	}
	CARGO="CARGO_PROFILE_DEV_DEBUG=0 CARGO_HOME=$W/home"
	run_a() { su tester -c "cd $W/prototype && ulimit -Sd; ulimit -Hd; $CARGO CARGO_TARGET_DIR=$W/limits-a cargo check --offline --locked --color never 2>&1 | tail -n 12"; }
	run_b() { su tester -c "cd $W/prototype && ulimit -d 16777216; ulimit -Sd; ulimit -Hd; $CARGO CARGO_TARGET_DIR=$W/limits-b cargo check --offline --locked --color never 2>&1 | tail -n 12"; }
	run_c() { su -c pbuild tester -c "cd $W/prototype && ulimit -Sd; ulimit -Hd; $CARGO CARGO_TARGET_DIR=$W/limits-c cargo check --offline --locked --color never 2>&1 | tail -n 12"; }
	trial a run_a
	trial b run_b
	trial c run_c
	echo "=== guest-dev end 0"
	exit 0
fi
echo "start $(date -u +%s)"
rm -f "$W/status"
# The build runs in the class pbuild of the ports framework (datasize-cur 16G),
# not in the class of tester (staff, datasize-cur 1536M): the compilation of the
# crate gtk4 does not pass in staff (mode limits shows it, with the run that
# passes), and without debug information.
su -c pbuild tester -c "cd $W/prototype && CARGO_PROFILE_DEV_DEBUG=0 CARGO_PROFILE_TEST_DEBUG=0 CARGO_PROFILE_RELEASE_OPT_LEVEL=2 CARGO_PROFILE_RELEASE_DEBUG=0 CARGO_PROFILE_RELEASE_CODEGEN_UNITS=4 CARGO_HOME=$W/home CARGO_TARGET_DIR=$W/target $CMD; echo \$? >$W/status" 2>&1 | tail -n 120
echo "end $(date -u +%s)"
status=$(cat "$W/status" 2>/dev/null || echo 99)
echo "cargo status: $status"
if [ "$MODE" = inspect ] && [ "$status" = 0 ]; then
	# B-5: the means. Xvfb is the X server of the base system without a
	# screen. The program reads its widget tree and writes it to the output.
	BIN=$W/target/release/vt017-proto
	ls -l "$BIN"
	su tester -c "mkdir -p $W/data $W/run"
	su tester -c "Xvfb :7 -screen 0 1366x768x24 -nolisten tcp >$W/xvfb.log 2>&1 &"
	sleep 5
	echo "Xvfb: $(pgrep -l Xvfb | tr '\n' ' ')"
	for variant in "inspect 100 420 100" "inspect 200 420 100" "inspect 200 420 140" "inspect 200 1366 140" "control 100 300 100"; do
		echo "=== $variant"
		RAWENV=; [ "$variant" = "inspect 100 420 100" ] && RAWENV=VT017_RAW=1
		su -c pbuild tester -c "cd $W/run && $RAWENV DISPLAY=:7 HOME=$W/run XDG_DATA_HOME=$W/data GTK_A11Y=none GSK_RENDERER=cairo timeout 60 $BIN $variant 2>&1"
		echo "status of the program: $?"
	done
	cat "$W/xvfb.log" | head -n 20
	pkill Xvfb
fi
if { [ "$MODE" = trial ] || [ "$MODE" = inspect ]; } && [ "$status" = 0 ]; then
	# The program of the trials of S-1 to S-5 (the build of the feature trial)
	# and that of level 2 (the feature inspect, run in the session for the rows
	# V) go to the host on the second disk; neither is ever a package.
	out=$(mktemp -d /tmp/out.XXXXXXXX)
	cp "$W/target/release/vt017-proto" "$out/vt017-proto-$MODE"
	disks=$(sysctl -n hw.disknames | tr ',' '\n' | sed 's/:.*//' | grep -v '^sd0$')
	dev=/dev/r${disks}c
	echo "RIGFILE out $(sha256 -q "$out/vt017-proto-$MODE") vt017-proto-$MODE"
	(cd "$out" && tar -cf "$dev" -- *) && echo "archive written to $dev"
fi
echo "=== guest-dev end $status"
