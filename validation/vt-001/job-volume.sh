# VT-001, row E-5: a softraid volume with a key disk, as an earlier
# installation would have left it on the target disk. Run by root in the
# environment guest by the agent of the rig. sd1 is the target disk; sd3, the
# further disk of this state, gets the key disk. The volume is not detached:
# the guest is switched off with it, so that the disks keep what the creation of
# the volume wrote. Both disks are then taken for one run of the installation.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
status=0
{
	echo "--- before"
	sysctl -n hw.disknames | sed 's/:[0-9a-f]*/:DUID/g'
	bioctl softraid0
	echo "--- the partitions"
	fdisk -iy -g -b 960 sd1 || status=1
	printf 'a a\n\n\nRAID\nw\nq\n' | disklabel -E sd1 || status=1
	fdisk -iy sd3 || status=1
	# the further disk has a label with a filesystem: delete it first
	printf 'z\na a\n\n1M\nRAID\nw\nq\n' | disklabel -E sd3 || status=1
	echo "--- the volume"
	bioctl -Cforce -c C -k sd3a -l sd1a softraid0 || status=1
	bioctl softraid0 || status=1
	bioctl softraid0 | grep -q CRYPTO || status=1
	disklabel sd1 | grep -E '^  [a-p]:'
	disklabel sd3 | grep -E '^  [a-p]:'
} >"$O/volume.txt" 2>&1
cat "$O/volume.txt"
end_run $status
