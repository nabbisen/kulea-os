#!/bin/sh
# VT-032, step 2, review R-3: does pkg_add(1) refuse a changed package, and
# which check refuses it? A job of root alone (no test of the session user),
# run by the agent (agent.sh) after the host has compared the checksums of
# all files of the job. The guest runs with "snapshot": nothing of this stays.
#
# usage: sh job.sh DIR DEVICE
#   DIR/package   the name of the package, for example py3-atspi. No other
#                 package of the guest may depend on it, so that
#                 pkg_delete(1) can remove it.
#   DIR/plan      the steps, one on each line, carried out in order:
#                   delete        pkg_delete -I PACKAGE
#                   signify KIND  retrieve rig/KIND/FILE and pass it through
#                                 the command that pkg_add uses
#                                 (PackageRepository.pm, signify_pipe):
#                                 signify -zV -t pkg -x FILE, output discarded
#                   add KIND      PKG_PATH=http://10.0.2.100/rig/KIND/
#                                 pkg_add -I -v PACKAGE
#                 KIND is a directory that 83-tamper.py offers, with one
#                 package file and a listing: body (a byte changed at three
#                 quarters of the file), header (a byte changed in the signed
#                 list of the gzip header), genuine (unchanged).
#
# After each step the job reports whether PACKAGE or partial-PACKAGE is
# installed (pkg_info -e). The output goes to the serial port and to
# tamper.txt, which leaves the guest on the second disk.

set -u
dir=$1
device=$2
URL=http://10.0.2.100/rig

echo "=== job begin"
package=$(cat "$dir/package")
case $package in
*[!a-z0-9_-]* | '') echo "not a package name"; echo "=== job end 1"; exit 1 ;;
esac
out=$(mktemp -d /tmp/out.XXXXXXXX)

state() {
	p=$(pkg_info -q -e "$package-*" >/dev/null 2>&1 && echo installed || echo "not installed")
	q=$(pkg_info -q -e "partial-$package-*" >/dev/null 2>&1 && echo present || echo "not present")
	echo "$package: $p; partial-$package: $q"
}

{
	echo "package: $package"
	echo "--- state before: $(state)"
	while read -r step kind; do
		case $kind in
		'' | body | header | genuine) ;;
		*) echo "unknown kind: $kind"; continue ;;
		esac
		case $step in
		delete)
			echo "--- pkg_delete -I $package"
			pkg_delete -I "$package" 2>&1
			echo "status $?"
			;;
		signify)
			file=$(ftp -V -o - "$URL/$kind/" 2>/dev/null |
			    sed -n 's/.*href="\([^"]*\.tgz\)".*/\1/p' | head -1)
			case $file in
			"$package"-[0-9]*.tgz) ;;
			*) echo "--- signify $kind: no package file in the listing"; continue ;;
			esac
			ftp -V -o "/tmp/$kind-$file" "$URL/$kind/$file"
			echo "--- signify -zV -t pkg -x $kind/$file >/dev/null"
			signify -zV -t pkg -x "/tmp/$kind-$file" >/dev/null 2>"/tmp/$kind.err"
			echo "status $?"
			cat "/tmp/$kind.err"
			;;
		add)
			echo "--- PKG_PATH=$URL/$kind/ pkg_add -I -v $package"
			PKG_PATH=$URL/$kind/ pkg_add -I -v "$package" 2>&1
			echo "status $?"
			;;
		*)
			echo "unknown step: $step"
			continue
			;;
		esac
		echo "--- state after $step${kind:+ $kind}: $(state)"
	done <"$dir/plan"
} >"$out/tamper.txt" 2>&1
cat "$out/tamper.txt"

for f in "$out"/*; do
	echo "RIGFILE out $(sha256 -q "$f") $(basename "$f")"
done
(cd "$out" && tar -cf "$device" -- *) || { echo "=== job end 1"; exit 1; }
echo "=== job end 0"
