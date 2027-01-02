#!/bin/sh
# VT-033 (H-006-02): prototype of the assembly of a kulea OS installation
# image. It assembles a TEST image from test content. It is not the Media
# builder of the product. It runs as root on OpenBSD 8.0 with the tools of the
# base system.
#
# usage: sh assemble.sh prepare  SPEC INPUTS WORK
#        sh assemble.sh assemble SPEC INPUTS WORK
#        sh assemble.sh check    SPEC IMAGE
#        sh assemble.sh kernel   SPEC FILE
#
# prepare   verifies every input, checks the package set against the media
#           specification, and makes the project content and the checksum list
#           of it (WORK/content.list), which the holder of the media key signs.
# assemble  needs that signed list as WORK/content.list.sig and the
#           specification of prepare. It verifies the signed list and every
#           input again before it reads them, makes the image, reads the
#           finished image again, checks it, and only then gives the file the
#           name of the specification.
# check     makes the checks on an image file, whatever its name, and names
#           nothing. The image is mounted read-only.
# kernel    prints the version string of a kernel file without starting it and
#           says whether the rule of KOS-OPS-01, section 3.5, accepts it.
#
# INPUTS holds: release/ (the release directory), packages/ (official
# packages), kulea/ (kulea packages), firmware/, content/ (the sources of the
# project content).
#
# Exit status: 0 finished; 1 stopped for another reason; 2 a verification of
# an input failed, the specification is not the one of prepare, or the version
# rule refused a kernel; 3 the package set does not meet the specification;
# 4 a check of the finished image failed; 130 and
# 143 ended by request.
#
# A failed verification stops the program. Nothing changes that.

set -u
umask 022
export LC_ALL=C

# The largest image (NFR-PRF-003), and the start configuration that the
# prototype writes to the environment filesystem.
LIMITMIB=7000
BOOTCONF="set image /bsd.rd"

say() {
	echo "assemble: $*"
}

# step NAME: a step of the program begins. Its time goes to the file STEPS,
# from which durations are read; the output holds no time.
step() {
	say "step: $*"
	date "+%s $*" >>"$STEPS"
}

# fail STATUS TEXT. ("stop" is an alias of the shell of OpenBSD.)
fail() {
	_status=$1
	shift
	say "STOPPED: $*"
	exit "$_status"
}

# The values of one keyword of the specification, one on each line.
spec() {
	awk -v k="$1" '$1 == k { print $2 }' "$SPEC"
}

# one VARIABLE KEYWORD: the value of a keyword that stands exactly once. It is
# not called in a substitution, so that a failure ends the program.
one() {
	_v=$(spec "$2")
	[ "$(echo "$_v" | wc -w | tr -d ' ')" = 1 ] || fail 1 "the specification names \"$2\" not once"
	eval "$1=\$_v"
}

# run STATUS LABEL COMMAND...: the command line and what the command prints go
# to the output. A status other than 0 stops the program with STATUS.
run() {
	_code=$1 _label=$2
	shift 2
	echo "+ $*"
	"$@" 2>&1
	_got=$?
	[ $_got = 0 ] || fail "$_code" "$_label (status $_got)"
}

read_spec() {
	[ -f "$SPEC" ] || fail 1 "no specification $SPEC"
	one REL release
	NN=$(echo "$REL" | tr -d .)
	one ARCH architecture
	one VERSION version
	one NAME image
	one ESP esp-sectors
	one ENVMIB environment-MiB
	one CONTENTMIB content-MiB
	one SERIESPKG series-package-key
	one SERIESMEDIA series-media-key
	one NEXTPKG following-package-key
	one NEXTMEDIA following-media-key
	SETFILES=$(spec set-file)
	# the sectors of the image; the size is judged before any file is made
	TOTAL=$((64 + ESP + (ENVMIB + CONTENTMIB) * 2048))
	[ $TOTAL -le $((LIMITMIB * 2048)) ] ||
		fail 1 "check 9: the sizes of the specification give an image of more than $LIMITMIB MiB"
	BASEKEY=/etc/signify/openbsd-$NN-base.pub
	PKGKEY=/etc/signify/openbsd-$NN-pkg.pub
	FWKEY=/etc/signify/openbsd-$NN-fw.pub
	SETDIR=$REL/$ARCH
	PKGDIR=$REL/packages/$ARCH
	FWDIR=firmware/$REL
}

