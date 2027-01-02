#!/usr/bin/env python3
"""VT-033, rows M-2 and S-1 to S-4: one start of a guest from a copy of an
image as its only disk. Nothing is installed.

usage: python3 -I -B validation/vt-033/40-start.py release-bios
       python3 -I -B validation/vt-033/40-start.py image-uefi IMAGE
       python3 -I -B validation/vt-033/40-start.py image-bios IMAGE

release-bios  row M-2: a copy of the installation image of the release from
              the local copy, through legacy BIOS firmware.
image-uefi    rows S-1 and S-3: a copy of IMAGE through UEFI firmware.
image-bios    rows S-2 and S-4: the same through legacy BIOS firmware.

Every run gets a new copy in its own directory. The display is captured once a
second while the guest starts, and each new picture is kept. When no new
picture has appeared for 30 s, the first question of the installer is on the
display. Then "s"
selects the shell. What the shell prints goes to the first serial port. For an
image of the task, the content filesystem is mounted read-only and listed. The
shell halts the system (a guest that does not turn itself off is then ended),
and the copy is compared with the file it was made
from, bit for bit.

The waits: 600 s for the start to the first question, 300 s for each command
of the shell, 60 s for the machine to turn itself off and 300 s for the
halted system.
"""

import os
import shutil
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

BLOCK = 1 << 20


def differences(first, second):
    """The ranges of sectors of 512 bytes in which the two files differ."""
    if os.path.getsize(first) != os.path.getsize(second):
        return [f"the sizes differ: {os.path.getsize(first)} and {os.path.getsize(second)}"]
    sectors = []
    offset = 0
    with open(first, "rb") as a, open(second, "rb") as b:
        while True:
            one, two = a.read(BLOCK), b.read(BLOCK)
            if not one:
                break
            if one != two:
                for at in range(0, len(one), 512):
                    if one[at:at + 512] != two[at:at + 512]:
                        sectors.append((offset + at) // 512)
            offset += len(one)
    ranges = []
    for sector in sectors:
        if ranges and ranges[-1][1] == sector - 1:
            ranges[-1][1] = sector
        else:
            ranges.append([sector, sector])
    return [f"sector {a}" if a == b else f"sectors {a} to {b}" for a, b in ranges]


def shell(guest, command, done):
    """Type a command in the shell of the installer and wait until the line
    DONE has arrived on the serial port."""
    offset = rig.serial_offset(guest)
    guest.type(f"{command}; echo {done} >/dev/cua00\n")
    rig.wait_serial_match(guest, offset, rf"^{done}$", 300)


def still(guest, seconds, limit, what, keep=False):
    """Wait until no new picture has appeared for SECONDS of the rig. The text
    console of legacy BIOS firmware has a cursor that blinks, so the display
    then alternates between two pictures: a picture is new when it is neither
    of the last two different ones. With KEEP, each new one is captured."""
    deadline = rig.CLOCK.now() + limit
    seen = rig.CLOCK.pauses
    recent, since, number = [], rig.CLOCK.now(), 0
    while True:
        rig.CLOCK.poll(guest)
        guest.check_running()
        now = guest.display_hash()
        if rig.CLOCK.pauses != seen:
            seen, since = rig.CLOCK.pauses, rig.CLOCK.now()
        if now not in recent:
            recent, since = (recent + [now])[-2:], rig.CLOCK.now()
            number += 1
            if keep:
                guest.capture(f"frame-{number:03d}.png")
        elif rig.CLOCK.now() - since >= seconds:
            guest.log(f"no new picture for {seconds} s: {what}")
            return
        if rig.CLOCK.now() >= deadline:
            raise rig.RigError(f"new pictures still appeared after {limit} s: {what}")
        time.sleep(rig.POLL)


def main():
    a = sys.argv[1:]
    if a == ["release-bios"]:
        case, source, options = a[0], os.path.join(common.LOCAL, "amd64", "install80.img"), \
            ["raw", "bios"]
    elif len(a) == 2 and a[0] in ("image-uefi", "image-bios"):
        case, source = a
        options = ["raw"] if case == "image-uefi" else ["raw", "bios"]
    else:
        rig.fail("usage: 40-start.py release-bios | image-uefi IMAGE | image-bios IMAGE")
    if not os.path.isfile(source):
        rig.fail(f"no image {source}")

    run = common.flows.new_run("vt033-start", case)
    os.makedirs(run, mode=0o700)
    disk = os.path.join(run, "disk.img")
    shutil.copyfile(source, disk)
    if differences(source, disk):
        rig.fail("the copy differs from its source")
    if case == "release-bios":
        shutil.copyfile(os.path.join(common.LOCAL, "amd64", "SHA256.sig"),
                        os.path.join(run, "SHA256.sig"))
        os.link(disk, os.path.join(run, "install80.img"))
        print(common.verify(run, "install80.img"), end="")
    if "bios" not in options:
        shutil.copyfile(common.FIRMWARE_VARS, disk + ".vars.fd")

    def steps(guest):
        still(guest, 30, 600, "first question of the installer", keep=True)
        guest.capture("first-question.png")
        guest.type("s\n")
        still(guest, 10, 300, "shell of the installer")
        guest.type("cd /dev && sh MAKEDEV tty00 sd0\n")
        still(guest, 10, 300, "device nodes")
        # The line "bios0: vendor" is left out: the version string of the
        # firmware of legacy BIOS names the distribution of the host.
        shell(guest, "echo === messages >/dev/cua00; "
              "dmesg | grep -E '^(bios|efifb|vga|wsdisplay|boot|root|sd0)' | "
              "grep -v vendor >/dev/cua00", "end-of-messages")
        shell(guest, "sysctl hw.disknames machdep.console_device >/dev/cua00",
              "end-of-sysctl")
        if case != "release-bios":
            shell(guest, "mount -r /dev/sd0d /mnt && mount >/dev/cua00 && "
                  "(cd /mnt && ls -lR .) >/dev/cua00", "end-of-listing")
            shell(guest, "umount /mnt && echo unmounted >/dev/cua00", "end-of-unmount")
        guest.capture("shell.png")
        guest.type("halt -p\n")
        # The kernel of the installer syncs the disks and halts. Where it does
        # not turn the machine off, the run ends it after the halt.
        if guest.next_event("SHUTDOWN", 60) is None:
            still(guest, 15, 300, "halted system")
            guest.capture("halted.png")
            guest.log("the machine did not turn itself off")

    ok = rig.operate(rig.Guest(run, disk, options), steps)
    found = differences(source, disk)
    with open(os.path.join(run, "comparison.txt"), "w", encoding="utf-8") as f:
        f.write("".join(line + "\n" for line in found) or "no difference\n")
    print(f"{os.path.basename(run)}: {'ended' if ok else 'FAILED'};"
          f" the copy against its source: {found or 'no difference'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
