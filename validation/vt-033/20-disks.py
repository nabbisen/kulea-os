#!/usr/bin/env python3
"""VT-033, row M-1: the disk of the inputs (design item 2 of H-006-02).

usage: python3 -I -B validation/vt-033/20-disks.py
       python3 -I -B validation/vt-033/20-disks.py check

The disk holds, as the prototype expects them:
    release/    the files that the specification names, from the release
                directory for amd64 of the verified local copy, and
                install80.img, which is no file of the image: lib-read.sh
                compares the test image with it (row A-1)
    packages/   the package files of the working set of VT-010 with both
                input method frameworks (work/vt-010/medium-both.txt, made by
                validation/vt-010/30-closure.py), from the local copy
    firmware/   the firmware directory of the local copy: signed list, archive
    kulea/      the three test packages, signed with the series key
    variants/   the packages of row R-3, each in a directory of its own
The sources of the project content are not on it: they are files of this
directory and go with each run.

The files are offered to the assembly machine by hard links below the served
directory of the rig, and the machine writes them to a blank disk
(job-disks.sh). The image stays in the work area; its SHA-256 is recorded.
check compares it with the record.
"""

import glob
import hashlib
import os
import shutil
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

NAME = "vt033-asm"
guest7 = common.guest7
DISKS = os.path.join(common.WORK, "disks")
IMAGE = os.path.join(DISKS, "inputs.qcow2")
STATE = os.path.join(DISKS, "state")
SERVED = os.path.join(common.SERVED, "inputs")
PACKAGES = os.path.join(common.WORK, "packages")
FIRMWARE = os.path.join(rig.WORK, "mirror", "firmware.openbsd.org", "firmware", "8.0")
WORKING_SET = os.path.join(rig.WORK, "vt-010", "medium-both.txt")
TESTS = ("kulea-test-daemon-0.1.0.tgz", "kulea-test-same-0.1.0.tgz",
         "kulea-test-config-0.1.0.tgz")
# destination on the disk: file in the work area (row R-3)
VARIANTS = {
    "variants/official-name/xfce4-xkb-99.0.tgz": "s80-pkg/xfce4-xkb-99.0.tgz",
    "variants/other-key/kulea-test-same-0.1.0.tgz": "s81-pkg/kulea-test-same-0.1.0.tgz",
    "variants/unsigned/kulea-test-daemon-0.1.0.tgz": "unsigned/kulea-test-daemon-0.1.0.tgz",
}


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def spec(keyword):
    with open(os.path.join(HERE, "media.spec"), encoding="ascii") as f:
        return [line.split()[1] for line in f if line.split()[:1] == [keyword]]


def sources():
    """Destination on the disk: file on the host."""
    files = {f"release/{n}": os.path.join(common.LOCAL, "amd64", n)
             for n in (*spec("set-file"), "install80.img")}
    with open(WORKING_SET, encoding="ascii") as f:
        for entry in f.read().split():
            directory, name = entry.split("/")
            files[f"packages/{name}"] = os.path.join(common.LOCAL, directory, "amd64", name)
    for path in sorted(glob.glob(os.path.join(FIRMWARE, "*"))):
        files[f"firmware/{os.path.basename(path)}"] = path
    files.update({f"kulea/{n}": os.path.join(PACKAGES, "s80-pkg", n) for n in TESTS})
    files.update({d: os.path.join(PACKAGES, s) for d, s in VARIANTS.items()})
    return files


def make():
    if os.path.exists(STATE):
        rig.fail("the disk exists already")
    files = sources()
    missing = [source for source in files.values() if not os.path.isfile(source)]
    if missing:
        rig.fail(f"missing in the work area: {missing[:3]}")
    shutil.rmtree(SERVED, ignore_errors=True)
    for destination, source in files.items():
        target = os.path.join(SERVED, destination)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        os.link(source, target)
    size = sum(os.path.getsize(s) for s in files.values())
    print(f"{len(files)} files, {size} bytes")

    guest7.check(NAME)
    directory = os.path.join(common.WORK, "run-disks", "disks")
    shutil.rmtree(directory, ignore_errors=True)
    os.makedirs(directory, mode=0o700)
    env = os.path.join(directory, "env.qcow2")
    common.overlay(os.path.join(rig.WORK, "guests", NAME + ".qcow2"), env)
    shutil.copyfile(os.path.join(rig.WORK, "guests", NAME + ".vars.fd"),
                    os.path.join(directory, "env.vars.fd"))
    common.blank(os.path.join(directory, "env-second.qcow2"), "5G")
    listing = "".join(f"{d} {d}\n" for d in sorted(files)).encode()
    job = common.job_files("disks", [("files.txt", listing)])
    result = common.run_job(NAME, "disks", job, disk=env, options=["second-disk"])
    if result is None or result.status != 0 or result.problems:
        print(f"the builder did not end well; its disks stay in {directory}")
        return 1
    os.makedirs(DISKS, mode=0o700, exist_ok=True)
    os.replace(os.path.join(directory, "env-second.qcow2"), IMAGE)
    line = f"inputs {sha256(IMAGE)}"
    with open(STATE, "w", encoding="ascii") as f:
        f.write(line + "\n")
    print(line)
    for name in os.listdir(directory):
        os.unlink(os.path.join(directory, name))
    os.rmdir(directory)
    return 0


def check():
    with open(STATE, encoding="ascii") as f:
        recorded = f.read().split("\n")[:-1]
    if [f"inputs {sha256(IMAGE)}"] != recorded:
        rig.fail("the disk of the inputs is not the recorded one")
    print("disk of the inputs: as recorded")
    return 0


def main():
    a = sys.argv[1:]
    if not a:
        return make()
    if a == ["check"]:
        return check()
    rig.fail("usage: 20-disks.py [check]")


if __name__ == "__main__":
    sys.exit(main())