# The version string of a kernel file, which can be compressed.
version_string() {
	_f=$1
	if gzip -t <"$_f" 2>/dev/null; then
		gzip -dc <"$_f" >"$TMP/kernel" || return 1
		_f=$TMP/kernel
	fi
	what "$_f" | sed -n 's/^[[:space:]]*\(OpenBSD .*\)$/\1/p'
}

# version_rule STATUS FILE: the version string names the release and carries
# no suffix (KOS-OPS-01, section 3.5, rule 3, and section 6.6, check 2).
version_rule() {
	_v=$(version_string "$2") || fail "$1" "no version string could be read from $2"
	[ "$(echo "$_v" | grep -c .)" = 1 ] || fail "$1" "not one version string in $2: $_v"
	case $_v in
	"OpenBSD $REL ("*) say "kernel $2: accepted: $_v" ;;
	*) fail "$1" "the version rule refuses $2: $_v" ;;
	esac
}

# The key that the name of a package requires (KOS-OPS-01, 6.6, check 3).
package_key() {
	case $1 in
	kulea-*) echo "/etc/signify/$SERIESPKG.pub" ;;
	*) echo "$PKGKEY" ;;
	esac
}

# check_packages STATUS FILE...: each package as a signed archive.
check_packages() {
	_code=$1
	shift
	_n=0
	for _f in "$@"; do
		[ -f "$_f" ] || fail "$_code" "no package file $_f"
		_b=$(basename "$_f" .tgz)
		_k=$(package_key "$_b")
		_out=$(signify -Vz -p "$_k" -x "$_f" -m /dev/null 2>&1) || {
			_got=$?
			echo "+ signify -Vz -p $_k -x $_f -m /dev/null"
			echo "$_out"
			fail "$_code" "package $_b does not verify with $(basename "$_k") (status $_got)"
		}
		echo "verified $_b $(basename "$_k" .pub)"
		_n=$((_n + 1))
	done
	say "$_n packages verified"
}

# The one file of a firmware name in the directory $1.
firmware_file() {
	_m=$(cd "$1" && ls "$2"-*.tgz 2>/dev/null)
	[ "$(echo "$_m" | grep -c .)" = 1 ] || return 1
	echo "$_m"
}

# Names that a signed checksum list holds.
listed() {
	sed -n 's/^SHA256 (\(.*\)) = .*/\1/p' "$1"
}

# ---------------------------------------------------------------- prepare

