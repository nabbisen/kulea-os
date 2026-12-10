#!/bin/sh
# VT-032, WP-4: definition of the guest.
# Starts QEMU with the device classes of the virtual reference machine
# (KOS-OPS-03, section 3.1). This file is the one place where the command
# line of the guest is written. It prints the complete command line before
# it starts QEMU.
#
# usage: sh validation/vt-032/30-guest.sh RUNDIR DISK [install] [snapshot] [transfer] [audio-out] [second-disk] [writethrough] [raw]
#
#   RUNDIR    directory for the control socket and the logs of this run
#   DISK      image of the target disk (qcow2, or raw with the option raw)
#   install   attach the installation medium as a USB storage device. The
#             medium is verified against the signed checksum list first.
#   snapshot  write to temporary files instead of the disk image and the
#             variable store of the firmware
#   transfer  attach RUNDIR/transfer.img as a second disk, for the transfer
#             of files (step 2, WP-4). The guest writes to it also with
#             "snapshot", so that its results reach the host.
#   audio-out write what the guest plays to RUNDIR/audio.wav (QEMU audio
#             back end "wav"; step 2, WP-9). Without it, the back end
#             produces and records no sound.
#   second-disk attach DISK without .qcow2, followed by -second.qcow2, as a
#             second virtio block device: the variant "two disks" (WP-10)
#   writethrough  the target disk with cache=writethrough. It did not change
#             the result of a removal of power (record, O-46); by an
#             inference of the review, QEMU takes the write cache from the
#             flush feature that vioblk(4) accepts, so the option has no
#             effect with this guest
#   raw       the target disk is a raw image (format=raw). A removal of
#             power by the end of the QEMU process keeps every write that
#             the guest completed only with a raw image (record, O-46)
#
# environment:
#   KULEA_FW_CODE     firmware image, when it is not at the path below
#   KULEA_RIG_MEMORY  memory of the guest in MB, 4096 by default: the
#                     variant "minimum resources" (WP-10)
#   KULEA_RIG_EXTRA   QEMU options of further devices, appended at the end:
#                     the variant "unknown devices" (89-devices.py only).
#                     Only pairs of -device and one word of the characters
#                     A-Z a-z 0-9 _ . , = - are accepted, so that no other
#                     option, for example of the network, can enter.
#   KULEA_RIG_AUDIO   QEMU options of another audio device, for the
#                     comparison of 55-audio.py and the tone of
#                     87-audio.py only
#   KULEA_RIG_DISPLAY QEMU options of another display device, for the
#                     comparison of 75-display.py only
#
# The files of RUNDIR:
#   qmp.sock     QEMU Machine Protocol socket (access for the owner only)
#   serial.log   everything the guest writes to its first serial port
#   http.log     requests of the guest to the service of the rig
#   transfer.img raw image of the second disk, written by the host before the
#                run and read by it after the run ("transfer")
#   audio.wav    the output of the audio device ("audio-out")

. validation/vt-032/lib.sh

[ $# -ge 2 ] || die "usage: 30-guest.sh RUNDIR DISK [install] [snapshot] [transfer] [audio-out] [second-disk] [writethrough] [raw]"
run=$1
disk=$2
shift 2

FW_CODE=${KULEA_FW_CODE:-/usr/share/edk2/x64/OVMF_CODE.4m.fd}
FW_VARS=$(dirname "$disk")/$(basename "$disk" .qcow2).vars.fd
MEDIUM=$LOCAL/$ARCH/install$REL.img
SERVED=$WORK/served                      # files that the rig offers to the guest
# The audio device: USB audio on the xHCI bus, selected in step 2, WP-9: of
# the devices that gave an audio(4) device in step 1, it is the only one
# whose played tone reached the output of QEMU (O-47). Intel HDA, the
# device until then, gives no audio(4) device (O-24).
AUDIO=${KULEA_RIG_AUDIO:-"-device usb-audio,bus=usb.0,audiodev=audio"}
# The display: 4 MB of video memory make the firmware offer 1360 by 768
# pixels as its largest mode, which the boot loader of OpenBSD takes. The
# width of the display of QEMU is a multiple of 8, so 1366 by 768 cannot be
# shown (record, O-28 to O-31; decision of the architecture role on
# question 01 of H-001-04).
DISPLAY_DEV=${KULEA_RIG_DISPLAY:-"-device VGA,vgamem_mb=4"}
MEMORY=${KULEA_RIG_MEMORY:-4096}
case $MEMORY in
'' | *[!0-9]*) die "KULEA_RIG_MEMORY must be a number of MB" ;;
esac

[ -d "$run" ] || die "missing directory $run"
[ -f "$disk" ] || die "missing disk image $disk"
[ -f "$FW_VARS" ] || die "missing firmware variable store $FW_VARS"
[ -d "$SERVED" ] || die "missing directory $SERVED"

# QEMU separates the parts of an option with commas and starts serve.py from
# a line that it splits at spaces.
case "$run$disk$WORK$FW_CODE" in
*[,[:space:]]*) die "a path contains a comma or a space" ;;
esac

