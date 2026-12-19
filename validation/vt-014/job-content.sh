#!/bin/sh
# VT-014, WP-1 and WP-2: the content of the workload (10-content.py) in the
# home directory of the test account. The archive comes from the service of
# the rig; its SHA-256 must be the one of the manifest (the file content.sha256
# of the job) before anything is unpacked. Output goes to the serial port.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
HOMEDIR=/home/tester

echo "=== guest-content begin"
df -k "$HOMEDIR"
want=$(cat "$DIR/content.sha256")
if ! ftp -Vo /tmp/content.tar http://10.0.2.100/rig/content.tar; then
	echo "the archive could not be retrieved"
	finish 1
fi
have=$(sha256 -q /tmp/content.tar)
echo "SHA-256 of the archive: $have (manifest: $want)"
if [ "$have" != "$want" ]; then
	echo "the archive differs from the manifest: nothing is unpacked"
	finish 1
fi
mkdir -p "$HOMEDIR/Downloads"
chown tester:tester "$HOMEDIR/Downloads"
chmod 700 "$HOMEDIR/Downloads"
tar -xpf /tmp/content.tar -C "$HOMEDIR" || { echo "tar failed"; finish 1; }
chown -R tester:tester "$HOMEDIR/Downloads/workload" "$HOMEDIR/workload"
chmod -R u+rwX,go-rwx "$HOMEDIR/Downloads/workload" "$HOMEDIR/workload"
rm -f /tmp/content.tar
echo "--- the files in the guest"
for d in Downloads/workload Downloads/workload/img workload/office workload/folder workload/edit workload; do
	echo "$d: $(find "$HOMEDIR/$d" -maxdepth 1 -type f | wc -l | tr -d ' ') files, $(du -sk "$HOMEDIR/$d" | cut -f1) kB (with subdirectories)"
done
ls -l "$HOMEDIR"/Downloads/workload/*.html "$HOMEDIR"/Downloads/workload/*.pdf "$HOMEDIR"/Downloads/workload/*.webm \
    "$HOMEDIR"/workload/office/* "$HOMEDIR"/workload/sound.ogg "$HOMEDIR"/workload/edit/large.txt
echo "--- checksums of the single files (the lines of the manifest)"
(cd "$HOMEDIR" && sha256 Downloads/workload/*.html Downloads/workload/*.pdf Downloads/workload/*.webm workload/office/* workload/sound.ogg workload/edit/large.txt)
echo "--- owner and mode"
ls -ld "$HOMEDIR/Downloads" "$HOMEDIR/Downloads/workload" "$HOMEDIR/workload"
df -k "$HOMEDIR"
echo "=== guest-content end 0"
finish 0
