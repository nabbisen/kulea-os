#!/usr/bin/env python3
"""VT-027, WP-3 and WP-5: one session with measurements of an installed guest.

usage: python3 validation/vt-027/50-measure.py NAME RUN LABEL [LABEL...]

  NAME    installed guest of 40-install.py (VT-032) or a copy of one
  RUN     name of this run: runs/RUN in the work area
  LABEL   name of a measurement. The guest is measured once for each label
          in this session, one after the other.

The guest starts with writes that do not reach the disk image
("snapshot" of 30-guest.sh). It is signed in as root on the graphical
console. When the relinking of the kernel has ended, the measuring program
is retrieved from the service of the rig, its SHA-256 is printed, and it
runs. Its output goes to the first serial port (runs/RUN/serial.log).
55-extract.py checks and stores it.

Run it with the resource rules (RFC 001, section 7):
  python3 -I validation/vt-027/guard.py RUN -- python3 validation/vt-027/50-measure.py ...
"""

import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import session  # noqa: E402
from session import rig  # noqa: E402


def main():
    if len(sys.argv) < 4:
        rig.fail("usage: 50-measure.py NAME RUN LABEL [LABEL...]")
    name, run_name, labels = sys.argv[1], sys.argv[2], sys.argv[3:]
    for label in labels:
        if not label.replace("-", "").isalnum():
            rig.fail("a label has letters, digits and hyphens only")
    run = os.path.join(rig.WORK, "runs", run_name)
    disk = os.path.join(rig.WORK, "guests", name + ".qcow2")
    if os.path.exists(run):
        rig.fail(f"run {run_name} exists already")
    checksum = session.offer()

    def steps(guest):
        session.start_session(guest)
        for label in labels:
            seconds = session.measure(guest, label, checksum)
            session.note_session(run, [f"{label}\t{seconds:.0f} s"])
        guest.power_down()

    if not rig.operate(rig.Guest(run, disk, ["snapshot"]), steps):
        sys.exit(1)


if __name__ == "__main__":
    main()
