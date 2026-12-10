#!/usr/bin/env python3
"""VT-032, step 2, WP-1 and WP-3: the guest of the graphical session.

usage: python3 validation/vt-032/80-session.py STAGE NAME

  NAME    the installation run of 40-install.py whose disk image becomes the
          guest of the session (guests/NAME.qcow2). The stages write to it.
  STAGE   packages   install the packages of the session (WP-1)
          docs       print the documentation that the packages installed
          setup      change the guest for the session (WP-3), as stated in
                     guest-setup.sh

Each stage starts the guest, signs in as root on the console, and runs one
file of this directory in the guest under design rule 1: the guest retrieves
the file from the service of the rig, prints its SHA-256 on the serial port,
and the rig compares it before it types the line that runs the file. The
arrival of the checksum confirms that the sign-in reached a shell. The output of the file is on the serial port, in
runs/NAME-STAGE-N/serial.log.

The stage "packages" repeats the file until pkg_add(1) completes. After each
failure the rig retrieves and verifies the package files that the guest
asked for and that the local copy lacked (22-packages.sh missing). It stops
when a failure leaves no missing package file, or after MAX_ROUNDS rounds.
"""

import os
import subprocess
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402  (procedure file beside this one)

ROOT_PASSWORD = "rig-root-password"      # test account, as in install.conf
MAX_ROUNDS = 40
STAGES = {
    # stage: file run in the guest, longest time for it in seconds
    "packages": ("guest-packages.sh", 3 * 3600),
    "docs": ("guest-docs.sh", 600),
    "setup": ("guest-setup.sh", 1800),
}


# Files that a stage installs: they are delivered and compared first.
EXTRA = {
    "setup": [("session/agent.sh", "/tmp/rig-agent.sh"),
              ("session/launcher.sh", "/tmp/rig-launcher.sh")],
}


def new_run(name, stage):
    for number in range(1, 1000):
        run = os.path.join(rig.WORK, "runs", f"{name}-{stage}-{number}")
        if not os.path.exists(run):
            return run
    rig.fail("too many runs")


def start_as_root(guest):
    """Wait for the login prompt and sign in as root. The sign-in is
    confirmed by the first checksum that the guest prints (rig.deliver)."""
    guest.wait_still(20, 900, "login prompt")
    rig.sign_in(guest, "root", ROOT_PASSWORD)


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in STAGES:
        rig.fail("usage: 80-session.py packages|docs|setup NAME")
    stage, name = sys.argv[1], sys.argv[2]
    disk = os.path.join(rig.WORK, "guests", name + ".qcow2")
    if not os.path.isfile(disk):
        rig.fail(f"no guest {disk}")
    source, limit = STAGES[stage]
    source = os.path.join(rig.HERE, source)
    rounds = MAX_ROUNDS if stage == "packages" else 1

    for number in range(1, rounds + 1):
        run = new_run(name, stage)
        result = {}

        def steps(guest):
            start_as_root(guest)
            for extra, target in EXTRA.get(stage, ()):
                rig.deliver(guest, os.path.join(rig.HERE, extra), target=target)
            result["status"] = rig.run_file(guest, source, limit)
            guest.power_down()

        guest = rig.Guest(run, disk)
        if not rig.operate(guest, steps):
            sys.exit(1)
        status = result["status"]
        print(f"{os.path.basename(run)}: {os.path.basename(source)} ended with status {status}",
              flush=True)
        if status == 0:
            return
        if stage != "packages":
            sys.exit(1)
        added = subprocess.run(["sh", os.path.join(rig.HERE, "22-packages.sh"), "missing", run],
                               capture_output=True, text=True)
        print(added.stdout, end="", flush=True)
        if added.returncode != 0:
            print(added.stderr, end="", file=sys.stderr)
            rig.fail("the missing packages could not be added")
        if "no missing package file" in added.stdout:
            rig.fail("pkg_add failed, and the guest asked for no missing package file")
    rig.fail(f"pkg_add did not complete in {rounds} rounds")


if __name__ == "__main__":
    main()