install=no
snapshot=no
transfer=no
second=no
cache=
format=qcow2
audiodev=none,id=audio
for opt in "$@"; do
	case $opt in
	install) install=yes ;;
	snapshot) snapshot=yes ;;
	transfer) transfer=yes ;;
	audio-out) audiodev=wav,id=audio,path=$run/audio.wav ;;
	second-disk) second=yes ;;
	writethrough) cache=,cache=writethrough ;;
	raw) format=raw ;;
	*) die "unknown option $opt" ;;
	esac
done

# The guest reaches one address only: 10.0.2.100, port 80, which is answered
# by serve.py with the files of $SERVED. "restrict=on" blocks every other
# destination, the host included (65-reach.py).
#
# The processor is a model that QEMU defines, so that the guest does not
# depend on the processor of the host and does not show it. The
# virtualization extension is not passed to the guest.
set -- \
    -name kulea-vt032 \
    -nodefaults -no-user-config \
    -machine q35,accel=kvm,i8042=off \
    -cpu qemu64,svm=off -smp 2 -m "$MEMORY" \
    -rtc base=utc \
    -drive "if=pflash,unit=0,format=raw,readonly=on,file=$FW_CODE" \
    -drive "if=pflash,unit=1,format=raw,file=$FW_VARS" \
    -drive "if=none,id=target,format=$format,file=$disk$cache" \
    -device virtio-blk-pci,drive=target,bootindex=1 \
    -device qemu-xhci,id=usb \
    -device usb-kbd,bus=usb.0 \
    -device usb-tablet,bus=usb.0 \
    -netdev "user,id=net,restrict=on,guestfwd=tcp:10.0.2.100:80-cmd:python3 -I $HERE/serve.py $SERVED $run/http.log" \
    -device virtio-net-pci,netdev=net,mac=52:54:00:12:34:56 \
    -device virtio-rng-pci

# The display device is a list of options, split at spaces on purpose. It
# keeps its place in the command line, so that the devices keep their
# addresses on the PCI bus.
# shellcheck disable=SC2086
set -- "$@" $DISPLAY_DEV
set -- "$@" \
    -audiodev "$audiodev" \
    -display none \
    -serial "file:$run/serial.log" \
    -qmp "unix:$run/qmp.sock,server=on,wait=off"

# The audio device is a list of options, split at spaces on purpose.
# shellcheck disable=SC2086
set -- "$@" $AUDIO

if [ "$install" = yes ]; then
	[ -f "$MEDIUM" ] || die "missing $MEDIUM"
	[ -f "$KEY" ] || die "no verified key: run 10-key.sh first"
	key_abs=$(cd "$(dirname "$KEY")" && pwd)/$(basename "$KEY")
	(cd "$LOCAL/$ARCH" &&
	    signify -C -q -p "$key_abs" -x SHA256.sig "install$REL.img") >/dev/null 2>&1 ||
		die "the installation medium does not verify: $MEDIUM"
	echo "installation medium verified against the signed checksum list"
	set -- "$@" \
	    -drive "if=none,id=medium,format=raw,readonly=on,file=$MEDIUM" \
	    -device usb-storage,bus=usb.0,drive=medium,bootindex=2
fi

# The second target disk and the disk of the transfer come last, so that the
# other devices keep their addresses on the PCI bus.
if [ "$second" = yes ]; then
	second_disk=${disk%.qcow2}-second.qcow2
	[ -f "$second_disk" ] || die "missing $second_disk"
	set -- "$@" \
	    -drive "if=none,id=second,format=qcow2,file=$second_disk" \
	    -device virtio-blk-pci,drive=second
fi
if [ "$transfer" = yes ]; then
	[ -f "$run/transfer.img" ] || die "missing $run/transfer.img"
	set -- "$@" \
	    -drive "if=none,id=transfer,format=raw,snapshot=off,file=$run/transfer.img" \
	    -device virtio-blk-pci,drive=transfer
fi

# Further devices: a list of options, split at spaces on purpose, without
# the expansion of file names. Only pairs of -device and one plain word.
if [ -n "${KULEA_RIG_EXTRA:-}" ]; then
	set -f
	expect=option
	for word in $KULEA_RIG_EXTRA; do
		if [ "$expect" = option ]; then
			[ "$word" = -device ] ||
			    die "KULEA_RIG_EXTRA: only -device is accepted, not $word"
			expect=value
		else
			case $word in
			'' | -* | *[!A-Za-z0-9_.,=-]*)
				die "KULEA_RIG_EXTRA: not a plain device word: $word" ;;
			esac
			expect=option
		fi
	done
	[ "$expect" = option ] || die "KULEA_RIG_EXTRA: -device without a word"
	# shellcheck disable=SC2086
	set -- "$@" $KULEA_RIG_EXTRA
	set +f
fi

if [ "$snapshot" = yes ]; then
	set -- "$@" -snapshot
fi

echo "command line, one argument on each line:"
printf '  %s\n' qemu-system-x86_64 "$@"

# The temporary files of "snapshot" stay in the directory of the run.
TMPDIR=$run exec qemu-system-x86_64 "$@"
