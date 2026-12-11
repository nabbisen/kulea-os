#!/usr/bin/env python3
"""VT-044, WP-5: one session of a state of VT-027, with the measurement of
VT-027 and the programs of this task.

usage: python3 validation/vt-044/50-session.py [--before PROGRAM] NAME RUN LABEL

  NAME   the guest of VT-027: vt027-a (state A) or vt027-b (state B)
  RUN    name of this run (runs/RUN in the work area); it begins with vt044-
  LABEL  stem of the labels of the measurements, for example A3: the
         measurement of the system is LABEL-1, the measurement of the device
         nodes that MAKEDEV makes is LABEL-dev
  --before PROGRAM
         a program guest-*.sh of this task that runs after the sign-in and
         before the measurement: guest-additions.sh for run D2 (WP-8)

The guest starts so that writes do not reach its disk image ("snapshot"),
and root signs in on the console, as in VT-027. In the session, one after
the other:

  0. with --before: that program;
  1. the measurement of VT-027 (session.measure of validation/vt-027,
     measure.pl unchanged), label LABEL-1;
  2. guest-makedev.sh: MAKEDEV in a new empty directory (WP-4);
  3. measure.pl --tree of that directory, label LABEL-dev;
  4. guest-answers.sh: the answers of design rule 7, and the removal of the
     directory.

Every program reaches the guest through the service of the rig and runs
only after the guest has printed its SHA-256 and the host has compared it.
The measurements are then checked and stored by 55-extract.py of VT-027
and the answers by 55-answers.py of this task.

The commit of validation/vt-032/ that the run used, and whether that
directory had changes against it, are written to runs/RUN/vt044.txt
(H-002-01, section 4.2, item 3).

Run it with the resource rules (RFC 001, section 7):
  python3 -I validation/vt-027/guard.py RUN -- python3 validation/vt-044/50-session.py ...
"""

import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "validation/vt-027")
import session  # noqa: E402  (VT-027, unchanged)
from session import rig  # noqa: E402

HERE = "validation/vt-044"
PROGRAM_WAIT = 600       # seconds; MAKEDEV makes about 1,300 nodes


def rig_commit():
    """The commit of validation/vt-032/ and whether it had changes."""
    commit = subprocess.run(["git", "log", "-1", "--format=%h", "--", "validation/vt-032"],
                            capture_output=True, text=True, check=True).stdout.strip()
    changed = subprocess.run(["git", "status", "--porcelain", "--", "validation/vt-032"],
                             capture_output=True, text=True, check=True).stdout.strip()
    return commit, "with changes" if changed else "without changes"


def main():
    args = sys.argv[1:]
    before = None
    if args[:1] == ["--before"] and len(args) > 1:
        before, args = args[1], args[2:]
        if not re.fullmatch(r"guest-[a-z]+\.sh", before) or \
                not os.path.isfile(os.path.join(HERE, before)):
            rig.fail("--before names a program guest-*.sh of validation/vt-044")
    if len(args) != 3:
        rig.fail("usage: 50-session.py [--before PROGRAM] NAME RUN LABEL")
    name, run_name, label = args
    if not os.path.isfile("validation/vt-027/records.py"):
        rig.fail("run from the top directory of the repository")
    if not run_name.startswith("vt044-"):
        rig.fail("the name of a run of this task begins with vt044-")
    if not re.fullmatch(r"[A-Za-z0-9]+", label):
        rig.fail("the label has letters and digits only")
    run = os.path.join(rig.WORK, "runs", run_name)
    disk = os.path.join(rig.WORK, "guests", name + ".qcow2")
    if os.path.exists(run):
        rig.fail(f"run {run_name} exists already")
    commit, state = rig_commit()
    checksum = session.offer()

    def program(guest, file):
        status = rig.run_file(guest, os.path.join(HERE, file), PROGRAM_WAIT)
        session.note_session(run, [f"{file}\tstatus {status}"])
        if status != 0:
            raise rig.RigError(f"{file} ended with status {status}")

    def steps(guest):
        with open(os.path.join(run, "vt044.txt"), "w", encoding="ascii") as f:
            f.write(f"guest\t{name}\nrig commit\t{commit} ({state})\n")
        session.start_session(guest)
        if before:
            program(guest, before)
        seconds = session.measure(guest, f"{label}-1", checksum)
        session.note_session(run, [f"{label}-1\t{seconds:.0f} s"])
        program(guest, "guest-makedev.sh")
        # "--" ends the options of perl(1); without it perl takes --tree for
        # one of its own switches (run vt044-a1).
        offset = session.serial_size(guest)
        seconds = session.measure(guest, "-- --tree /tmp/vt044-dev /tmp/vt044-dev.list",
                                  checksum, extra=f" {label}-dev")
        with open(os.path.join(run, "serial.log"), "rb") as f:
            f.seek(offset)
            if f"=== measurement begin {label}-dev".encode() not in f.read():
                raise rig.RigError(f"the measurement {label}-dev did not begin")
        session.note_session(run, [f"{label}-dev\t{seconds:.0f} s"])
        program(guest, "guest-answers.sh")
        guest.power_down(session.LONG)

    if not rig.operate(rig.Guest(run, disk, ["snapshot"]), steps):
        sys.exit(1)


if __name__ == "__main__":
    main()