verify_inputs() {
	step "verify the set directory"
	_files=
	for f in $SETFILES; do
		[ "$f" = SHA256.sig ] || _files="$_files $f"
	done
	cd "$INPUTS/release" || fail 1 "no release directory in the inputs"
	# shellcheck disable=SC2086
	run 2 "the set directory does not verify" signify -C -p "$BASEKEY" -x SHA256.sig $_files
	cd / || exit 1
	for f in $SETFILES; do
		[ -f "$INPUTS/release/$f" ] || fail 2 "no file $f in the release directory"
		case $f in
		bsd | bsd.mp | bsd.rd) version_rule 2 "$INPUTS/release/$f" ;;
		esac
	done

	step "verify the official packages"
	echo "+ signify -Vz -p PACKAGE-KEY -x PACKAGE -m /dev/null"
	check_packages 2 "$INPUTS"/packages/*.tgz
	step "verify the kulea packages"
	check_packages 2 "$INPUTS"/kulea/*.tgz

	step "verify the firmware directory"
	FWFILES=
	for n in $(spec firmware); do
		f=$(firmware_file "$INPUTS/firmware" "$n") || fail 3 "not one firmware archive $n"
		FWFILES="$FWFILES $f"
	done
	cd "$INPUTS/firmware" || fail 1 "no firmware directory in the inputs"
	# shellcheck disable=SC2086
	run 2 "the firmware directory does not verify" signify -C -p "$FWKEY" -x SHA256.sig $FWFILES
	cd / || exit 1
}

# The package set against the specification (KOS-OPS-01, 6.4, items 1 and 3):
# every name met by one package, every @depend met inside the set by the
# version matching of the package tools, quirks present.
check_set() {
	step "check the package set against the specification"
	: >"$TMP/names"
	: >"$TMP/depends"
	for f in "$INPUTS"/packages/*.tgz "$INPUTS"/kulea/*.tgz; do
		b=$(basename "$f" .tgz)
		echo "$b" >>"$TMP/names"
		pkg_info -f "$f" >"$TMP/plist" 2>"$TMP/plist.err" ||
			fail 1 "the packing list of $b could not be read: $(cat "$TMP/plist.err")"
		sed -n "s/^@depend /$b /p" "$TMP/plist" >>"$TMP/depends"
	done
	spec package >"$TMP/wanted"
	echo "+ version matching: OpenBSD::PkgSpec of the package tools"
	perl -e '
		use strict;
		use warnings;
		use OpenBSD::PackageName;
		use OpenBSD::PkgSpec;
		sub lines { open(my $h, "<", shift) or die; my @l = <$h>; chomp(@l); return @l; }
		my @names = lines($ARGV[0]);
		my @deps = lines($ARGV[1]);
		my @wanted = lines($ARGV[2]);
		my (%of, %need, @bad, @roots);
		for my $n (@names) {
			my $p = OpenBSD::PackageName->from_string($n);
			my $f = $p->can("flavor_string") ? $p->flavor_string : "";
			push @{$of{$f eq "" ? $p->{stem} : "$p->{stem}--$f"}}, $n;
		}
		for my $w (@wanted) {
			my @m = @{$of{$w} // []};
			if (@m == 1) { push @roots, $m[0]; print "name $w: $m[0]\n"; }
			else { push @bad, "name $w is met by " . scalar(@m) . " packages: @m"; }
		}
		my $edges = 0;
		for my $d (@deps) {
			my ($from, $rest) = split / /, $d, 2;
			my (undef, $pattern, $default) = split /:/, $rest;
			my @m = OpenBSD::PkgSpec->new($pattern)->match_ref(\@names);
			$edges++;
			if (@m) { push @{$need{$from}}, @m; }
			else { push @bad, "$from needs $pattern, which no package of the set meets"; }
		}
		my %seen;
		my @queue = @roots;
		while (@queue) {
			my $n = shift @queue;
			next if $seen{$n}++;
			push @queue, @{$need{$n} // []};
		}
		my @extra = grep { !$seen{$_} } @names;
		push @bad, "quirks is not in the set" unless grep { /^quirks-\d/ } @names;
		print scalar(@names), " packages, ", scalar(@wanted), " names, $edges dependencies\n";
		print "not needed by any name: ", scalar(@extra), " @extra\n";
		print "$_\n" for @bad;
		exit(@bad ? 1 : 0);
	' "$TMP/names" "$TMP/depends" "$TMP/wanted"
	[ $? = 0 ] || fail 3 "the package set does not meet the specification"
	grep '^quirks-' "$TMP/depends"
}

make_content() {
	step "make the project content"
	C=$WORK/content
	rm -rf "$C" "$WORK/site" "$WORK/content.list" "$WORK/content.list.sig"
	mkdir -p "$C/$SETDIR" "$C/$PKGDIR" "$C/kulea" "$WORK/site/etc/signify"

	# the site set: the site script and the public keys of the project
	install -m 755 -o root -g wheel "$INPUTS/content/install.site" "$WORK/site/install.site" ||
		fail 1 "no site script"
	_keys=
	for k in $SERIESPKG $SERIESMEDIA $NEXTPKG $NEXTMEDIA; do
		install -m 644 -o root -g wheel "/etc/signify/$k.pub" "$WORK/site/etc/signify/$k.pub" ||
			fail 1 "no public key $k in /etc/signify"
		_keys="$_keys etc/signify/$k.pub"
	done
	cd "$WORK/site" || exit 1
	# shellcheck disable=SC2086
	run 1 "the site set could not be made" tar -czf "$C/$SETDIR/site$NN.tgz" install.site $_keys
	cd / || exit 1
	tar -tzvf "$C/$SETDIR/site$NN.tgz" | awk '{ print $1, $3 "/" $4, $NF }'

	for f in "$INPUTS"/kulea/*.tgz; do
		install -m 644 "$f" "$C/$PKGDIR/" || fail 1 "could not copy $f"
	done
	for f in release release-notes notice; do
		install -m 644 "$INPUTS/content/$f" "$C/kulea/$f" || fail 1 "no project content $f"
	done
	install -m 644 "$SPEC" "$C/kulea/media.spec" || fail 1 "could not copy the specification"

	step "make the list of inputs"
	{
		echo "# class name size sha256 verified-by"
		for f in $SETFILES; do
			entry set "$INPUTS/release/$f" "openbsd-$NN-base"
		done
		for f in "$INPUTS"/packages/*.tgz; do
			entry package "$f" "openbsd-$NN-pkg"
		done
		for f in "$INPUTS"/kulea/*.tgz; do
			entry kulea-package "$f" "$SERIESPKG"
		done
		entry firmware-list "$INPUTS/firmware/SHA256.sig" "openbsd-$NN-fw"
		for f in $FWFILES; do
			entry firmware "$INPUTS/firmware/$f" "openbsd-$NN-fw"
		done
		for f in install.site release release-notes notice; do
			entry project-content "$INPUTS/content/$f" none
		done
		entry project-content "$C/kulea/media.spec" none
		for k in $SERIESPKG $SERIESMEDIA $NEXTPKG $NEXTMEDIA; do
			# no checksum of a key is written
			echo "public-key $k.pub - - none"
		done
	} >"$C/kulea/inputs"

	cd "$C" || exit 1
	find . -type f | sed 's,^\./,,' | sort | xargs sha256 >"$WORK/content.list" ||
		fail 1 "the checksum list could not be made"
	cd / || exit 1
	say "the checksum list of the project content:"
	listed "$WORK/content.list"
}

entry() {
	echo "$1 $(basename "$2") $(stat -f %z "$2") $(sha256 -q "$2") $3"
}

# ---------------------------------------------------------------- assemble

VND=
cleanup() {
	cd / || return
	[ -n "$MNT" ] || return 0
	for m in content env esp; do
		mount | grep -q " on $MNT/$m " && umount "$MNT/$m"
	done
	[ -n "$VND" ] && vnconfig -u "$VND" && VND=
}

verify_content_list() {
	step "verify the signed checksum list of the project content"
	[ -f "$WORK/content.list.sig" ] || fail 2 "no signed checksum list of the project content"
	cd "$WORK/content" || fail 1 "no project content: run prepare first"
	run 2 "the checksum list of the project content does not verify" \
	    signify -C -p "/etc/signify/$SERIESMEDIA.pub" -x ../content.list.sig
	signify -V -q -e -p "/etc/signify/$SERIESMEDIA.pub" -x ../content.list.sig \
	    -m "$TMP/list" || fail 2 "the signed list could not be read"
	listed "$TMP/list" | sort >"$TMP/listed"
	find . -type f | sed 's,^\./,,' | sort >"$TMP/present"
	cd / || exit 1
	run 2 "the signed list and the project content differ" diff "$TMP/listed" "$TMP/present"
}

put() {
	install -m 444 -o root -g wheel "$1" "$2" || fail 1 "could not copy $1"
}

make_image() {
	PART=$WORK/$NAME.part
	OUT=$WORK/$NAME
	[ ! -e "$PART" ] && [ ! -e "$OUT" ] || fail 1 "an image of that name exists in $WORK"

	step "extract the boot programs from the base set"
	M=$WORK/stage
	rm -rf "$M"
	mkdir -p "$M" "$MNT/esp" "$MNT/env" "$MNT/content"
	cd "$M" || exit 1
	run 1 "the boot programs could not be extracted" tar -xzf "$INPUTS/release/base$NN.tgz" \
	    ./usr/mdec/mbr ./usr/mdec/biosboot ./usr/mdec/boot \
	    ./usr/mdec/BOOTX64.EFI ./usr/mdec/BOOTIA32.EFI
	cd / || exit 1

	step "make the image file and its partitions"
	run 1 "the image file could not be made" \
	    dd if=/dev/zero of="$PART" bs=512k count=$((TOTAL / 1024))
	echo "+ vnconfig -v $PART"
	_v=$(vnconfig -v "$PART" 2>&1) || fail 1 "vnconfig: $_v"
	echo "$_v"
	VND=$(echo "$_v" | grep -o 'vnd[0-9]*' | head -1)
	[ -n "$VND" ] || fail 1 "no vnd device"
	run 1 "fdisk" fdisk -yi -l $TOTAL -b "$ESP" -f "$M/usr/mdec/mbr" "$VND"
	# The two filesystems are the partitions a and d. The letter b is left
	# free: the kernel of a system that is started from a disk takes the
	# partition b of it for swap and dumps.
	_start=$(disklabel "$VND" | awk '$1 == "boundstart:" { print $2 }')
	[ -n "$_start" ] || fail 1 "no start of the OpenBSD area in the disklabel"
	printf '  %s: %s %s 4.2BSD 2048 16384 1\n' \
	    a $((ENVMIB * 2048)) "$_start" \
	    d $((CONTENTMIB * 2048)) $((_start + ENVMIB * 2048)) >"$TMP/label"
	echo "+ disklabel -R $VND, with the lines:"
	cat "$TMP/label"
	run 1 "disklabel" disklabel -R "$VND" "$TMP/label"
	run 1 "disklabel" disklabel "$VND"
	ENVPART=${VND}a
	CONTENTPART=${VND}d

	step "make the filesystems"
	run 1 "newfs of the EFI system partition" newfs -t msdos "/dev/r${VND}i"
	run 1 "newfs of the environment filesystem" \
	    newfs -O 1 -m 0 -o space -i 524288 "/dev/r$ENVPART"
	run 1 "newfs of the content filesystem" \
	    newfs -O 1 -m 0 -o space -i 524288 "/dev/r$CONTENTPART"

	step "EFI system partition"
	run 1 "mount" mount "/dev/${VND}i" "$MNT/esp"
	run 1 "mkdir" mkdir -p "$MNT/esp/efi/boot"
	run 1 "copy of the EFI boot loader" \
	    cp "$M/usr/mdec/BOOTX64.EFI" "$M/usr/mdec/BOOTIA32.EFI" "$MNT/esp/efi/boot/"
	run 1 "umount" umount "$MNT/esp"

	step "environment filesystem"
	E=$MNT/env
	run 1 "mount" mount "/dev/$ENVPART" "$E"
	run 1 "mkdir" mkdir -p "$E/etc"
	echo "+ echo $BOOTCONF >$E/etc/boot.conf"
	echo "$BOOTCONF" >"$E/etc/boot.conf" || fail 1 "boot.conf"
	run 1 "copy of bsd.rd" \
	    install -m 555 -o root -g wheel "$INPUTS/release/bsd.rd" "$E/bsd.rd"

	step "content filesystem"
	K=$MNT/content
	run 1 "mount" mount "/dev/$CONTENTPART" "$K"
	mkdir -p "$K/$SETDIR" "$K/$PKGDIR" "$K/$FWDIR" "$K/kulea" || fail 1 "mkdir"
	say "copy 1: the set directory"
	for f in $SETFILES; do
		put "$INPUTS/release/$f" "$K/$SETDIR/$f"
	done
	say "copy 2: the site set"
	put "$WORK/content/$SETDIR/site$NN.tgz" "$K/$SETDIR/site$NN.tgz"
	say "copy 3: the official packages"
	for f in "$INPUTS"/packages/*.tgz; do
		put "$f" "$K/$PKGDIR/$(basename "$f")"
	done
	say "copy 4: the kulea packages"
	for f in "$WORK/content/$PKGDIR"/*.tgz; do
		put "$f" "$K/$PKGDIR/$(basename "$f")"
	done
	say "copy 5: the firmware directory"
	for f in SHA256.sig $FWFILES; do
		put "$INPUTS/firmware/$f" "$K/$FWDIR/$f"
	done
	say "copy 6: the release file, the notes, the records"
	for f in release release-notes notice media.spec inputs; do
		put "$WORK/content/kulea/$f" "$K/kulea/$f"
	done
	put "$WORK/content.list.sig" "$K/kulea/content.SHA256.sig"

	step "install the boot programs"
	run 1 "installboot" installboot -v -r "$E" "$VND" "$M/usr/mdec/biosboot" "$M/usr/mdec/boot"

	run 1 "umount" umount "$K"
	run 1 "umount" umount "$E"
	run 1 "vnconfig -u" vnconfig -u "$VND"
	VND=
}

# ---------------------------------------------------------------- checks

# same FILE SOURCE NAME: check 6, byte for byte, with a file of the image that
# a signature of OpenBSD has covered in check 1.
same() {
	cmp -s "$1" "$2" || fail 4 "check 6: $3 is not the file it comes from"
	echo "equal: $3"
}

# check_image IMAGE: reads the image file again and makes the checks of
# KOS-OPS-01, section 6.6, as far as this image has their subject. The image
# is mounted read-only. It names nothing and stops at the first check that
# does not hold.
check_image() {
	step "read the finished image again"
	mkdir -p "$MNT/esp" "$MNT/env" "$MNT/content" "$TMP/base"
	echo "+ vnconfig -v $1"
	_v=$(vnconfig -v "$1" 2>&1) || fail 1 "vnconfig: $_v"
	echo "$_v"
	VND=$(echo "$_v" | grep -o 'vnd[0-9]*' | head -1)
	[ -n "$VND" ] || fail 1 "no vnd device"
	P=$MNT/esp
	E=$MNT/env
	K=$MNT/content
	run 4 "mount" mount -r "/dev/${VND}i" "$P"
	run 4 "mount" mount -r "/dev/${VND}a" "$E"
	run 4 "mount" mount -r "/dev/${VND}d" "$K"

	# the names come from the specification, not from the image
	say "check 1: the set directory against its signed list"
	cd "$K/$SETDIR" || fail 4 "check 1: no set directory"
	_setfiles=
	for f in $SETFILES; do
		[ "$f" = SHA256.sig ] || _setfiles="$_setfiles $f"
	done
	# shellcheck disable=SC2086
	run 4 "check 1" signify -C -p "$BASEKEY" -x SHA256.sig $_setfiles
	cd / || exit 1

	say "check 6: the files of the environment filesystem and of the EFI system partition"
	(cd "$TMP/base" && tar -xzf "$K/$SETDIR/base$NN.tgz" ./usr/mdec/boot \
	    ./usr/mdec/BOOTX64.EFI ./usr/mdec/BOOTIA32.EFI) ||
		fail 4 "check 6: the boot programs of base$NN.tgz could not be read"
	same "$E/bsd.rd" "$K/$SETDIR/bsd.rd" "bsd.rd of the environment filesystem"
	same "$E/boot" "$TMP/base/usr/mdec/boot" "boot of the environment filesystem"
	for f in BOOTX64.EFI BOOTIA32.EFI; do
		same "$P/efi/boot/$f" "$TMP/base/usr/mdec/$f" "$f of the EFI system partition"
	done
	echo "$BOOTCONF" | cmp -s - "$E/etc/boot.conf" ||
		fail 4 "check 6: etc/boot.conf is not the text of the prototype"
	echo "equal: etc/boot.conf"
	printf '%s\n' environment:boot environment:bsd.rd environment:etc/boot.conf \
	    esp:efi/boot/BOOTIA32.EFI esp:efi/boot/BOOTX64.EFI | sort >"$TMP/expected"
	{
		(cd "$E" && find . -type f | sed 's,^\./,environment:,')
		(cd "$P" && find . -type f | sed 's,^\./,esp:,')
	} | sort >"$TMP/found"
	run 4 "check 6: other files than those of the prototype" diff "$TMP/expected" "$TMP/found"

	say "check 2: the version string of each kernel"
	for f in $SETFILES; do
		case $f in
		bsd | bsd.mp | bsd.rd)
			[ -f "$K/$SETDIR/$f" ] || fail 4 "check 2: the kernel $f is not on the image"
			version_rule 4 "$K/$SETDIR/$f"
			;;
		esac
	done
	version_rule 4 "$E/bsd.rd"

	say "check 3: the packages and their signers"
	check_packages 4 "$K/$PKGDIR"/*.tgz

	say "check 4: the firmware directory"
	cd "$K/$FWDIR" || fail 4 "check 4: no firmware directory"
	_files=$(ls | grep -v -x SHA256.sig)
	# shellcheck disable=SC2086
	run 4 "check 4" signify -C -p "$FWKEY" -x SHA256.sig $_files
	cd / || exit 1

	say "check 5: the public keys of the project on the image"
	rm -rf "$TMP/keys"
	mkdir -p "$TMP/keys/site"
	(cd "$TMP/keys/site" && tar -xzf "$K/$SETDIR/site$NN.tgz") || fail 4 "check 5: site set"
	for f in "$K/$PKGDIR"/kulea-*.tgz; do
		d=$TMP/keys/$(basename "$f" .tgz)
		mkdir -p "$d"
		(cd "$d" && tar -xzf "$f" 2>/dev/null) || fail 4 "check 5: $(basename "$f")"
	done
	for f in $(cd "$TMP/keys" && find . -name '*.pub' | sort); do
		n=$(basename "$f" .pub)
		case " $SERIESPKG $SERIESMEDIA $NEXTPKG $NEXTMEDIA " in
		*" $n "*) ;;
		*) fail 4 "check 5: a public key of another name: $f" ;;
		esac
		cmp -s "$TMP/keys/$f" "/etc/signify/$n.pub" ||
			fail 4 "check 5: $f is not the key $n of /etc/signify"
		echo "key $f: $n"
	done
	for n in $SERIESPKG $SERIESMEDIA $NEXTPKG $NEXTMEDIA; do
		[ -f "$TMP/keys/site/etc/signify/$n.pub" ] || fail 4 "check 5: $n is not in the site set"
	done

	say "check 7: the versions agree"
	_r=$(awk -F= '$1 == "version" { print $2 }' "$K/kulea/release")
	echo "release file: $_r; specification: $VERSION; image name: $NAME"
	[ "$_r" = "$VERSION" ] || fail 4 "check 7: the release file names $_r"
	case $NAME in
	kulea-os-"$VERSION"-*) ;;
	*) fail 4 "check 7: the image name does not carry $VERSION" ;;
	esac
	for f in "$K/$PKGDIR"/kulea-*.tgz; do
		case $(basename "$f" .tgz) in
		*-"$VERSION") echo "$(basename "$f"): $VERSION" ;;
		*) fail 4 "check 7: $(basename "$f") does not carry $VERSION" ;;
		esac
	done

	say "check of the checksum list of the project content on the image"
	cd "$K" || fail 4 "no content filesystem"
	run 4 "the project content does not verify" \
	    signify -C -p "/etc/signify/$SERIESMEDIA.pub" -x kulea/content.SHA256.sig
	signify -V -q -e -p "/etc/signify/$SERIESMEDIA.pub" -x kulea/content.SHA256.sig \
	    -m "$TMP/list" || fail 4 "the signed list could not be read"
	{
		listed "$TMP/list"
		echo kulea/content.SHA256.sig
		echo "$SETDIR/SHA256.sig"
		# what checks 1, 3, and 4 have verified
		# shellcheck disable=SC2086
		printf '%s\n' $_setfiles | sed "s,^,$SETDIR/,"
		(cd "$PKGDIR" && ls | grep '\.tgz$' | grep -v '^kulea-') | sed "s,^,$PKGDIR/,"
		ls "$FWDIR" | sed "s,^,$FWDIR/,"
	} | sort -u >"$TMP/covered"
	find . -type f | sed 's,^\./,,' | sort >"$TMP/present"
	run 4 "a file is covered by no signature, or a covered file is absent" \
	    diff "$TMP/covered" "$TMP/present"
	say "$(grep -c . "$TMP/present") files: each is covered by the list of the project or a signature of OpenBSD"

	# The list of inputs is covered by the signed list, which was just
	# verified. Its names are compared with the names that the image holds.
	say "check 8: the names of the list of inputs against the names on the image"
	{
		awk -v sets="$SETDIR" -v pkgs="$PKGDIR" -v fw="$FWDIR" \
		    -v site="$SETDIR/site$NN.tgz" '
			/^#/ { next }
			$1 == "set" { print sets "/" $2; next }
			$1 == "package" || $1 == "kulea-package" { print pkgs "/" $2; next }
			$1 == "firmware-list" || $1 == "firmware" { print fw "/" $2; next }
			$1 == "project-content" && $2 == "install.site" { print site ":" $2; next }
			$1 == "project-content" { print "kulea/" $2; next }
			$1 == "public-key" { print site ":etc/signify/" $2; next }
			{ print "a line of an unknown class: " $0 }
		' kulea/inputs
		# what the assembly makes, and what is no input
		echo "$SETDIR/site$NN.tgz"
		echo kulea/inputs
		echo kulea/content.SHA256.sig
	} | sort >"$TMP/named"
	{
		cat "$TMP/present"
		tar -tzf "$SETDIR/site$NN.tgz" | sed "s,^,$SETDIR/site$NN.tgz:,"
	} | sort >"$TMP/held"
	run 4 "check 8: the list of inputs and the image differ" diff "$TMP/named" "$TMP/held"
	say "$(grep -c . "$TMP/named") names: the list of inputs and the image agree"
	cd / || exit 1

	say "check 9: the size of the image"
	_bytes=$(stat -f %z "$1")
	echo "$_bytes bytes, $((_bytes / 1048576)).$((_bytes % 1048576 * 10 / 1048576)) MiB;" \
	    "the limit is $LIMITMIB MiB"
	[ "$_bytes" -le $((LIMITMIB * 1048576)) ] ||
		fail 4 "check 9: the image is larger than $LIMITMIB MiB"

	say "the filesystems"
	df -k "$E" "$K"
	df -i "$E" "$K"
	cleanup
}

# ---------------------------------------------------------------- main

[ $# -ge 3 ] || fail 1 "usage: assemble.sh prepare|assemble SPEC INPUTS WORK | check SPEC IMAGE" \
    "| kernel SPEC FILE"
what_to_do=$1
SPEC=$2
INPUTS= WORK= MNT=
TMP=$(mktemp -d /tmp/assemble.XXXXXXXXXX) || exit 1
trap 'cleanup; rm -rf "$TMP"' EXIT
trap 'say "ENDED BY REQUEST"; exit 130' INT
trap 'say "ENDED BY REQUEST"; exit 143' TERM HUP
read_spec
[ "$(id -u)" = 0 ] || fail 1 "root is needed"

case $what_to_do in
kernel)
	version_rule 2 "$3"
	;;
prepare)
	[ $# = 4 ] || fail 1 "usage"
	INPUTS=$3 WORK=$4
	case $INPUTS:$WORK in
	/*:/*) ;;
	*) fail 1 "INPUTS and WORK are absolute paths" ;;
	esac
	mkdir -p "$WORK" || exit 1
	STEPS=$WORK/steps.times
	verify_inputs
	check_set
	make_content
	say "PREPARED: the inputs are verified; the list WORK/content.list waits for its signature"
	;;
assemble)
	[ $# = 4 ] || fail 1 "usage"
	INPUTS=$3 WORK=$4
	case $INPUTS:$WORK in
	/*:/*) ;;
	*) fail 1 "INPUTS and WORK are absolute paths" ;;
	esac
	STEPS=$WORK/steps.times
	MNT=$WORK/mnt
	verify_content_list
	# the specification of prepare is the one that the signed list covers
	cmp -s "$SPEC" "$WORK/content/kulea/media.spec" ||
		fail 2 "the specification is not the one of the first invocation"
	# every input again: they lay unwatched between the two invocations
	verify_inputs
	make_image
	check_image "$PART"
	mv "$PART" "$OUT" || fail 1 "could not name the image"
	step "end"
	say "FINISHED AND CHECKED: $NAME"
	;;
check)
	[ $# = 3 ] || fail 1 "usage"
	case $3 in
	/*) ;;
	*) fail 1 "IMAGE is an absolute path" ;;
	esac
	[ -f "$3" ] || fail 1 "no image file $3"
	STEPS=$TMP/steps.times
	MNT=$TMP/mnt
	check_image "$3"
	say "CHECKED: every check holds for $3"
	;;
*)
	fail 1 "unknown action $what_to_do"
	;;
esac
exit 0
