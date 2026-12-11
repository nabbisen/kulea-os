#!/usr/bin/env python3
"""VT-032, step 3, WP-1: the build host.

usage: python3 validation/vt-032/94-build-host.py NAME
       python3 validation/vt-032/94-build-host.py --evidence NAME

Makes the guest NAME from the recorded installed state of the standard
variant, vt032-g-installed (section 3 of the record), with 76-copy.py, and
puts the ports tree of the release into it:

1. The host verifies ports.tar.gz and the signed checksum list of the
   release directory of the local copy with the key of the work area, and
   offers both through the service of the rig (hard links below
   served/pub/OpenBSD/8.0, as 22-packages.sh does for the packages).
2. The guest is started without "snapshot", so that the disk image keeps
   what the run writes. The rig signs in as root and runs guest-ports.sh,
   which verifies the archive in the guest and unpacks it.
3. After the shutdown, the SHA-256 of the disk image and of the variable
   store are the recorded disk state; every later step starts from it with
   "snapshot". They are written to guests/NAME.state.

The run is NAME-ports. With --evidence, evidence/build-host.txt is written
from the stored run, without a guest.
"""

import hashlib
import os
import subprocess
import sys

sys.dont_write_bytecode = True      # no cache files beside the procedure files
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402  (procedure file beside this one)

SOURCE = "vt032-g-installed"            # the installed state of the standard variant
ROOT_PASSWORD = "rig-root-password"     # test account, as in install.conf
RELEASE = os.path.join(rig.WORK, "mirror", "pub", "OpenBSD", "8.0")
OFFER = os.path.join(rig.WORK, "served", "pub", "OpenBSD", "8.0")
KEY = os.path.join(rig.WORK, "keys", "openbsd-80-base.pub")
FILES = ("SHA256.sig", "ports.tar.gz")


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def offer_release():
    """Verify the archive on the host and offer the two files."""
    done = subprocess.run(["signify", "-C", "-p", os.path.abspath(KEY), "-x", "SHA256.sig",
                           "ports.tar.gz"], cwd=RELEASE, capture_output=True, text=True)
    print(done.stdout.strip())
    if done.returncode != 0:
        rig.fail("ports.tar.gz of the local copy does not verify: " + done.stderr.strip())
    os.makedirs(OFFER, mode=0o700, exist_ok=True)
    for name in FILES:
        target = os.path.join(OFFER, name)
        if os.path.exists(target):
            os.remove(target)
        os.link(os.path.join(RELEASE, name), target)
        print(f"offered: pub/OpenBSD/8.0/{name}, SHA-256 {sha256(target)}")


def section(run):
    with open(os.path.join(run, "serial.log"), encoding="utf-8", errors="replace") as f:
        text = f.read().replace("\r", "")
    if "=== guest-ports begin" not in text:
        return None
    lines = text[text.rindex("=== guest-ports begin"):].split("\n")
    for i, line in enumerate(lines):
        if line.startswith("=== guest-ports end"):
            return "\n".join(lines[:i + 1])
    return "\n".join(lines)


def evidence(name):
    run = os.path.join(rig.WORK, "runs", f"{name}-ports")
    part = section(run)
    if part is None:
        rig.fail(f"no output of guest-ports.sh in {run}")
    with open(os.path.join(rig.WORK, "guests", f"{name}.state"), encoding="ascii") as f:
        state = f.read().split("\n")
    with open(os.path.join(run, "http.log"), encoding="utf-8") as f:
        requests = [line.split(" ", 1)[1] for line in f.read().split("\n") if line]
    lines = ["The build host and the ports tree (VT-032, step 3, WP-1, E-1)", "",
             f"Guest {name}: a copy of {SOURCE}, made by 76-copy.py.",
             f"Run {name}-ports, without snapshot. guest-ports.sh, as root in the guest, between",
             "the markers. RIGSTEP lines carry the time of the guest in seconds since 1970.", "",
             "Requests of the guest to the service of the rig (status, request):"]
    lines += ["  " + r for r in requests]
    lines += ["", "Output of the guest:"] + ["  | " + l for l in part.split("\n") if l.strip()]
    lines += ["", "The recorded disk state (guests/" + name + ".state):"]
    lines += ["  " + l for l in state if l]
    rig.write_evidence("build-host.txt", lines)
    return 0


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--evidence":
        return evidence(sys.argv[2])
    if len(sys.argv) != 2:
        rig.fail("usage: 94-build-host.py NAME")
    name = sys.argv[1]
    guests = os.path.join(rig.WORK, "guests")
    disk = os.path.join(guests, name + ".qcow2")
    run = os.path.join(rig.WORK, "runs", f"{name}-ports")
    if os.path.exists(run):
        rig.fail(f"the run exists already: {run}")
    offer_release()
    copy = subprocess.run([sys.executable, "-I", os.path.join(rig.HERE, "76-copy.py"),
                           SOURCE, name])
    if copy.returncode != 0:
        rig.fail("76-copy.py failed")

    def steps(g):
        g.wait_still(20, 900, "login prompt")
        rig.sign_in(g, "root", ROOT_PASSWORD)
        status = rig.run_file(g, os.path.join(rig.HERE, "guest-ports.sh"), 3600)
        if status != 0:
            raise rig.RigError(f"guest-ports.sh ended with status {status}")
        g.power_down(600)

    if not rig.operate(rig.Guest(run, disk), steps):
        sys.exit(1)
    lines = [f"recorded {os.path.basename(p)} {sha256(p)}"
             for p in (disk, os.path.join(guests, name + ".vars.fd"))]
    with open(os.path.join(guests, name + ".state"), "w", encoding="ascii") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
