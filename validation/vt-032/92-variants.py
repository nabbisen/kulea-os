#!/usr/bin/env python3
"""VT-032, step 2, WP-10: what the installed variants report.

usage: python3 validation/vt-032/92-variants.py NAME [OPTION...]
       python3 validation/vt-032/92-variants.py --evidence NAME...

  NAME     an installed variant (guests/NAME.qcow2), started with
           "snapshot", so that its disk image does not change
  OPTION   further options of 30-guest.sh, for example second-disk

The variables of the installation (KULEA_RIG_MEMORY) must be set again for
the start, as at the installation; the procedure prints the memory that the
guest reports. guest-variant.sh prints the memory, the disks, their labels,
the filesystems, the swap space, and the log of the relinking of the kernel
(design rule 1). Each run is NAME-variant-N and prints the report. With
--evidence, evidence/variants.txt is written from the last stored run of
each NAME given, without a guest.
"""

import os
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402  (procedure file beside this one)

ROOT_PASSWORD = "rig-root-password"      # test account, as in install.conf


def runs_of(name):
    found = [r for r in os.listdir(os.path.join(rig.WORK, "runs"))
             if r.startswith(f"{name}-variant-") and r.rsplit("-", 1)[1].isdigit()]
    return sorted(found, key=lambda r: int(r.rsplit("-", 1)[1]))


def describe(run):
    with open(os.path.join(rig.WORK, "runs", run, "serial.log"),
              encoding="utf-8", errors="replace") as f:
        text = f.read().replace("\r", "")
    lines = [f"Run {run}"]
    if "=== guest-variant begin" not in text:
        return lines + ["  guest-variant.sh did not begin; see rig.log of the run", ""]
    section = text[text.rindex("=== guest-variant begin"):]
    end = section.find("=== guest-variant end")
    section = section[:end] if end >= 0 else section
    return lines + ["  | " + line for line in section.split("\n")[1:] if line.strip()] + [""]


def evidence(names):
    lines = ["Installed variants of the guest (VT-032, step 2, WP-10)", "",
             "Each run starts the installed guest with snapshot; guest-variant.sh prints",
             "what the guest reports. The installation runs are runs/NAME.", ""]
    for name in names:
        runs = runs_of(name)
        if runs:
            lines += describe(runs[-1])
    rig.write_evidence("variants.txt", lines[:-1])
    return 0


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--evidence":
        return evidence(sys.argv[2:])
    if len(sys.argv) < 2:
        rig.fail("usage: 92-variants.py NAME [OPTION...]")
    name, options = sys.argv[1], sys.argv[2:]
    disk = os.path.join(rig.WORK, "guests", name + ".qcow2")
    if not os.path.isfile(disk):
        rig.fail(f"no guest {disk}")
    number = len(runs_of(name)) + 1
    run = os.path.join(rig.WORK, "runs", f"{name}-variant-{number}")

    def steps(g):
        g.wait_still(20, 900, "login prompt")
        rig.sign_in(g, "root", ROOT_PASSWORD)
        rig.run_file(g, os.path.join(rig.HERE, "guest-variant.sh"), 300)
        g.power_down()

    if not rig.operate(rig.Guest(run, disk, ["snapshot", *options]), steps):
        sys.exit(1)
    for line in describe(os.path.basename(run)):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
