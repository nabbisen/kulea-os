#!/usr/bin/env python3
"""VT-027, WP-7 (run D): three deliberate changes in state A, then one measurement.

usage: python3 validation/vt-027/80-detect.py NAME RUN

NAME is the installed guest of state A. The guest starts with writes that do
not reach the disk image. After the relinking of the kernel, as root:

  content of one file:  a line is appended to /etc/shells
  mode of a second:     chmod 0666 /etc/fbtab
  a third is removed:   /usr/share/misc/birthtoken

No rule of rules.txt names these three files. Then one measurement runs.
85-detect.py compares it.
"""

import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import session  # noqa: E402
from session import rig  # noqa: E402

CHANGES = [
    ("echo /bin/vt027-detect >>/etc/shells", "content of /etc/shells: one line appended"),
    ("chmod 0666 /etc/fbtab", "mode of /etc/fbtab: 0666"),
    ("rm /usr/share/misc/birthtoken", "/usr/share/misc/birthtoken removed"),
]


def main():
    if len(sys.argv) != 3:
        rig.fail("usage: 80-detect.py NAME RUN")
    name, run_name = sys.argv[1:3]
    run = os.path.join(rig.WORK, "runs", run_name)
    disk = os.path.join(rig.WORK, "guests", name + ".qcow2")
    if os.path.exists(run):
        rig.fail(f"run {run_name} exists already")
    checksum = session.offer()

    def steps(guest):
        session.start_session(guest)
        for command, what in CHANGES:
            guest.type(command + "\n")
            time.sleep(2)
            session.note_session(run, [f"change\t{what}"])
        seconds = session.measure(guest, "D-1", checksum)
        session.note_session(run, [f"D-1\t{seconds:.0f} s"])
        guest.power_down(session.LONG)

    if not rig.operate(rig.Guest(run, disk, ["snapshot"]), steps):
        sys.exit(1)


if __name__ == "__main__":
    main()
