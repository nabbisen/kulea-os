#!/usr/bin/env python3
"""VT-009, WP-1: the test repositories of the rig.

usage: python3 -I -B validation/vt-009/50-repo.py

Takes the packages of the last good run of row B-3 from the work area and
lays them out in served/vt-009/REPOSITORY/8.0/amd64/, one directory for each
release and architecture (KOS-ARC-06, section 6.2), with the listing that the
rig gives for the package directory of OpenBSD (22-packages.sh): an
index.html with a link to each package file. The repositories hold signed
packages only, except "unsigned" (row S-2). "changed" holds the package of
the repository "s80" with one byte in the middle of the file changed (XOR 1).
The service of the rig offers these directories to the guests only. The host
never unpacks a package.
"""

import os
import shutil
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
import rig  # noqa: E402

REL, ARCH = "8.0", "amd64"
D = "kulea-test-daemon-0.1.0"


def files(*members):
    """(member of the run archive, name in the repository)."""
    return [(m, m.split("-", 3)[3]) if m.startswith("s") else (m, m.split("-", 2)[2])
            for m in members]


SIGNED = "s80-pkg-"
# repository: the packages in it
REPOSITORIES = {
    # the test repository of the rows: the packages of a first publication
    "test": files(SIGNED + "d1-" + D + ".tgz",
                  SIGNED + "same1-kulea-test-same-0.1.0.tgz",
                  SIGNED + "clash-kulea-test-clash-0.1.0.tgz",
                  SIGNED + "off-xfce4-xkb-99.0.tgz",
                  SIGNED + "cfg80-kulea-test-config-80.0.0.tgz"),
    # the same after an update: the higher versions beside the first ones
    "updated": files(SIGNED + "d1-" + D + ".tgz",
                     SIGNED + "d2-kulea-test-daemon-0.2.0.tgz",
                     SIGNED + "same1-kulea-test-same-0.1.0.tgz",
                     SIGNED + "same2-kulea-test-same-0.2.0.tgz",
                     SIGNED + "cfg80-kulea-test-config-80.0.0.tgz",
                     "s81-pkg-cfg81-kulea-test-config-81.0.0.tgz"),
    # the official name at the path of the port of this task (row R-3)
    "own": files(SIGNED + "own-xfce4-xkb-99.0.tgz"),
    # the daemon that needs the package under the official name (row R-4)
    "r4": files(SIGNED + "d4-" + D + ".tgz", SIGNED + "off-xfce4-xkb-99.0.tgz"),
    "r4own": files(SIGNED + "d4-" + D + ".tgz", SIGNED + "own-xfce4-xkb-99.0.tgz"),
    # two listings in other forms (row R-6)
    "absolute": files(SIGNED + "d1-" + D + ".tgz"),
    "ghost": files(SIGNED + "d1-" + D + ".tgz"),
    # one signature of the daemon in each (rows S-1, S-2, T-2)
    "s80": files(SIGNED + "d1-" + D + ".tgz"),
    "s81": files("s81-pkg-d1-" + D + ".tgz"),
    "s82": files("s82-pkg-d1-" + D + ".tgz"),
    "s00": files("s00-pkg-d1-" + D + ".tgz"),
    "smedia": files("s80-media-d1-" + D + ".tgz"),
    "unsigned": [("unsigned-d1-" + D + ".tgz", D + ".tgz")],
    "changed": files(SIGNED + "d1-" + D + ".tgz"),
}


def run_directory():
    path = os.path.join(common.WORK, "results.txt")
    with open(path, encoding="utf-8") as f:
        good = [line.split("\t")[1] for line in f.read().split("\n")
                if line.startswith("b3\t") and line.endswith("\tgood")]
    if not good:
        rig.fail("no good run of row B-3")
    return os.path.join(rig.WORK, "runs", good[-1], "o")


# row R-6: the links of "absolute" are absolute paths to another directory,
# which holds the same file; "ghost" also lists a file that is not there
ELSEWHERE = "absolute-files"
GHOST = "kulea-test-daemon-0.2.0.tgz"


def listing(prefix, names, link=""):
    lines = [f"<html><head><title>Index of {prefix}</title></head><body><pre>"]
    lines += [f'<a href="{link}{name}">{name}</a>' for name in sorted(names)]
    lines.append("</pre></body></html>")
    return "\n".join(lines) + "\n"


def main():
    source = run_directory()
    for repository, members in REPOSITORIES.items():
        top = os.path.join(common.SERVED, repository)
        shutil.rmtree(top, ignore_errors=True)
        directory = os.path.join(top, REL, ARCH)
        os.makedirs(directory, mode=0o700)
        for member, name in members:
            shutil.copyfile(os.path.join(source, member), os.path.join(directory, name))
            if repository == "changed":
                path = os.path.join(directory, name)
                with open(path, "rb") as f:
                    data = bytearray(f.read())
                at = len(data) // 2
                data[at] ^= 1
                with open(path, "wb") as f:
                    f.write(data)
                print(f"changed: byte {at} of {len(data)} of {name}")
        names = [name for _, name in members]
        link = ""
        if repository == "absolute":
            other = os.path.join(common.SERVED, ELSEWHERE)
            shutil.rmtree(other, ignore_errors=True)
            shutil.copytree(directory, other)
            link = f"/vt-009/{ELSEWHERE}/"
        if repository == "ghost":
            names.append(GHOST)
        with open(os.path.join(directory, "index.html"), "w", encoding="ascii") as f:
            f.write(listing(f"/vt-009/{repository}/{REL}/{ARCH}/", names, link))
        print(f"{repository}: " + ", ".join(name for _, name in members))
    print(f"from run {os.path.basename(os.path.dirname(source))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
