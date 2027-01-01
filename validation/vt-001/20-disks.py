#!/usr/bin/env python3
"""VT-001: the source of the sets and the further disk of the runs (design
item 2 of H-006-01).

usage: python3 -I -B validation/vt-001/20-disks.py
       python3 -I -B validation/vt-001/20-disks.py check

The files of the set directory of OpenBSD 8.0 for amd64 come from the
verified local copy, over the service of the rig. The environment guest
(vt001-env) makes a filesystem on each of two blank disks, verifies the files
on the first one against the signed list, and builds the test site set from
site/install.site. The two images stay in the work area as
disks/source.qcow2 and disks/further.qcow2; their SHA-256 is recorded in
disks/state. Every run uses overlays on them. check compares both images with
the record.
"""

import hashlib
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

NAMES = ("BUILDINFO INSTALL.amd64 SHA256.sig bsd bsd.mp bsd.rd base80.tgz comp80.tgz "
         "game80.tgz man80.tgz xbase80.tgz xfont80.tgz xserv80.tgz xshare80.tgz").split()
SERVED = os.path.join(rig.WORK, "served", "vt-001", "8.0", "amd64")
MIRROR = os.path.join(rig.WORK, "mirror", "pub", "OpenBSD", "8.0", "amd64")
STATE = os.path.join(common.DISKS, "state")
IMAGES = (("source", "3G", "env-third.qcow2"), ("further", "1G", "env-fourth.qcow2"))


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def state_lines():
    return [f"{name} {sha256(os.path.join(common.DISKS, name + '.qcow2'))}"
            for name, _, _ in IMAGES]


def make():
    if os.path.exists(STATE):
        rig.fail("the disks exist already")
    os.makedirs(SERVED, mode=0o700, exist_ok=True)
    os.makedirs(common.DISKS, mode=0o700, exist_ok=True)
    for name in NAMES:
        if not os.path.exists(os.path.join(SERVED, name)):
            os.link(os.path.join(MIRROR, name), os.path.join(SERVED, name))
    common.guest7.check(common.ENV)
    directory = os.path.join(common.RUNS, "disks")
    os.makedirs(directory, mode=0o700)
    env = os.path.join(directory, "env.qcow2")
    common.overlay(os.path.join(common.GUESTS, common.ENV + ".qcow2"), env)
    with open(os.path.join(common.GUESTS, common.ENV + ".vars.fd"), "rb") as f:
        variables = f.read()
    with open(os.path.join(directory, "env.vars.fd"), "wb") as f:
        f.write(variables)
    common.blank(os.path.join(directory, "env-second.qcow2"), "64M")
    for _, size, place in IMAGES:
        common.blank(os.path.join(directory, place), size)
    result = common.run_job("disks", "disks", env, limit=1800,
                            extra=[("install.site",
                                    common.read(os.path.join(HERE, "site", "install.site")))])
    if result is None or result.status != 0 or result.problems:
        print(f"the builder did not end well; its disks stay in {directory}")
        return 1
    for name, _, place in IMAGES:
        os.replace(os.path.join(directory, place),
                   os.path.join(common.DISKS, name + ".qcow2"))
    lines = state_lines()
    with open(STATE, "w", encoding="ascii") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    for name in os.listdir(directory):
        os.unlink(os.path.join(directory, name))
    os.rmdir(directory)
    return 0


def check():
    with open(STATE, encoding="ascii") as f:
        recorded = f.read().split("\n")[:-1]
    if state_lines() != recorded:
        rig.fail("the source or the further disk is not as recorded")
    print("source and further: as recorded")
    return 0


def main():
    if sys.argv[1:] == []:
        return make()
    if sys.argv[1:] == ["check"]:
        return check()
    rig.fail("usage: 20-disks.py [check]")


if __name__ == "__main__":
    sys.exit(main())
