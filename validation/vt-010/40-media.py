#!/usr/bin/env python3
"""VT-010, design item 4: the media of the rows, images of the work area.

usage: python3 -I -B validation/vt-010/40-media.py NAME...

"base" is a disk of one filesystem with two directories: official/, the files
of the working set as 30-closure.py listed them (both candidates of the input
method), and kulea/, the three test packages of VT-009. Every other medium is
a copy of base (an image on it) with the named change.

A medium is made in vt010-m, an image on vt010-s that is made anew for each
medium and removed afterwards, by job-medium.sh, which retrieves the files
from the service of the rig. An existing medium is not made again.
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

MEDIA = os.path.join(common.WORK, "media")
EVIDENCE = os.path.join(HERE, "evidence", "media")
SIZE = "4G"
OFFICIAL = "/pub/OpenBSD/8.0"
KULEA = "/vt-009/{}/8.0/amd64/{}"
DAEMON = "kulea-test-daemon-0.1.0.tgz"
TESTS = [DAEMON, "kulea-test-same-0.1.0.tgz", "kulea-test-config-80.0.0.tgz"]

# the changes of each medium that is a copy of base
VARIANTS = {
    # row I-3: one package that must be refused
    "changed": [f"get kulea/{DAEMON} {KULEA.format('changed', DAEMON)}"],
    "unsigned": [f"get kulea/{DAEMON} {KULEA.format('unsigned', DAEMON)}"],
    "key00": [f"get kulea/{DAEMON} {KULEA.format('s00', DAEMON)}"],
    "official": ["flip official/xz-5.8.5.tgz"],
    # row I-2: one package that another needs is missing
    "no-libffi": ["drop official/libffi-3.8.0.tgz"],
    "no-quirks": ["drop official/quirks-7.228.tgz"],
    # row I-1: the updated harfbuzz with the harfbuzz-icu of the release, as
    # the rule "updated where the local copy holds one" gave it first
    "mixture": [f"get official/harfbuzz-14.5.1.tgz {OFFICIAL}/packages-stable/amd64/harfbuzz-14.5.1.tgz",
                "drop official/harfbuzz-14.5.0.tgz"],
    "no-updatedb": ["drop official/updatedb-0p0.tgz"],     # what quirks needs
    # row I-5: two versions of one name, and the release package alone
    "two-xz": [f"get official/xz-5.8.4.tgz {OFFICIAL}/packages/amd64/xz-5.8.4.tgz"],
    "release-xz": [f"get official/xz-5.8.4.tgz {OFFICIAL}/packages/amd64/xz-5.8.4.tgz",
                   "drop official/xz-5.8.5.tgz"],
}


def release_ops():
    """Row I-6: every updated package of the medium replaced by the package of
    the release, so that pkg_add -u finds a newer one for each. The pairs are
    those that 30-closure.py listed."""
    with open(os.path.join(HERE, "evidence", "closure", "sums.txt"), encoding="utf-8") as f:
        section = f.read().split("Updated packages of names of the closure")[1].split("\n\n")[0]
    ops = []
    for line in section.splitlines():
        if "\t" in line and not line.startswith("release name"):
            release, updated = line.split("\t")
            ops += [f"get official/{release}.tgz {OFFICIAL}/packages/amd64/{release}.tgz",
                    f"drop official/{updated}.tgz"]
    return ops


VARIANTS["release"] = release_ops()


def base_ops():
    ops = ["new"]
    with open(os.path.join(common.WORK, "medium-both.txt"), encoding="ascii") as f:
        for line in f.read().split():
            where, name = line.split("/")
            ops.append(f"get official/{name} {OFFICIAL}/{where}/amd64/{name}")
    ops += [f"get kulea/{n} {KULEA.format('test', n)}" for n in TESTS]
    return ops


def image(path, backing=None):
    command = ["qemu-img", "create", "-q", "-f", "qcow2"]
    command += ["-b", os.path.abspath(backing), "-F", "qcow2", path] if backing else [path, SIZE]
    subprocess.run(command, check=True)


def make(name):
    medium = os.path.join(MEDIA, name + ".qcow2")
    if os.path.exists(medium):
        print(f"{name}: exists")
        return 0
    base = os.path.join(MEDIA, "base.qcow2")
    ops = base_ops() if name == "base" else VARIANTS[name]
    builder = os.path.join(common.GUESTS, "vt010-m")
    for path in (builder + ".qcow2", builder + ".vars.fd", builder + "-second.qcow2"):
        if os.path.lexists(path):
            os.unlink(path)
    image(builder + ".qcow2", os.path.join(common.GUESTS, "vt010-s.qcow2"))
    shutil.copyfile(os.path.join(common.GUESTS, "vt010-s.vars.fd"), builder + ".vars.fd")
    new = medium + ".new"
    if os.path.exists(new):
        os.unlink(new)
    image(new, None if name == "base" else base)
    os.symlink(os.path.abspath(new), builder + "-second.qcow2")
    result = common.run_job("vt010-m", f"medium-{name}", "medium", options=["second-disk"],
                            extra=[("ops.txt", ("\n".join(ops) + "\n").encode("ascii"))])
    good = result is not None and result.status == 0 and not result.problems
    if good:
        checked = common.read(os.path.join(result.run, "o", "depends.txt")).decode("ascii")
        os.makedirs(EVIDENCE, exist_ok=True)
        with open(os.path.join(EVIDENCE, name + ".txt"), "w", encoding="ascii") as f:
            f.write(f"Medium {name}: its operations and what job-medium.sh found\n\n"
                    + "".join(f"{x}\n" for x in (ops if name != "base" else
                                                 [f"new, and {len(ops) - 1} files"]))
                    + "\n" + checked)
        if name == "base" and "not met:" in checked:
            print("base: a dependency is not met on the medium")
            good = False
    for path in (builder + ".qcow2", builder + ".vars.fd", builder + "-second.qcow2"):
        os.unlink(path)
    if not good:
        print(f"{name}: not made")
        return 1
    os.rename(new, medium)
    print(f"{name}: made")
    return 0


def main():
    names = sys.argv[1:]
    if not names or any(n != "base" and n not in VARIANTS for n in names):
        rig.fail("usage: 40-media.py base|" + "|".join(VARIANTS) + "...")
    os.makedirs(MEDIA, mode=0o700, exist_ok=True)
    for name in names:
        if make(name):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
