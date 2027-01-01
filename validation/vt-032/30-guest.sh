#!/bin/sh
# VT-032, WP-4: definition of the guest.
# Starts QEMU with the device classes of the virtual reference machine
# (KOS-OPS-03, section 3.1). This file is the one place where the command
# line of the guest is written. It prints the complete command line before
# it starts QEMU.
#
# usage: sh validation/vt-032/30-guest.sh RUNDIR DISK [install] [snapshot] [transfer] [audio-out] [second-disk] [writethrough] [raw] [nested] [keep] [ahci] [acpi-wake] [ps2-kbd] [further-disks] [bios]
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
#   nested    the guest may run guests of its own (H-003-01, WP-1). Only the
#             processor argument differs: the guest receives the
#             virtualization extension that the host offers and its paging
#             feature, which the guest needs for vmm(4) of OpenBSD: "vmx" and
#             "ept" of one kind of processor, or "svm" and "npt" of the
#             other. The printed command line does not say which: it shows a
#             marker instead. The argument is written to nested-cpu.private
#             in RUNDIR, which stays in the work area. The processor of the
#             host is not passed on as it is.
#   raw       the target disk is a raw image (format=raw). A removal of
#             power by the end of the QEMU process keeps every write that
#             the guest completed only with a raw image (record, O-46)
#   keep      QEMU stays when the guest powers off (-no-shutdown): the
#             process is stopped with the event SHUTDOWN, and a reset over
#             the control socket starts the guest again, with the same disk
#             state, also with "snapshot" (H-003-03, WP-1: hibernation)
#   ahci      the target disk on the AHCI controller of the machine (an
#             ide-hd device on its bus) instead of a virtio block device:
#             the guest attaches it as sd on ahci, for which the kernel of
#             OpenBSD has a hibernation I/O function (H-003-03, answer 1.2 to
#             question Q1). The device of the target disk differs; with
#             "transfer", the disk of the transfer goes to the second port of
#             the same controller, so that the target disk stays sd0 (the
#             agent of the rig takes the disk that is not sd0 for the
#             transfer, validation/vt-015/agent.sh)
#   acpi-wake an ACPI table of the task is passed to the guest (-acpitable):
#             one device with a wake-up event, so that acpi0 of the guest
#             registers as a wake-up device and the guest can suspend
#             (H-003-03, answer 1.2 to question Q2). The compiled table is
#             $WORK/acpi/kulea-wake.aml; its source is
#             validation/vt-013/acpi/kulea-wake.asl. Only an added argument
#             differs
#   ps2-kbd   the machine keeps its PS/2 controller (no i8042=off) and gets no
#             usb-kbd device: the only keyboard is then a PS/2 keyboard, which
#             a suspend does not detach (H-003-03, review section 3.3). The
#             USB tablet stays
#   further-disks attach DISK without .qcow2, followed by -third.qcow2, and,
#             when the files exist, by -fourth.qcow2 and -fifth.qcow2, as
#             further virtio block devices in that order, after the disk of
#             "second-disk" and before the disk of "transfer" (H-006-01)
#   bios      legacy BIOS firmware: the two firmware drives of UEFI are left
#             out, and the machine starts the firmware that QEMU loads for it
#             by itself. No firmware variable store is used (H-006-02)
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

[ $# -ge 2 ] || die "usage: 30-guest.sh RUNDIR DISK [install] [snapshot] [transfer] [audio-out] [second-disk] [writethrough] [raw] [nested] [keep] [ahci] [acpi-wake] [ps2-kbd] [further-disks] [bios]"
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
nested=no
keep=no
ahci=no
acpi_wake=no
ps2_kbd=no
further=no
bios=no
for opt in "$@"; do
	case $opt in
	install) install=yes ;;
	snapshot) snapshot=yes ;;
	transfer) transfer=yes ;;
	audio-out) audiodev=wav,id=audio,path=$run/audio.wav ;;
	second-disk) second=yes ;;
	writethrough) cache=,cache=writethrough ;;
	raw) format=raw ;;
	nested) nested=yes ;;
	keep) keep=yes ;;
	ahci) ahci=yes ;;
	acpi-wake) acpi_wake=yes ;;
	ps2-kbd) ps2_kbd=yes ;;
	further-disks) further=yes ;;
	bios) bios=yes ;;
	*) die "unknown option $opt" ;;
	esac
done

[ "$bios" = yes ] || [ -f "$FW_VARS" ] ||
	die "missing firmware variable store $FW_VARS"

