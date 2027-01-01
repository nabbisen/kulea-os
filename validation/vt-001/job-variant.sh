# VT-001: one changed copy of the source of the sets (rows V-1, V-2, and the
# site script of F-1 to F-5 that ends with a status other than zero). Run by
# root in the environment guest by the agent of the rig. sd2 is an overlay on
# the source of the sets; it is changed as param says in VARIANT:
#   set-byte    one byte of base80.tgz is another one
#   sig-byte    one byte of SHA256.sig is another one
#   sig-absent  SHA256.sig is removed
#   site-fail   the test site set holds an install.site that ends with 1
#   site-slow   the test site set holds an install.site that sleeps 120 s
#               before it ends, so that a request to stop arrives in it
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/param"
OUT=/tmp/vt001-out
mkdir -p "$OUT" /vt001-source
status=0

# the byte at the middle of FILE is replaced by the one after it in value
change_one_byte() {
	typeset size at old new
	size=$(stat -f %z "$1") || return 1
	at=$((size / 2))
	old=$(dd if="$1" bs=1 skip=$at count=1 2>/dev/null | od -An -tu1 | tr -d ' \n')
	new=$(((old + 1) % 256))
	printf "\\$(printf %03o $new)" |
	    dd of="$1" bs=1 seek=$at count=1 conv=notrunc 2>/dev/null
	echo "${1##*/}: $size bytes, byte $at was $old, is $(dd if="$1" bs=1 skip=$at \
	    count=1 2>/dev/null | od -An -tu1 | tr -d ' \n')"
}

{
	echo "--- the variant: $VARIANT"
	mount /dev/sd2a /vt001-source || exit 1
	D=/vt001-source/8.0/amd64
	case $VARIANT in
	set-byte)	f=base80.tgz ;;
	sig-byte | sig-absent) f=SHA256.sig ;;
	site-fail | site-slow) f=site80.tgz ;;
	*)		echo "no such variant"; f=none ;;
	esac
	echo "before: $(cd "$D" && sha256 $f)"
	case $VARIANT in
	set-byte | sig-byte)
		change_one_byte "$D/$f" ;;
	sig-absent)
		rm "$D/$f" ;;
	site-fail | site-slow)
		last='exit 1'
		[ $VARIANT = site-slow ] && last='sleep 120; exit 0'
		mkdir -p /tmp/vt001-site
		(cd /tmp/vt001-site && tar -xzpf "$D/$f") &&
		    sed "s/^exit 0\$/$last/" /tmp/vt001-site/install.site >/tmp/vt001-site.new &&
		    cat /tmp/vt001-site.new >/tmp/vt001-site/install.site &&
		    (cd /tmp/vt001-site && tar -czf "$D/$f" install.site)
		tar -tvzf "$D/$f"
		cat /tmp/vt001-site/install.site
		;;
	esac
	if [ -f "$D/$f" ]; then
		echo "after: $(cd "$D" && sha256 $f)"
	else
		echo "after: $f is absent"
	fi
	umount /vt001-source && echo "unmounted"
} 2>&1 | tee "$OUT/variant.txt"
# the block ran in a subshell: the status is read from the file
grep -q '^unmounted$' "$OUT/variant.txt" || status=1
before=$(sed -n 's/^before: .* = //p' "$OUT/variant.txt")
after=$(sed -n 's/^after: .* = //p' "$OUT/variant.txt")
[ -n "$before" ] && [ "$before" != "$after" ] || status=1
finish $status
