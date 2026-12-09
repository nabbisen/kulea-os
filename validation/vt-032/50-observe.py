#!/usr/bin/env python3
"""VT-032, WP-6 and WP-7: operate the installed guest and read its state.

Starts an installed guest with writes that do not reach the disk image,
signs in as root on the graphical console with key events, and lets the
guest write its state to the first serial port, which the rig stores as
text. Then it shuts the guest down.

usage: python3 validation/vt-032/50-observe.py NAME RUN [marker]

  NAME     name of the installation run whose disk image is used
  RUN      name of this run; its files are in runs/RUN in the work area
  marker   also create the file /root/rig-marker in the guest. The next run
           shows whether a write of an earlier run reached the disk image.

The output of the guest is runs/RUN/serial.log.
"""

import os
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402  (procedure file beside this one)

ROOT_PASSWORD = "rig-root-password"      # test account, stated in the record
DONE = "RIG-OBSERVATION-COMPLETE"

# Each entry: title, command. The output of every command goes to the serial
# port, between two marker lines.
OBSERVATIONS = [
    ("kernel version", "sysctl -n kern.version"),
    ("machine", "sysctl hw.machine hw.model hw.ncpu hw.physmem hw.disknames"),
    ("kernel message buffer of this start", "cat /var/run/dmesg.boot"),
    ("audio device", "grep -E '^(azalia|audio)' /var/run/dmesg.boot; audioctl"),
    ("devices without a driver", "grep -c 'not configured' /var/run/dmesg.boot;"
     " grep 'not configured' /var/run/dmesg.boot"),
    ("boot configuration", "ls -l /etc/boot.conf; cat /etc/boot.conf"),
    ("partitions of the target disk", "disklabel sd0"),
    ("mounted filesystems", "mount; df -k"),
    ("accounts", "id root; id tester; grep -c . /etc/master.passwd"),
    ("enabled services", "rcctl ls on"),
    ("network", "ifconfig vio0; route -n show -inet; cat /etc/hostname.vio0"),
    ("forwarding of the mail of root", "cat /root/.forward"),
    ("first-start programs left to run", "ls -l /etc/rc.firsttime"),
    ("installed kernels", "ls -l /bsd /bsd.sp /bsd.rd /bsd.booted"),
    # One file of each set: base, comp, game, man, xbase, xfont, xserv, xshare.
    ("one file of each set", "ls -d /usr/bin/ftp /usr/bin/cc /usr/games/fortune"
     " /usr/share/man/man1/ls.1 /usr/X11R6/bin/xterm /usr/X11R6/lib/X11/fonts/misc"
     " /usr/X11R6/bin/X /usr/X11R6/include/X11/Xlib.h"),
    # Number and checksum of the names of all installed files below /usr. The
    # directory of the kernel relinking changes at every start and is left out.
    ("names of the files below /usr", "find /usr -type f ! -path '/usr/share/relink/*'"
     " | sort >/tmp/names; wc -l </tmp/names; sha256 -q /tmp/names"),
    ("marker of an earlier run", "ls -l /root/rig-marker"),
]


def main():
    if len(sys.argv) not in (3, 4) or (len(sys.argv) == 4 and sys.argv[3] != "marker"):
        rig.fail("usage: 50-observe.py NAME RUN [marker]")
    name, run_name = sys.argv[1], sys.argv[2]
    marker = len(sys.argv) == 4
    run = os.path.join(rig.WORK, "runs", run_name)
    disk = os.path.join(rig.WORK, "guests", name + ".qcow2")
    if os.path.exists(run):
        rig.fail(f"run {run_name} exists already")

    def observe(guest):
        ready = guest.wait_still(20, 600, "login prompt")
        guest.log(f"start of the installed system took {ready:.0f} s")
        guest.capture("1-login-prompt.png")

        rig.sign_in(guest, "root", ROOT_PASSWORD)
        guest.capture("2-signed-in.png")

        for title, command in OBSERVATIONS:
            rig.to_serial(guest, title, command)
        if marker:
            guest.type("echo written-by-an-earlier-run >/root/rig-marker; sync\n")
            rig.to_serial(guest, "marker written by this run", "ls -l /root/rig-marker")
        guest.type(f"echo {DONE} >{rig.SERIAL}\n")
        rig.wait_for_serial(guest, DONE, 120)
        guest.capture("3-after-commands.png")

        guest.power_down()

    if not rig.operate(rig.Guest(run, disk, ["snapshot"]), observe):
        sys.exit(1)


if __name__ == "__main__":
    main()
