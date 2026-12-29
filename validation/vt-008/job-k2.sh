#!/bin/sh
# VT-008, row K-2, on a snapshot of vt008-b (an installed system of OpenBSD
# 8.0): every file of OpenBSD 7.9 that was retrieved is verified with the key
# of 7.9 that /etc/signify of this system holds (row K-1). The files are
# taken from the service of the rig one by one and removed after their check.
# For a signed list the signature is checked; for every other file
#     signify -C -p /etc/signify/openbsd-79-KEY.pub -x SHA256.sig NAME
# in the directory of the file, with the signed list of that directory.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
status=0
B=$SERVICE/vt-008/incoming
W=/home/vt008-k2
mkdir -p $W
df -k /home
ftp -V -o $W/files.txt "$B/files.txt" </dev/null || end_run 1
: >"$O/verified.txt"
: >"$O/signify.txt"
: >"$O/failed.txt"
: >"$O/depends.txt"
: >"$O/pkg-info.txt"
while read -r key path; do
	dir=${path%/*}
	name=${path##*/}
	d=$W/$dir
	k=/etc/signify/openbsd-79-$key.pub
	mkdir -p $d
	[ -f $d/SHA256.sig ] || ftp -V -o $d/SHA256.sig "$B/$dir/SHA256.sig" </dev/null
	if [ "$name" = SHA256.sig ]; then
		echo "\$ signify -V -e -p $k -x $dir/SHA256.sig" >>"$O/signify.txt"
		if (cd $d && signify -V -e -p $k -x SHA256.sig -m list) >>"$O/signify.txt" 2>&1 </dev/null; then
			echo "verified $(sha256 -q $d/SHA256.sig) $path" >>"$O/verified.txt"
		else
			echo "$path" >>"$O/failed.txt"
			status=1
		fi
	else
		echo "\$ (cd $dir && signify -C -p $k -x SHA256.sig $name)" >>"$O/signify.txt"
		ftp -V -o $d/$name "$B/$path" </dev/null
		if (cd $d && signify -C -p $k -x SHA256.sig "$name") >>"$O/signify.txt" 2>&1 </dev/null; then
			echo "verified $(sha256 -q $d/$name) $path" >>"$O/verified.txt"
			# what a package asks for, from its packing list: the files
			# that the list of row K-2 does not have yet
			if [ "$key" = pkg ]; then
				pkg_info -f $d/$name </dev/null 2>>"$O/pkg-info.txt" |
				    sed -n "s|^@depend |$name |p" >>"$O/depends.txt"
			fi
		else
			echo "$path" >>"$O/failed.txt"
			status=1
		fi
		rm -f $d/$name
	fi
done <$W/files.txt
echo "files named: $(wc -l <$W/files.txt | tr -d ' ')," \
    "verified: $(wc -l <"$O/verified.txt" | tr -d ' ')," \
    "failed: $(wc -l <"$O/failed.txt" | tr -d ' ')"
cat "$O/failed.txt"
rm -rf $W
end_run $status