# The processor. With "nested", the model stays qemu64 and gets the
# virtualization extension that the host offers, with its paging feature.
# The feature flags of the host are read here and are not printed.
cpu=qemu64,svm=off
cpu_shown=$cpu
if [ "$nested" = yes ]; then
	flags=$(sed -n 's/^flags[[:space:]]*: //p' /proc/cpuinfo | sed -n 1p)
	# What the guest kernel needs to set its mode (identcpu.c,
	# cpu_check_vmm_cap): of one kind of host, the paging feature and the
	# unrestricted guest with the secondary controls; of the other, the
	# nested paging and the saving of the next instruction pointer.
	case " $flags " in
	*" vmx "*) cpu=qemu64,vmx=on,vmx-secondary-ctls=on,vmx-ept=on,vmx-unrestricted-guest=on
		need=" ept " ;;
	*" svm "*) cpu=qemu64,svm=on,npt=on,nrip-save=on
		need=" npt " ;;
	*) die "the host offers no virtualization extension to pass on" ;;
	esac
	case " $flags " in
	*"$need"*) ;;
	*) die "the host offers no paging feature to pass on" ;;
	esac
	cpu_shown="qemu64,<virtualization extension and paging feature withheld>"
	printf '%s\n' "$cpu" > "$run/nested-cpu.private"
fi

# The target disk: a virtio block device, or with "ahci" the disk on the AHCI
# controller of the machine.
target_dev=virtio-blk-pci,drive=target,bootindex=1
if [ "$ahci" = yes ]; then
	target_dev=ide-hd,drive=target,bus=ide.0,bootindex=1
fi

# The machine and the keyboard: no PS/2 controller and a USB keyboard, or
# with "ps2-kbd" the PS/2 controller and no USB keyboard.
machine=q35,accel=kvm,i8042=off
if [ "$ps2_kbd" = yes ]; then
	machine=q35,accel=kvm
fi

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
    -machine "$machine" \
    -cpu "$cpu" -smp 2 -m "$MEMORY" \
    -rtc base=utc
# The firmware: the two drives of UEFI, or with "bios" none.
if [ "$bios" != yes ]; then
	set -- "$@" \
	    -drive "if=pflash,unit=0,format=raw,readonly=on,file=$FW_CODE" \
	    -drive "if=pflash,unit=1,format=raw,file=$FW_VARS"
fi
set -- "$@" \
    -drive "if=none,id=target,format=$format,file=$disk$cache" \
    -device "$target_dev" \
    -device qemu-xhci,id=usb
if [ "$ps2_kbd" != yes ]; then
	set -- "$@" -device usb-kbd,bus=usb.0
fi
set -- "$@" \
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
if [ "$further" = yes ]; then
	third_disk=${disk%.qcow2}-third.qcow2
	[ -f "$third_disk" ] || die "missing $third_disk"
	for place in third fourth fifth; do
		further_disk=${disk%.qcow2}-$place.qcow2
		[ -f "$further_disk" ] || break
		set -- "$@" \
		    -drive "if=none,id=$place,format=qcow2,file=$further_disk" \
		    -device "virtio-blk-pci,drive=$place"
	done
fi
if [ "$transfer" = yes ]; then
	[ -f "$run/transfer.img" ] || die "missing $run/transfer.img"
	transfer_dev=virtio-blk-pci,drive=transfer
	if [ "$ahci" = yes ]; then
		# the agent of the rig takes the disk that is not sd0 for the
		# transfer: both disks on the controller keep that order
		transfer_dev=ide-hd,drive=transfer,bus=ide.1
	fi
	set -- "$@" \
	    -drive "if=none,id=transfer,format=raw,snapshot=off,file=$run/transfer.img" \
	    -device "$transfer_dev"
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
if [ "$keep" = yes ]; then
	set -- "$@" -no-shutdown
fi
if [ "$acpi_wake" = yes ]; then
	[ -f "$WORK/acpi/kulea-wake.aml" ] || die "missing $WORK/acpi/kulea-wake.aml"
	set -- "$@" -acpitable "file=$WORK/acpi/kulea-wake.aml"
fi

echo "command line, one argument on each line:"
printf '  %s\n' qemu-system-x86_64 "$@" | sed "s|^  $cpu\$|  $cpu_shown|"

# The temporary files of "snapshot" stay in the directory of the run.
TMPDIR=$run exec qemu-system-x86_64 "$@"
