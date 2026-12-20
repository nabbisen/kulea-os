#!/bin/sh
# VT-017, WP-1: the lock file of the prototype, made offline in the build host.
# Runs as root in the guest; 20-lock.py delivers it with
#   /tmp/rig-source.tar   Cargo.toml and src/main.rs of the prototype
#   /tmp/rig-crates.txt   one line for each candidate crate: name, version, SHA-256 in
#                         base64 (the value of the distinfo file of the release tree)
# and starts it. The crates are retrieved from the service of the rig, each
# compared with the checksum of its line, and put in a directory of crates as
# the module devel/cargo does it (cargo-generate-vendor -e). cargo then makes
# Cargo.lock without a network: the source "crates-io" is replaced by that
# directory, and the setting net.offline is on. A crate that the directory
# lacks makes cargo fail and names it. This is not a build.
#
# Output goes to the serial port, between "=== guest-lock begin" and
# "=== guest-lock end STATUS". The lock file is printed between two marker
# lines, with its SHA-256.

exec >/dev/cua00 2>&1
echo "=== guest-lock begin"
W=/home/tester/lock
URL=http://10.0.2.100/vt-017/crates
rm -rf "$W"
mkdir -p "$W/crates" "$W/src-archives" "$W/prototype" "$W/home" "$W/.cargo" || exit 1
chown -R tester "$W"
cd "$W/prototype" && tar -xf /tmp/rig-source.tar || { echo "=== guest-lock end 1"; exit 1; }
echo "--- tool versions"
cargo --version; rustc --version; cargo-generate-vendor --version 2>&1 | head -1
echo "--- crates"
bad=0
n=0
while read -r name version sum; do
	file=$name-$version.tar.gz
	ftp -Vo "$W/src-archives/$file" "$URL/$file" >/dev/null 2>&1 || { echo "not retrieved: $file"; bad=$((bad+1)); continue; }
	got=$(sha256 -b "$W/src-archives/$file" | sed 's/.*= //')
	if [ "$got" != "$sum" ]; then echo "checksum differs: $file"; bad=$((bad+1)); continue; fi
	tar -xzf "$W/src-archives/$file" -C "$W/crates" &&
	    cargo-generate-vendor -e "$W/src-archives/$file" "$W/crates/$name-$version" >/dev/null 2>&1 ||
	    { echo "no metadata: $file"; bad=$((bad+1)); continue; }
	n=$((n+1))
done </tmp/rig-crates.txt
echo "crates retrieved, checked, and put in the directory: $n; failed: $bad"
[ "$bad" -eq 0 ] || { echo "=== guest-lock end 1"; exit 1; }
# as the module does it: the file is in .cargo of the directory above the sources
cat >"$W/.cargo/config.toml" <<EOF
[net]
offline = true
[source.modcargo]
directory = '$W/crates'
[source.crates-io]
replace-with = 'modcargo'
EOF
chown -R tester "$W"
echo "--- cargo generate-lockfile (as tester, offline)"
su tester -c "cd $W/prototype && CARGO_HOME=$W/home cargo generate-lockfile --offline"
status=$?
echo "cargo generate-lockfile: status $status"
if [ "$status" -eq 0 ]; then
	echo "--- Cargo.lock sha256 $(sha256 -q $W/prototype/Cargo.lock)"
	echo "--- Cargo.lock begin"
	cat "$W/prototype/Cargo.lock"
	echo "--- Cargo.lock end"
	echo "--- cargo tree (unique crates, with the features that the lock file settles)"
	su tester -c "cd $W/prototype && CARGO_HOME=$W/home cargo tree --offline --locked --target all --prefix none -e normal,build" 2>&1 | sort -u | head -150
fi
echo "=== guest-lock end $status"
