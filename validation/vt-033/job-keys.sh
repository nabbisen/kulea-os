#!/bin/sh
# VT-033, row K-5: the public keys "elsewhere" on a finished image. A reading
# outside the prototype. sd1 is an overlay on the image of the case "good",
# and its filesystems are mounted read-only. Read are the listing of every file
# set of the set directory and of the archives that a set holds (one level),
# of every package, and of the firmware archive; the RAM disk of each bsd.rd;
# and the files of the three filesystems. Reported is each name that ends in
# .pub or lies below etc/signify, and whether the file of that name equals the
# one in /etc/signify of this machine. No key and no checksum of a key is
# written. Archives inside a package are not opened.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
# design item 1: the assembly machine has no route
{
	echo "--- routes before"
	route -n show -inet
	ifconfig vio0 down
	sleep 5
	echo "--- the interface, and routes after"
	ifconfig vio0 | sed -n 1p
	route -n show -inet
} >"$O/network.txt" 2>&1
{
	echo "the disk read:      SHA-256 $(dd if=/dev/rsd1c bs=512k 2>/dev/null | sha256 -q)"
	echo "the finished image: SHA-256 $(cat "$DIR/finished.sha256")"
} >"$O/copy.txt"
cat "$O/copy.txt"
mkdir -p /mnt/esp /mnt/env /mnt/content /mnt/ramdisk
mount -r /dev/sd1i /mnt/esp || end_run 1
mount -r /dev/sd1a /mnt/env || end_run 1
mount -r /dev/sd1d /mnt/content || end_run 1

W=$(mktemp -d /tmp/keys.XXXXXXXXXX) || end_run 1
: >"$W/found"
failed=0

# report PLACE NAME FILE: one name, and what the file is against /etc/signify.
# The first line of a file that has no namesake there names its kind only.
report() {
	_n=${2##*/}
	if [ ! -f "$3" ]; then
		_v="NOT READ"
		failed=1
	elif [ -f "/etc/signify/$_n" ]; then
		cmp -s "$3" "/etc/signify/$_n" && _v="equal" || _v="differs"
		_v="$_v: /etc/signify/$_n"
	else
		case $(sed -n 1p "$3") in
		"untrusted comment:"*) _k="a signify file" ;;
		ssh-*) _k="an SSH public key" ;;
		"-----BEGIN"*) _k="a PEM or armoured block" ;;
		*) _k="of another form" ;;
		esac
		_v="no file of that name in /etc/signify, $_k"
	fi
	echo "$1: $2: $_v" >>"$W/found"
}

# archive PLACE FILE: the listing of an archive, and the names in question.
archive() {
	_d=$(mktemp -d "$W/a.XXXXXXXXXX") || end_run 1
	case $2 in
	*.tar) _z="" ;;
	*) _z=z ;;
	esac
	if ! tar -t${_z}f "$2" >"$_d/list" 2>"$_d/err"; then
		echo "$1: NOT READ: $(cat "$_d/err")"
		failed=1
		return
	fi
	grep -E '\.pub$|(^|/)etc/signify/' "$_d/list" | grep -v '/$' >"$_d/names"
	echo "$1: $(grep -c . "$_d/list") names, $(grep -c . "$_d/names") in question"
	if [ -s "$_d/names" ]; then
		mkdir "$_d/x"
		(cd "$_d/x" && tar -x${_z}f "$2" $(cat "$_d/names"))
		while read -r _f; do
			report "$1" "$_f" "$_d/x/$_f"
		done <"$_d/names"
	fi
}

# directory PLACE DIRECTORY: the names in question of a mounted filesystem.
directory() {
	echo "$1: $(cd "$2" && find . ! -type d | grep -c .) files and links," \
	    "$(cd "$2" && find . ! -type d | grep -c -E '\.pub$|(^|/)etc/signify/') in question"
	(cd "$2" && find . ! -type d | grep -E '\.pub$|(^|/)etc/signify/' | sort) >"$W/names"
	while read -r _f; do
		report "$1" "$_f" "$2/$_f"
	done <"$W/names"
}

{
	echo "--- the file sets"
	for s in /mnt/content/8.0/amd64/*.tgz; do
		n=${s##*/}
		archive "set $n" "$s"
		# an archive that the set holds, opened one level
		tar -tzf "$s" | grep -E '\.(tgz|tar\.gz|tar)$' >"$W/inner"
		if [ -s "$W/inner" ]; then
			rm -rf "$W/i"
			mkdir "$W/i"
			(cd "$W/i" && tar -xzf "$s" $(cat "$W/inner"))
			for i in $(cat "$W/inner"); do
				archive "set $n, in ${i#./}" "$W/i/$i"
			done
		fi
	done
	echo "--- the packages"
	for p in /mnt/content/8.0/packages/amd64/*.tgz; do
		archive "package ${p##*/}" "$p"
	done
	echo "--- the firmware archive"
	for p in /mnt/content/firmware/8.0/*.tgz; do
		archive "firmware ${p##*/}" "$p"
	done
	echo "--- the RAM disk of each bsd.rd"
	for r in content/8.0/amd64/bsd.rd env/bsd.rd; do
		if gzip -dc </mnt/$r >"$W/kernel" && rdsetroot -x "$W/kernel" "$W/ramdisk.fs" &&
		    v=$(vnconfig "$W/ramdisk.fs"); then
			if mount -r /dev/${v}a /mnt/ramdisk; then
				directory "RAM disk of $r" /mnt/ramdisk
				umount /mnt/ramdisk
			else
				echo "RAM disk of $r: NOT READ: no mount"
				failed=1
			fi
			vnconfig -u "$v"
		else
			echo "RAM disk of $r: NOT READ"
			failed=1
		fi
	done
	echo "--- the files of the filesystems"
	directory "EFI system partition" /mnt/esp
	directory "environment filesystem" /mnt/env
	directory "content filesystem" /mnt/content
} >"$O/archives.txt" 2>&1
sort "$W/found" >"$O/keys.txt"
{
	echo "names in question: $(grep -c . "$W/found")"
	echo "equal to the file of that name in /etc/signify: $(grep -c ': equal: ' "$W/found")"
	echo "differing from it: $(grep -c ': differs: ' "$W/found")"
	echo "without a file of that name: $(grep -c ': no file of that name' "$W/found")"
	echo "archives and files not read: $(cat "$W/found" "$O/archives.txt" | grep -c ': NOT READ')"
} >"$O/summary.txt"
cat "$O/summary.txt"
grep -e 'NOT READ' "$O/archives.txt"
umount /mnt/esp /mnt/env /mnt/content
end_run "$failed"
