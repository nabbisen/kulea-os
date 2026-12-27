#!/usr/bin/env python3
"""VT-009, WP-1: the distribution files of the test ports.

usage: python3 -I -B validation/vt-009/distfile.py

The archives are made as in VT-032 (validation/vt-032/95-distfile.py, whose
functions are used unchanged): members sorted by name, with a fixed time,
owner, and mode, and a gzip header without time and name; each is made twice,
and the two results must be equal. The members of an archive are the files of
source/NAME and, for the ports with two versions, those of
source/NAME-VERSION. The archives are written to served/vt-009/distfiles/ of
the work area, where the service of the rig offers them to the guest.

Each port has one checksum file for each version, distinfo-VERSION
(CHECKSUM_FILE in the shared fragment), because the framework refuses a file
that holds a distribution file which the build does not need. When it does
not exist, it is written; when it exists and differs, the procedure fails and
nothing is offered. kulea-test-config has none here: its archive holds public
keys and is made in the guest (job-build.sh).
"""

import os
import shutil
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

d95 = common.load("distfile095", os.path.join(common.TOP, "vt-032", "95-distfile.py"))

SOURCE = os.path.join(HERE, "source")
OFFER = os.path.join(common.SERVED, "distfiles")
# port: the distribution files, as (DISTNAME, source directories)
PORTS = {
    "kulea-test-daemon": [(f"kulea-test-daemon-{v}",
                           ["kulea-test-daemon", f"kulea-test-daemon-{v}"])
                          for v in ("0.1.0", "0.2.0")],
    "kulea-test-same": [(f"kulea-test-same-{v}", ["kulea-test-same"])
                        for v in ("0.1.0", "0.2.0")],
    "kulea-test-clash": [("kulea-test-clash-0.1.0", ["kulea-test-clash"])],
    "official-name": [("official-name-0.1.0", ["official-name"])],
}


def build(distname, directories):
    """The bytes of the archive DISTNAME of the files of the directories,
    made twice by 95-distfile.py."""
    staged = os.path.join(common.WORK, "source", distname)
    shutil.rmtree(staged, ignore_errors=True)
    os.makedirs(staged, mode=0o700)
    for directory in directories:
        for name in os.listdir(os.path.join(SOURCE, directory)):
            if os.path.exists(os.path.join(staged, name)):
                rig.fail(f"two source files of one name: {name}")
            shutil.copyfile(os.path.join(SOURCE, directory, name), os.path.join(staged, name))
    d95.SOURCE, d95.DISTNAME, d95.ARCHIVE = staged, distname, distname + ".tar.gz"
    first, names = d95.build()
    second, _ = d95.build()
    if first != second:
        rig.fail(f"the two builds of {d95.ARCHIVE} differ")
    return first, names, d95.distinfo_lines(first)


def main():
    if sys.argv[1:]:
        rig.fail("usage: distfile.py")
    made, distinfos = {}, {}
    for port, files in PORTS.items():
        for distname, directories in files:
            data, names, computed = build(distname, directories)
            made[distname + ".tar.gz"] = data
            version = distname.rsplit("-", 1)[1]
            distinfos[port, version] = computed
            print(f"{distname}.tar.gz: {len(data)} bytes; members " + ", ".join(names))
    for (port, version), lines in distinfos.items():
        path = os.path.join(HERE, "ports", "kulea", port, f"distinfo-{version}")
        if os.path.exists(path):
            with open(path, encoding="ascii") as f:
                if f.read().split("\n")[:-1] != lines:
                    rig.fail(f"{path} differs from the distribution files")
            print(f"distinfo-{version} of {port}: equal to the computed lines")
        else:
            with open(path, "w", encoding="ascii") as f:
                f.write("\n".join(lines) + "\n")
            print(f"distinfo-{version} of {port}: written")
    os.makedirs(OFFER, mode=0o700, exist_ok=True)
    for name, data in made.items():
        target = os.path.join(OFFER, name)
        with open(target + ".new", "wb") as f:
            f.write(data)
        os.replace(target + ".new", target)
    print(f"offered: {len(made)} files in served/vt-009/distfiles/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
