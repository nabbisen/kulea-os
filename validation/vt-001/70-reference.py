#!/usr/bin/env python3
"""VT-001, row C-1: a reference installation by the installer of the release.

usage: python3 -I -B validation/vt-001/70-reference.py plain|encrypt

The guest starts from the unmodified installation image, with a blank target
disk as sd0 and a copy of the source of the sets as sd1. At the first prompt
of the installer the shell is chosen. The response file and the template are
retrieved from the service of the rig to the memory filesystem of the
installer, the network is taken down again, as the automatic installation of
the installer does after it has its response file, and the installation script
runs with "-af", the option of the runs of this task.

The response file is the one of the runs, response/plain.conf or
response/encrypt.conf, with the answers that could not be the same. They are
the list DIFFERENT below and nothing else.

The disk stays as run-disks/ref-plain/env-second.qcow2 (or ref-encrypt) in the
work area of the task, so that "30-run.py start" and "30-run.py inspect" treat
a reference like the disk of a run.
"""

import os
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

FW_VARS = os.environ.get("KULEA_FW_VARS", "/usr/share/edk2/x64/OVMF_VARS.4m.fd")
SERVED = os.path.join(rig.WORK, "served", "vt-001", "reference")
ENDED = "VT001-INSTALL-ENDED"
URL = "http://10.0.2.100/vt-001/reference/"

# The answers of a run that cannot be those of a reference installation: the
# installer of the release sees other disk names, and it reads the template
# from its own memory filesystem and not from a changed root.
DIFFERENT = [
    ("Which disk is the root disk = sd1", "Which disk is the root disk = sd0"),
    ("URL to autopartitioning template for disklabel = file:///tmp/vt001/template",
     "URL to autopartitioning template for disklabel = file:///tmp/template"),
    ("Which disk contains the install media = sd2",
     "Which disk contains the install media = sd1"),
    ("Which sd2 partition has the install sets = a",
     "Which sd1 partition has the install sets = a"),
]


def response_of(cipher):
    text = common.read(os.path.join(HERE, "response", f"{cipher}.conf")).decode("ascii")
    lines = text.split("\n")
    for of_the_run, of_the_reference in DIFFERENT:
        if lines.count(of_the_run) != 1:
            rig.fail(f"{cipher}.conf has not one line {of_the_run!r}")
        lines[lines.index(of_the_run)] = of_the_reference
    return "\n".join(lines)


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("plain", "encrypt"):
        rig.fail("usage: 70-reference.py plain|encrypt")
    cipher = sys.argv[1]
    label = f"ref-{cipher}"
    directory = os.path.join(common.RUNS, label)
    if os.path.exists(directory):
        rig.fail(f"{label} exists already")

    os.makedirs(SERVED, mode=0o700, exist_ok=True)
    with open(os.path.join(SERVED, f"{cipher}.conf"), "w", encoding="ascii") as f:
        f.write(response_of(cipher))
    shutil.copyfile(os.path.join(HERE, "response", "template"),
                    os.path.join(SERVED, "template"))

    os.makedirs(directory, mode=0o700)
    disk = os.path.join(directory, "env-second.qcow2")
    common.blank(disk, common.TARGET_SIZE)
    # 30-guest.sh takes the second disk from the name of the first one
    medium = os.path.join(directory, "env-second-second.qcow2")
    common.overlay(os.path.join(common.DISKS, "source.qcow2"), medium)
    variables = os.path.join(directory, "env-second.vars.fd")
    shutil.copyfile(FW_VARS, variables)
    with open(os.path.join(common.WORK, f"param-{label}"), "w", encoding="ascii") as f:
        f.write(f"CIPHER={cipher}\n")
    run_directory = common.flows.new_run(common.ENV, label)

    def steps(guest):
        guest.wait_still(12, 300, "prompt of the installer")
        guest.capture("1-installer-prompt.png")
        guest.type("s\n")
        guest.wait_still(8, 60, "shell of the installer")
        guest.type("ifconfig vio0 inet autoconf; sleep 15; cd /tmp\n")
        guest.wait_still(8, 120, "address of the interface")
        guest.type(f"ftp -Vo response {URL}{cipher}.conf\n")
        guest.wait_still(8, 120, "the response file")
        guest.type(f"ftp -Vo template {URL}template\n")
        guest.wait_still(8, 120, "the template")
        guest.type("ifconfig vio0 inet -autoconf delete down; "
                   "rm /var/db/dhcpleased/vio0; cd /\n")
        guest.wait_still(8, 120, "the network is down")
        guest.capture("2-before-the-installation.png")
        # the end of the script is told on the serial line: a display that
        # stays the same is no sign of it, because the script is silent for a
        # while in some steps
        guest.type(f"/install -af /tmp/response; echo {ENDED}-$? >{rig.SERIAL}\n")
        rig.wait_for_serial(guest, ENDED + "-", 3000)
        guest.wait_still(5, 120, "the prompt after the script")
        guest.capture("3-after-the-installation.png")
        with open(os.path.join(guest.run, "serial.log"), "rb") as f:
            if (ENDED + "-0").encode("ascii") not in f.read():
                raise rig.RigError("the installation script did not end with status 0")
        guest.type("mount; ls /tmp/i\n")
        guest.wait_still(8, 120, "state after the installation")
        guest.capture("4-state.png")
        # The kernel of the installer halts and does not power off: the end is
        # a display that stays the same, after the disks are synchronized.
        guest.type("halt -p\n")
        guest.wait_still(15, 600, "the halt of the installer")
        guest.capture("5-halted.png")
        guest.quit()

    ended = rig.operate(rig.Guest(run_directory, disk, ["install", "second-disk"]), steps)
    print(f"{os.path.basename(run_directory)}: {'ended' if ended else 'FAILED'}")
    return 0 if ended else 1


if __name__ == "__main__":
    sys.exit(main())
